import re

import pandas as pd

from frontier.results import DATA, ROOT, compute, expected_text, missing_text


def test_text_matches_the_data():
    r = compute()
    assert len(list(expected_text(r))) > 60
    assert missing_text(r) == []


def test_ranges_are_in_order_and_groups_add_up():
    r = compute()
    assert r['low'] <= r['near'] <= r['annual'] <= r['high']
    d = pd.read_csv(DATA / 'cells.csv.gz')
    for column in ('group', 'tehsil', 'road_band'):
        prefix = 'band' if column == 'road_band' else ''
        assert abs(sum(r[f'{prefix}{v}_annual'] for v in d[column].unique()) - r['annual']) < 1e-6


def test_no_private_names_in_the_repository_files():
    lists = (DATA / 'scheme_matches.csv', ROOT / 'review' / 'needs_review.csv')
    for path, column in [(p, c) for p in lists for c in ('official_name', 'osm_name')] + [(DATA / 'outlines.csv', 'name')]:
        for name in pd.read_csv(path)[column].dropna():
            assert not re.search(r'\b(Mr|Mrs|Mst|Haji|Ch|Raja|Syed|Sheikh|Malik)\b\.?\s|^(?!.*\b(homes|hills?|villas?|town|city|gardens?|valley|enclave)\b).*sub.?div', name, re.I), name


def test_patches_cover_the_same_period_as_the_shares():
    d = pd.read_csv(DATA / 'cells.csv.gz')
    assert ((d.patch >= 0) == d.year.between(2018, 2021)).all()
