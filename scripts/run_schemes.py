"""Read the official lists, match them to the OSM outlines and give each outline a group.

    python scripts/run_schemes.py

Writes data/scheme_matches.csv (every best match with its score), data/outlines.csv (one row per outline),
data/official_counts.csv, data/work/outlines_status.parquet and review/needs_review.csv. Fill in the "decision" column
of needs_review.csv with yes or no, say why in "reason", and run this again: the answers are kept and used.
"""
import json
import re

import bs4
import geopandas as gpd
import pandas as pd

from common import DATA, RAW, ROOT, WORK, tehsils
from frontier.match import ACCEPT, KANAL_HA, best, decision, hints_of, is_sector, is_vague, kanals, names_of, without_sector

REVIEW_CSV = ROOT / 'review' / 'needs_review.csv'
KEY = ['osm_id', 'list', 'official_name']
OVERSIZE = 1.5    # an outline this many times larger than the approved area isn't covered by the approval
MIN_SHARE = 0.05  # an authority's lists apply to an outline if at least this much of it is in its area
# list entries named after people rather than a scheme; never written to a file in the repository
PERSON = re.compile(r"\b(mr|mrs|ms|mst|ch|haji|raja|sheikh|syed|malik|master|m)\b\.?\s"
                    # a subdivision is usually named after its owner, unless the name has a scheme word in it
                    r"|^(?!.*\b(homes|hills?|villas?|town|city|garden|gardens|valley|enclave)\b).*sub.?div"
                    r"|farm houses of", re.I)
WITHHELD = '[name of a person withheld]'
BADGES = {'LOP: Approved', 'LOP: Provisional Approval', 'LOP: Cancelled', 'NOC: Issued', 'NOC: Approved',
          'NOC: Not Issued', 'NOC: Cancelled'}
# notes on RDA's approved list that take something back
CONDITION = re.compile(r'withdrawn|not granted|cancelled|illegal|court case', re.I)


def soup(name):
    return bs4.BeautifulSoup((RAW / 'official' / name).read_text(encoding='utf-8'), 'html.parser')


def official():
    """All list entries: authority, list, name, status as the list gives it, note."""
    rows = []
    for a in soup('cda_housing-schemes.html').select('h5 a'):
        card = a.find_parent('div').parent
        badges = [' '.join(b.get_text().split()) for b in card.select('.badge')]
        assert set(badges) <= BADGES, f'new wording on the CDA page: {badges}'
        ok = badges in (['LOP: Approved', 'NOC: Issued'], ['LOP: Approved', 'NOC: Approved'])  # one entry shows no NOC line
        rows.append(('CDA', 'CDA registered', a.get_text(strip=True), 'approved' if ok else 'approval incomplete',
                     '; '.join(badges + [' '.join(card.p.get_text().split()).split('Area:')[-1].strip()]),
                     ' '.join(card.p.get_text(' ').split()).split('Area:')[0].strip(' |')))
    for li in soup('cda_illegal-housing-schemes.html').select('section.ihs-zone li'):
        rows.append(('CDA', 'CDA illegal', ' '.join(li.get_text().split()), 'illegal', '', ''))
    for kind, status in (('approved', 'approved'), ('unapproved', 'unapproved'), ('illegal', 'illegal')):
        for page in json.loads((RAW / 'official' / f'rda_{kind}.json').read_text(encoding='utf-8')):
            for s in page['societies']:
                assert s['status'] == kind
                rows.append(('RDA', f'RDA {kind}', ' '.join(s['name'].split()), status, s['statusDescription'],
                             ' '.join((s.get('location') or '').split())))
    return pd.DataFrame(rows, columns=['authority', 'list', 'official_name', 'official_status', 'note', 'location'])


