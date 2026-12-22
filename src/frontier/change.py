"""The conversion rule, the agreement bounds and patch sizes. Plain NumPy, no files."""
import numpy as np
from scipy import ndimage

# Impact Observatory classes
IO_BUILT = 7
IO_OPEN = {'trees': 2, 'crops': 5, 'bare': 8, 'rangeland': 11}
# ESA WorldCover classes: built-up, and the ones that correspond to IO_OPEN
WC_BUILT = 50
WC_OPEN = {'trees': (10,), 'crops': (40,), 'bare': (60, 100), 'rangeland': (20, 30)}


def conversion_year(classes, years, open_classes=tuple(IO_OPEN.values()), built=IO_BUILT):
    """First year each cell became built-up and stayed so for at least two years running; 0 where that never happened.

    classes: (year, row, col). A cell must be open land in the first year. A cell that first turns built in the last
    year can't be confirmed and stays 0.
    """
    classes = np.asarray(classes)
    is_built = classes == built
    out = np.zeros(classes.shape[1:], np.int16)
    eligible = np.isin(classes[0], open_classes)
    for i in range(1, len(years) - 1):
        out[eligible & (out == 0) & is_built[i] & is_built[i + 1]] = years[i]
    return out


def reversal_year(classes, years, open_classes=tuple(IO_OPEN.values()), built=IO_BUILT):
    """The same rule the other way round: built in the first year, then open land for two years running."""
    opened = np.where(np.isin(classes, open_classes), built, -1)
    opened[0] = np.where(np.asarray(classes)[0] == built, open_classes[0], -1)
    return conversion_year(opened, years, open_classes, built)


def matched_share(flag, distance, target, pool):
    """Share of pool cells with the flag, after weighting the pool to the target's distances (whole-number bins)."""
    n = int(max(distance[target].max(), distance[pool].max())) + 1
    weight = np.bincount(distance[target], minlength=n)
    cells, hits = np.bincount(distance[pool], minlength=n), np.bincount(distance[pool & flag], minlength=n)
    ok = cells > 0
    return (weight[ok] * hits[ok] / cells[ok]).sum() / weight[ok].sum()


def matched_interval(flag, distance, target, pool, block, draws=1000, seed=2017):
    """95% intervals for the target's own share and the matched pool share, from resampling whole blocks of land.

    Neighbouring cells aren't independent, so blocks (0, 1, 2...) are drawn, not cells. Returns ((low, high), (low, high)).
    """
    shape = int(block.max()) + 1, int(max(distance[target].max(), distance[pool].max())) + 1

    def table(mask):
        return np.bincount(block[mask] * shape[1] + distance[mask], minlength=shape[0] * shape[1]).reshape(shape)

    t, th, p, ph = (table(m) for m in (target, target & flag, pool, pool & flag))
    used = np.flatnonzero((t + p).sum(1))
    rng = np.random.default_rng(seed)
    w = np.stack([np.bincount(rng.choice(used, len(used)), minlength=shape[0]) for _ in range(draws)])
    t, th, p, ph = (w @ x for x in (t, th, p, ph))
    own = th.sum(1) / t.sum(1)
    ok = p > 0
    matched = (t * ph / np.maximum(p, 1)).sum(1) / (t * ok).sum(1)
    return tuple(tuple(np.percentile(x, (2.5, 97.5))) for x in (own, matched))


def weighted_share(hit, weight):
    """Weighted share with a 95% Wilson interval, using the sample size the uneven weights leave (Kish)."""
    hit, w = np.asarray(hit, float), np.asarray(weight, float)
    p, n, z = (w * hit).sum() / w.sum(), w.sum() ** 2 / (w ** 2).sum(), 1.96
    middle, half = p + z * z / (2 * n), z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, (middle - half) / (1 + z * z / n), (middle + half) / (1 + z * z / n)


def bounds(year, open_start, reference_built, reference_year):
    """Masks (lower, upper) for conversion by reference_year.

    lower: the annual maps say converted and the reference map says built.
    upper: open land at the start that either source says is built by then.
    """
    converted = (year > 0) & (year <= reference_year)
    return converted & reference_built, converted | (open_start & reference_built)


def patch_area(mask, cell_ha=0.01):
    """Area in hectares of the connected patch (8 neighbours) each True cell belongs to; 0 elsewhere."""
    labels, _ = ndimage.label(mask, structure=np.ones((3, 3)))
    size = np.bincount(labels.ravel())
    size[0] = 0
    return size[labels] * cell_ha


def agreement(a, b, valid):
    """2 x 2 counts for two True/False maps, with overall agreement, IoU and Cohen's kappa."""
    a, b = a[valid], b[valid]
    n11, n10, n01 = (int(np.count_nonzero(x)) for x in (a & b, a & ~b, ~a & b))
    n = len(a)
    n00 = n - n11 - n10 - n01
    po = (n11 + n00) / n
    pe = ((n11 + n10) * (n11 + n01) + (n01 + n00) * (n10 + n00)) / n ** 2
    return {'both': n11, 'only_a': n10, 'only_b': n01, 'neither': n00, 'agreement': po,
            'iou': n11 / (n11 + n10 + n01), 'kappa': (po - pe) / (1 - pe)}
