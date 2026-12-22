"""Work out every result number from the files in data/ and check the text against them.

    python -m frontier.results

TEXT lists the sentences in the README and the case study that carry numbers. Each is filled in from the data and must
appear in the file exactly, so the check fails if either the data or the text changes on its own.
"""
import sys
from pathlib import Path

import pandas as pd

from frontier.change import weighted_share
from frontier.tables import GROUPS, ON_A_LIST

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data'
CHECK_YEAR = 2021


def compute():
    c = pd.read_csv(DATA / 'cells.csv.gz')
    c['km2'] = c.cells / 1e4
    annual = (c.year > 0) & (c.year <= CHECK_YEAR)
    wc, near = c.worldcover_built == 1, c.worldcover_near == 1
    sets = {'low': annual & wc, 'near': annual & near, 'annual': annual, 'high': annual | wc}

    def km2(mask):
        return c.km2[mask].sum()

    r = {'study_km2': None, 'open': c.km2.sum(), 'to_2022': km2(c.year > 0), 'only_2022': km2(c.year == 2022)}
    r.update({k: km2(m) for k, m in sets.items()})
    r['low_after_2018'] = km2(sets['low'] & (c.year > 2018))
    e = pd.read_csv(DATA / 'evidence.csv').set_index('measure').value
    r.update({k: 100 * e[v] for k, v in {
        'near_share': 'near, converted', 'near_never': 'near, never converted', 'near_matched': 'near, never converted, matched',
        'new_share': 'near new, converted', 'new_matched': 'near new, never converted, matched',
        'joined_share': 'in blocks over 10 ha with 2017 built land', 'edge_share': 'within 50 m of 2017 built land'}.items()})
    r['reversed'] = e['reversed by 2021, km2']
    for k, v in (('new_share', 'near new, converted'), ('new_matched', 'near new, never converted, matched')):
        r[f'{k}_low'], r[f'{k}_high'] = 100 * e[f'{v}, low'], 100 * e[f'{v}, high']
        for t in c.tehsil.unique():
            r[f'{t}_{k}'] = 100 * e[f'{v}, {t}']
    for y in range(2018, CHECK_YEAR + 1):
        r[f'new_share_{y}'] = 100 * e[f'near new, converted, {y}']
    r['annual_after_2018'] = km2(annual & (c.year > 2018))
    r['low_share'] = 100 * r['low'] / r['annual']
    r['high_of_open'], r['low_of_open'], r['annual_of_open'] = (100 * r[k] / r['open'] for k in ('high', 'low', 'annual'))
    for w in ('crops', 'rangeland', 'trees', 'bare'):
        r[f'{w}_share'] = 100 * km2(annual & (c.was == w)) / r['annual']
        for k, m in sets.items():
            r[f'{w}_{k}'] = km2(m & (c.was == w))
    for y in range(2018, 2023):
        r[f'y{y}'] = km2(c.year == y)
    for t in c.tehsil.unique():
        for k, m in sets.items():
            r[f'{t}_{k}'] = km2(m & (c.tehsil == t))
        for k in sets:
            r[f'{t}_{k}_rate'] = 100 * r[f'{t}_{k}'] / km2(c.tehsil == t)
    r['ict_share'] = 100 * r['Islamabad Capital Territory_annual'] / r['annual']
    for b in range(5):
        for k, m in sets.items():
            r[f'band{b}_{k}'] = km2(m & (c.road_band == b))
        for k in sets:
            r[f'band{b}_{k}_rate'] = 100 * r[f'band{b}_{k}'] / km2(c.road_band == b)
    r['within_5km_share'] = 100 * sum(r[f'band{b}_annual'] for b in range(3)) / r['annual']
    for g in GROUPS:
        for k, m in sets.items():
            r[f'{g}_{k}'] = km2(m & (c.group == g))
            r[f'{g}_{k}_pct'] = 100 * r[f'{g}_{k}'] / r[k]
        r[f'{g}_to_2022'] = km2((c.year > 0) & (c.group == g))
    for k in sets:
        r[f'any outline_{k}_pct'] = 100 - r[f'no outline_{k}_pct']
    for p in range(3):
        for k, m in sets.items():
            r[f'patch{p}_{k}'] = km2(m & (c.patch == p))
        r[f'patch{p}_share'] = 100 * r[f'patch{p}_annual'] / r['annual']
        r[f'patch{p}_low_share'] = 100 * r[f'patch{p}_low'] / r['low']

    b = pd.read_csv(DATA / 'built_by_year.csv').set_index('year').built_km2
    r['built_2017'], r['built_2023'] = b[2017], b[2023]
    s = pd.read_csv(DATA / 'sensitivity.csv').set_index('case').km2
    r['flicker'] = s['no persistence rule: any built year after 2017, to 2022']
    r['open_to_built'] = r['open'] / b[2017]
    r['lasting'] = s['and still built in 2023']
    r['open_twice'] = s['and open in 2018 as well as 2017']
    r['lost'] = s['built in 2017 but not in 2023']
    r['pending'] = s['first built in 2023, not confirmed yet']
    r['gb_low'], r['gb_annual'], r['gb_high'] = (s[f'geoBoundaries study area, {k}'] for k in ('both', 'to 2021', 'either'))
    g = pd.read_csv(DATA / 'ghsl.csv').set_index('epoch').built_surface_km2
    for e in (2000, 2005, 2010, 2015):
        r[f'ghsl_{e}'] = (g[e + 5] - g[e]) / 5
    a = pd.read_csv(DATA / 'agreement.csv')
    r['study_km2'] = a.loc[1, ['both', 'only_a', 'only_b', 'neither']].sum() / 1e4
    for i, k in enumerate(('wc20', 'wc21', 'ghsl')):
        r[f'{k}_agreement'], r[f'{k}_iou'], r[f'{k}_kappa'] = 100 * a.agreement[i], a.iou[i], a.kappa[i]
    r['io_built_21'], r['wc_built_21'] = (a.both + a.only_a)[1] / 1e4, (a.both + a.only_b)[1] / 1e4
    r['wc_in_io'] = 100 * a.both[1] / (a.both + a.only_b)[1]

    o = pd.read_csv(DATA / 'outlines.csv')
    r['outlines'] = len(o)
    for group, n in o.group.value_counts().items():
        r[f'{group}_n'] = n
    r['listed_outlines'] = int(o.group.isin(ON_A_LIST).sum())
    n = pd.read_csv(DATA / 'official_counts.csv').groupby('official_status')[['entries', 'with_outline']].sum()
    r['illegal_entries'], r['illegal_mapped'] = n.loc['illegal']
    lists = pd.read_csv(DATA / 'official_counts.csv').groupby('list').entries.sum()
    r.update({f'{k}_entries': v for k, v in lists.items()})
    named = o.set_index('name')
    for name in ('Capital Smart City', 'Blue World City', 'Bahria Enclave', 'Top City-1', 'Yar Muhammad Society'):
        r.update({f'{name}_{k}': named.loc[name, k] for k in ('ha', 'approved_ha', 'both_ha', 'annual_maps_ha', 'either_ha',
                                                              'annual_maps_to_2022_ha', 'open_2017_ha')})
    status = [f'{g}_annual_pct' for g in ON_A_LIST if g != 'needs review']
    r['status_known_pct'] = sum(r[k] for k in status)
    r['status_unclear_pct'] = r['any outline_annual_pct'] - r['status_known_pct']
    r['range_ratio'] = r['high'] / r['low']
    r['far_share'] = 100 - r['near_share']
    r['small_share'] = 100 - r['patch2_share']
    r['ict_low_share'] = 100 * r['Islamabad Capital Territory_low'] / r['low']
    r['listed_low_pct'] = sum(r[f'{g}_low_pct'] for g in ON_A_LIST if g != 'needs review')
    r['big_no_outline_share'] = 100 * km2(annual & (c.patch == 2) & (c.group == 'no outline')) / r['patch2_annual']
    roads = pd.read_csv(DATA / 'roads.csv')
    for name, d in roads[roads.road_band < 2].groupby('road'):
        r[f'{name}_km2'], r[f'{name}_rate'] = d.annual_maps.sum() / 1e4, 100 * d.annual_maps.sum() / d.open_2017.sum()
        r[f'{name}_low'], r[f'{name}_high'] = d.both.sum() / 1e4, d.either.sum() / 1e4
    for t in ('Murree', 'Kotli Sattian', 'Rawalpindi Saddar', 'Rawalpindi Cantonment'):
        r[f'{t}_near_share'] = 100 * r[f'{t}_near'] / r[f'{t}_annual']
    todo = pd.read_csv(ROOT / 'review' / 'needs_review.csv')
    r['review_yes'], r['review_no'] = (todo.decision == 'yes').sum(), (todo.decision == 'no').sum()
    todo = todo[todo.decision.isna()]
    r['review_rows'] = len(todo)
    maybe = todo[(todo.official_status == 'illegal') & (todo.current_group == 'needs review')].osm_id.unique()
    r['maybe_illegal_n'] = len(maybe)
    r['maybe_illegal'] = o[o.osm_id.isin(maybe)].annual_maps_ha.sum() / 100
    r['settled_in_review_n'] = todo[todo.current_group != 'needs review'].osm_id.nunique()
    r['illegal_dominant_share'] = 100 * named.annual_maps_ha['Yar Muhammad Society'] / o[o.group == 'illegal'].annual_maps_ha.sum()
    r['illegal_no_change_n'] = int((o[o.group == 'illegal'].annual_maps_to_2022_ha == 0).sum())
    r['blue_2022_share'] = 100 * named.annual_maps_to_2022_ha['Blue World City'] / o[o.group == 'illegal'].annual_maps_to_2022_ha.sum()
    for s in o[o.group == 'CDA sector'].itertuples():
        r.update({f'sector {s.name}_{k}': r.get(f'sector {s.name}_{k}', 0) + v for k, v in (
            ('low', s.both_ha), ('annual', s.annual_maps_ha), ('high', s.either_ha))})
    r.update(spot_check(c[annual].groupby('tehsil').cells.sum(), r['annual']))
    return r