def main():
    lists = official()
    names = [(n, i) for i, e in enumerate(lists.official_name) for n in names_of(e)]
    hints = [(n, i) for i, e in enumerate(lists.official_name) for n in hints_of(e)]
    g = gpd.read_parquet(WORK / 'outlines.parquet')
    ict = tehsils().set_index('tehsil').geometry['Islamabad Capital Territory']
    g['share_ict'] = g.intersection(ict).area / g.area

    g['name'] = [WITHHELD if PERSON.search(n) else n for n in g['name']]

    answers = {}
    if REVIEW_CSV.exists():
        old = pd.read_csv(REVIEW_CSV, dtype=str, keep_default_na=False)
        answers = {tuple(r[k] for k in KEY): (r['decision'].strip().lower(), r.get('reason', '')) for r in old.to_dict('records')}

    rows = []
    for o in g.itertuples():
        if o.name == WITHHELD or is_sector(o.name) or is_vague(o.name):
            continue  # a square of the CDA's own grid, or a block with no scheme name
        for kind, group in lists.groupby('list', sort=False):
            authority = group.authority.iloc[0]
            here = (o.share_ict if authority == 'CDA' else 1 - o.share_ict) >= MIN_SHARE
            ruled_out = set()
            while True:  # after a 'no', the next closest name gets its turn
                pool = [(n, i) for n, i in names if i in group.index and lists.official_name[i] not in ruled_out]
                s, k = best(o.name, [n for n, _ in pool])
                if without_sector(o.name) != o.name:  # a match without the sector number is only a hint
                    t, j = best(without_sector(o.name), [n for n, _ in pool])
                    s, k = max((s, k), (min(t, ACCEPT - 1), j), key=lambda x: x[0])
                loose = [(n, i) for n, i in hints if i in group.index and lists.official_name[i] not in ruled_out]
                t, j = best(o.name, [n for n, _ in loose])
                if min(t, ACCEPT - 1) > s:  # one half of an 'A & B' entry
                    s, k, pool = min(t, ACCEPT - 1), len(pool), pool + [loose[j]]
                if k is None:
                    break
                e = lists.loc[pool[k][1]]
                d = decision(s)
                if d == 'accepted' and not here:
                    d = 'needs review'  # same name, but the scheme lies in the other authority's area
                shown = WITHHELD if PERSON.search(e.official_name) else e.official_name
                if d == 'no match':
                    if ruled_out:
                        break
                    shown = ''  # a name this far off says nothing about either place
                answer, reason = answers.get((o.osm_id, kind, shown), ('', ''))
                if d == 'needs review' and answer in ('yes', 'no'):
                    d = 'accepted' if answer == 'yes' else 'no match'
                rows.append((o.osm_id, o.name, round(o.ha, 1), kind, shown, e.official_status if shown else '', e.note if shown else '', round(s, 1), here, d,
                             e.location if shown else '', answer, reason))
                if answer != 'no' or d != 'no match':
                    break
                ruled_out.add(e.official_name)
    m = pd.DataFrame(rows, columns=['osm_id', 'osm_name', 'hectares', 'list', 'official_name', 'official_status', 'note',
                                    'score', 'in_authority_area', 'result', 'official_location', 'decision', 'reason'])
    # a weak best match in the wrong area says nothing, unless it has been looked at by hand
    m = m[~((m.result == 'needs review') & ~m.in_authority_area & (m.score < 90) & (m.reason == ''))]
    m.drop(columns=['official_location', 'decision', 'reason']).to_csv(DATA / 'scheme_matches.csv', index=False, lineterminator='\n')
    def group(o):
        mine = m[m.osm_id == o.osm_id]
        found = set(mine[mine.result == 'accepted'].official_status)
        if found == {'approved'} and o.approved_ha and o.ha > OVERSIZE * o.approved_ha:
            return 'larger than approved'
        if found == {'approved'} and mine[mine.result == 'accepted'].note.str.contains(CONDITION).any():
            return 'approved with conditions'
        if len(found) == 1:
            return found.pop()
        if found:
            return 'lists disagree'
        if (mine.result == 'needs review').any():
            return 'needs review'
        if is_sector(o.name) and o.share_ict > 0.5:
            return 'CDA sector'
        if is_vague(o.name):
            return 'name too general'
        return 'village' if o.village else 'no match on the lists'
    ok = m[(m.result == 'accepted') & (m.official_status == 'approved')]
    g['approved_ha'] = g.osm_id.map({r.osm_id: (kanals(r.note) or 0) * KANAL_HA for r in ok.itertuples()}).fillna(0)
    g['group'] = [group(o) for o in g.itertuples()]
    g.to_parquet(WORK / 'outlines_status.parquet')
    m['current_group'] = m.osm_id.map(dict(zip(g.osm_id, g.group)))
    todo = m[(m.result == 'needs review') | (m.reason != '')].sort_values(['hectares', 'score'], ascending=False)
    todo.drop(columns='result').to_csv(REVIEW_CSV, index=False, encoding='utf-8-sig', lineterminator='\n')
    out = g.drop(columns=['geometry', 'village']).round({'ha': 1, 'approved_ha': 1, 'share_ict': 3})
    out.to_csv(DATA / 'outlines.csv', index=False, lineterminator='\n')

    c = lists.groupby(['list', 'official_status']).size().rename('entries').reset_index()
    hit = m[m.result == 'accepted'].groupby(['list', 'official_status']).official_name.nunique().rename('with_outline')
    c.merge(hit.reset_index(), how='left').fillna({'with_outline': 0}).astype({'with_outline': int}) \
        .to_csv(DATA / 'official_counts.csv', index=False, lineterminator='\n')
    print(pd.read_csv(DATA / 'official_counts.csv').to_string())
    print(g.groupby('group').ha.agg(['size', 'sum']).round(0))
    return m


if __name__ == '__main__':
    m = main()
    pd.set_option('display.width', 250, 'display.max_colwidth', 60)
    print(m[m.result == 'accepted'][['osm_name', 'hectares', 'list', 'official_name', 'official_status', 'score', 'note']].to_string())
    print(m[m.result == 'needs review'][['osm_name', 'hectares', 'list', 'official_name', 'score']].to_string())
