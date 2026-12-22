import numpy as np

from frontier.change import agreement, bounds, conversion_year, matched_interval, weighted_share, matched_share, patch_area, reversal_year

YEARS = [2017, 2018, 2019, 2020, 2021]


def one(*series):
    return conversion_year(np.array(series).reshape(5, 1, 1), YEARS)[0, 0]


def test_persistence_rule():
    assert one(5, 5, 7, 7, 7) == 2019            # crops, then built for good
    assert one(5, 7, 5, 5, 5) == 0               # one-year flicker
    assert one(5, 7, 5, 7, 7) == 2020            # flicker first, then real: dated from the lasting change
    assert one(5, 5, 5, 5, 7) == 0               # last year only: can't be confirmed
    assert one(7, 7, 7, 7, 7) == 0               # already built
    assert one(7, 5, 7, 7, 7) == 0               # built at the start, so not a conversion
    assert one(1, 7, 7, 7, 7) == 0               # water is not in the rule
    assert one(11, 7, 7, 5, 5) == 2018           # two years is enough even if it later flips back
    assert [one(c, 7, 7, 7, 7) for c in (2, 5, 8, 11)] == [2018] * 4


def test_bounds_on_a_toy_grid():
    year = np.array([[2018, 2018, 0], [2022, 0, 0]])
    open_start = np.array([[True, True, True], [True, False, True]])
    ref = np.array([[True, False, True], [False, True, False]])
    low, high = bounds(year, open_start, ref, 2021)
    assert low.tolist() == [[True, False, False], [False, False, False]]
    # the 2022 cell is after the reference year; the already-built cell can't convert
    assert high.tolist() == [[True, True, True], [False, False, False]]
    assert not (low & ~high).any()


def test_patches_join_diagonally():
    m = np.array([[1, 0, 0, 0], [0, 1, 0, 1]], bool)
    assert np.allclose(patch_area(m), [[.02, 0, 0, 0], [0, .02, 0, .01]])


def test_agreement_by_hand():
    a = np.array([1, 1, 0, 0, 1], bool)
    b = np.array([1, 0, 1, 0, 1], bool)
    r = agreement(a, b, np.array([1, 1, 1, 1, 0], bool))
    assert (r['both'], r['only_a'], r['only_b'], r['neither']) == (1, 1, 1, 1)
    assert r['agreement'] == .5 and abs(r['iou'] - 1 / 3) < 1e-12 and r['kappa'] == 0


def test_reversal_is_the_rule_backwards():
    s = np.array([[7, 7, 7, 5], [5, 5, 7, 7], [5, 7, 7, 7], [5, 7, 5, 7], [5, 7, 7, 7]]).reshape(5, 1, 4)
    assert reversal_year(s, YEARS)[0].tolist() == [2018, 0, 0, 0]


def test_matched_share_reweights_by_distance():
    d = np.array([1, 1, 2, 1, 1, 2, 2])
    target = np.array([1, 1, 1, 0, 0, 0, 0], bool)
    flag = np.array([0, 0, 0, 1, 0, 0, 0], bool)
    # pool: half the cells at distance 1 are flagged, none at 2; two thirds of the target sits at distance 1
    assert abs(matched_share(flag, d, target, ~target) - 1 / 3) < 1e-12


def test_matched_interval_brackets_the_shares_and_has_no_width_for_identical_blocks():
    rng = np.random.default_rng(0)
    n = 40_000
    block, distance = np.repeat(np.arange(40), n // 40), rng.integers(0, 5, n)
    target = rng.random(n) < 0.3
    flag = rng.random(n) < np.where(target, 0.6, 0.1)
    (a, b), (c, d) = matched_interval(flag, distance, target, ~target, block, 200)
    assert a < flag[target].mean() < b and c < matched_share(flag, distance, target, ~target) < d and d < a
    same = np.tile(np.arange(1000), 40)
    (a, b), (c, d) = matched_interval(same % 3 == 0, same % 5, same % 2 == 0, same % 2 == 1, block, 50)
    assert np.isclose(a, b) and np.isclose(c, d)


def test_weighted_share_matches_the_wilson_interval_and_widens_with_uneven_weights():
    hit = np.array([1] * 5 + [0] * 20)
    even = weighted_share(hit, np.ones(25))
    assert np.allclose(even, (0.2, 0.0886, 0.3913), atol=1e-3)  # textbook values for 5 of 25
    p, low, high = weighted_share(hit, np.where(np.arange(25) % 5 == 0, 4, 1))
    assert p == 0.2 and low < even[1] and high > even[2]