def spot_check(converted_cells, annual_km2):
    """What the 50 points looked like in dated images, and what that says about the converted area of the annual maps."""
    d = pd.read_csv(ROOT / 'review' / 'spot_check.csv').merge(pd.read_csv(ROOT / 'review' / 'spot_check_key.csv'), on='id')
    new = (d.class_2017 == 'open') & (d.class_2021 != 'open')
    on_map = d.map_says == 'converted'
    r = {'spot_n': on_map.sum(), 'spot_new': (on_map & new).sum(), 'spot_early': (on_map & (d.class_2017 != 'open')).sum(),
         'spot_open': (on_map & (d.class_2021 == 'open')).sum(), 'spot_same_n': (~on_map).sum(),
         'spot_same_open': (~on_map & (d.class_2021 == 'open')).sum(), 'spot_same_other': (~on_map & (d.class_2021 != 'open')).sum(),
         'spot_same_new': (~on_map & new).sum()}
    # each point stands for its share of its tehsil's converted land
    t = d.tehsil[on_map]
    weight = t.map(converted_cells) / t.map(t.value_counts())
    firm = new & ~d.notes.fillna('').str.contains('borderline')
    for k, hit in (('new', new), ('firm', firm), ('settled', d.class_2021 != 'open'), ('open', d.class_2021 == 'open')):
        r.update({f'spot_{k}_{i}': 100 * v for i, v in zip(('share', 'low', 'high'), weighted_share(hit[on_map], weight))})
        r.update({f'spot_{k}_{i}_km2': r[f'spot_{k}_{i}'] / 100 * annual_km2 for i in ('share', 'low', 'high')})
    return r


def expected_text(r):
    """(file, sentence) pairs, filled in from the data."""
    template = (ROOT / 'src' / 'frontier' / 'text.txt').read_text(encoding='utf-8')
    for block in template.split('\n## ')[1:]:
        file, _, lines = block.partition('\n')
        for line in filter(None, lines.split('\n')):
            yield file.strip(), line.format_map(r)


def missing_text(r):
    return [(f, t) for f, t in expected_text(r) if t not in ' '.join((ROOT / f).read_text(encoding='utf-8').split())]


def main():
    r = compute()
    for k, v in r.items():
        print(f'{k:45s} {v:,.3f}')
    bad = missing_text(r)
    for f, t in bad:
        print(f'NOT IN {f}: {t}')
    print('all numbers match the text' if not bad else f'{len(bad)} sentences do not match the data')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
