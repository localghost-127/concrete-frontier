"""Match OpenStreetMap scheme names to the official lists."""
import re

from rapidfuzz import fuzz

ACCEPT, REVIEW = 90, 80  # at or above ACCEPT: taken. Between the two: a person decides. Below REVIEW: not on the list.
KANAL_HA = 0.0505857     # 20 marla of 272.25 square feet

ROMAN = {'i': '1', 'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9'}
ABBREVIATIONS = {'mpchs': 'multi professionals cooperative housing society',
                 'chs': 'cooperative housing society', 'echs': 'employees cooperative housing society'}
# words that say what a thing is rather than which one it is
GENERIC = {'housing', 'society', 'scheme', 'cooperative', 'coop', 'project', 'the', 'phase', 'phases', 'and', 'of',
           'private', 'pvt', 'ltd', 'islamabad', 'rawalpindi'}
# a different part of the same development can have a different status, so these must agree
PARTS = {'extension', 'ext', 'farm', 'farms', 'farming', 'agro', 'block', 'sector'}
# words that don't pick out one place without a scheme name next to them
VAGUE = PARTS | {'overseas', 'residences', 'residence', 'residencia', 'business', 'district', 'apartments', 'appartments',
                 'hotels', 'staff', 'colony', 'area', 'course', 'golf', 'basti'}
# words so common in scheme names that sharing one says nothing
COMMON = VAGUE | {'town', 'city', 'garden', 'valley', 'enclave', 'villas', 'villa', 'homes', 'heights', 'hills', 'park', 'view',
                  'green', 'greens', 'new', 'pak', 'employees', 'model', 'royal', 'capital', 'smart', 'farmhouses', 'house',
                  'houses', 'estate', 'land', 'division', 'pakistan', 'al', 'commercial', 'residential', 'executive', 'bahria', 'blue', 'hill', 'top', 'university'}
BLOCK = re.compile(r'\b([a-z]{3,}) block\b')
SECTOR = re.compile(r'^[a-i]-?\s?\d{1,2}(\s?/\s?\d)?$', re.I)


def normalise(name):
    s = name.lower().replace('&amp;', '&').replace('co-op', 'coop').replace("'", '')
    s = re.sub(r'\b([a-z])\s?&\s?([a-z])\b', r'\1\2', s)  # T & T -> tt
    s = re.sub(r'\b([a-i])\W+(\d{1,2})\b', r'\1\2', re.sub(r'[^a-z0-9]+', ' ', s))  # F-17 -> f17
    words = s.split()
    words = [w for x in words for w in ABBREVIATIONS.get(x, x).split()]
    words = [ROMAN.get(w, w) for w in words]
    words = ['town' if w == 'towns' else 'garden' if w == 'gardens' else w for w in words]
    return ' '.join(w for w in words if w not in GENERIC)


def numbers(words):
    return {w for w in words if any(c.isdigit() for c in w)}


def letters(name):
    """'F O E C H S' -> 'foechs'; '' for a name that isn't spelled out in single letters."""
    words = re.findall(r'[a-z]+', name.lower())
    return ''.join(words) if len(words) >= 4 and all(len(w) == 1 for w in words) else ''


def score(a, b):
    """0-100. Names that differ in a number or a part word (Extension, Block...) stay below ACCEPT."""
    for x, y in ((a, b), (b, a)):
        if letters(x) and letters(x) == ''.join(w[0] for w in re.findall(r'[a-z]+', y.lower())):
            return float(REVIEW)  # initials: likely, never certain
    a, b = normalise(a), normalise(b)
    if not a or not b:
        return 0.0
    s = fuzz.token_sort_ratio(a, b)
    wa, wb = set(a.split()), set(b.split())
    telling = {w for w in wa & wb if len(w) > 1 and w not in PARTS}
    own_a, own_b = wa - COMMON - numbers(wa), wb - COMMON - numbers(wb)
    if own_a and own_a == own_b or len(telling) >= 2 and (wa <= wb or wb <= wa):  # 'PWD' and 'Pak PWD Employees'
        s = max(s, REVIEW)
    if any(fuzz.ratio(x, y) >= 85 for x in BLOCK.findall(a) for y in BLOCK.findall(b)):
        s = max(s, REVIEW)  # the same named block, whatever else the names say
    same = numbers(wa) == numbers(wb) and (wa & PARTS == wb & PARTS)
    return s if same else min(s, ACCEPT - 1)


def names_of(entry):
    """The names one list entry goes by: 'A / B', 'A (old name: B)', and the part before an address.

    'Pakistan Town, Phase-II' keeps its phase: only that phase is on the list, not the whole town.
    """
    whole = re.sub(r'\(?\bold name:?', '/', entry, flags=re.I)
    head, _, tail = whole.partition(',')
    parts = [whole] + ([] if re.search(r'phase|\bph\b|block|exten', tail, re.I) else [head]) + re.split(r'\s/\s|/(?=\D)', whole)
    outside = re.sub(r'\s*\([^)]*\)', '', whole)
    if not re.search(r'phase|\bph\b|block|exten|part|\d', whole, re.I):
        parts.append(outside)  # 'Eighteen (Elite Reverie)' also goes by 'Eighteen'
    parts = [p.strip(' ()') for p in parts]
    # a lone generic word left over from a split ('Royal Farm House / Residencia') is not a name
    return [p for p in dict.fromkeys(parts) if p in (whole, outside) or ' ' in p]


def hints_of(entry):
    """Parts of 'A & B'. A match with one part is worth a look, but isn't enough to accept."""
    parts = re.split(r'\s(?:&|and)\s', entry)
    return [p for p in parts if len(parts) > 1 and sum(len(w) > 1 for w in normalise(p).split()) >= 2]


def best(name, listed):
    """(score, index) of the best of the listed names, or (0, None). Ties go to the closest spelling."""
    scores = [(score(name, x), fuzz.token_sort_ratio(normalise(name), normalise(x))) for x in listed]
    top = max(scores, default=(0.0, 0))
    return (top[0], scores.index(top)) if top[0] else (0.0, None)


def decision(s):
    return 'accepted' if s >= ACCEPT else 'needs review' if s >= REVIEW else 'no match'


def kanals(note):
    """Total of the areas in kanals mentioned in a list entry's note, or None."""
    found = re.findall(r'(\d+(?:\.\d+)?)\s*kanal', note, re.I)
    return sum(map(float, found)) if found else None


def is_vague(name):
    """True for names like 'Sector F' or 'Block C', and for names not written in Latin letters: nothing to match on."""
    return not letters(name) and all(len(w) <= 2 or w in VAGUE for w in normalise(name).split())


def without_sector(name):
    """'F17 T & T Society' -> 'T & T Society'."""
    return re.sub(r'^[A-I]-?\d{1,2}\s+|[\s-]+[A-I]-?\d{1,2}$', '', name)


def is_sector(name):
    """A sector of the CDA's own plan, such as G-13 or I-14/2."""
    return bool(SECTOR.match(name.strip()))
