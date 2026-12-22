"""Find conversions, check them against the other maps and count cells by place, road, scheme group and patch size.

    python scripts/run_change.py

Writes data/cells.csv.gz (every count the headline numbers are made from) and the smaller tables next to it.
"""
from concurrent.futures import ThreadPoolExecutor

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.warp import reproject
from scipy import ndimage

from common import DATA, RAW, ROOT, WORK, YEARS, geoboundaries, tehsils
from frontier.change import IO_BUILT, IO_OPEN, WC_BUILT, agreement, bounds, conversion_year, matched_interval, matched_share, patch_area, \
    reversal_year
from frontier.tables import BANDS_KM, GROUPS, KEYS, NEAR_CELLS, ON_A_LIST, PATCHES_HA

CHECK_YEAR = 2021  # the last WorldCover map
HA = 0.01          # hectares in a 10 m cell


def read(name):
    with rasterio.open(RAW / f'{name}.tif') as src:
        return src.read(1), src.transform


def road_bands(roads, transform, shape):
    """Distance band (index into BANDS_KM) of each cell. Distances are worked out on a 50 m grid."""
    step = 5
    coarse = transform * transform.scale(step)
    size = tuple(-(-n // step) for n in shape)
    line = rasterize(roads.geometry, size, transform=coarse, all_touched=True).astype(bool)
    km = ndimage.distance_transform_edt(~line, sampling=0.01 * step).astype(np.float32)
    band = np.digitize(km, BANDS_KM[1:-1]).astype(np.uint8)
    return band.repeat(step, 0).repeat(step, 1)[:shape[0], :shape[1]]


def spot_check(year, unchanged, place, names, transform, group):
    path = ROOT / 'review' / 'spot_check.csv'
    if path.exists():
        print('review/spot_check.csv is there already: left alone')
        return
    rng = np.random.default_rng(2017)
    rows = []
    for kind, mask in (('converted', (year > 0) & (year <= CHECK_YEAR)), ('unchanged', unchanged)):
        flat = np.flatnonzero(mask & (place > 0))
        where = place.ravel()[flat]
        # share the 25 between places by their converted (or unchanged) area, at least one each
        n = np.bincount(where, minlength=len(names) + 1)[1:]
        quota = np.ones(len(names), int)
        while quota.sum() < 25:
            quota[np.argmax(n / (quota + 0.5))] += 1
        for t, q in enumerate(quota, 1):
            for cell in rng.choice(flat[where == t], q, replace=False):
                r, c = np.unravel_index(cell, mask.shape)
                x, y = transform * (c + 0.5, r + 0.5)
                rows.append((kind, names[t - 1], int(year[r, c]) or '', GROUPS[group[r, c]], x, y))
    d = pd.DataFrame(rows, columns=['map_says', 'tehsil', 'year_built_in_map', 'scheme_group', 'x', 'y'])
    p = gpd.GeoSeries(gpd.points_from_xy(d.x, d.y), crs=32643).to_crs(4326)
    d['lat'], d['lon'] = p.y.round(6), p.x.round(6)
    d['google_earth'] = [f'https://earth.google.com/web/search/{a:.6f},{b:.6f}' for a, b in zip(d.lat, d.lon)]
    for column in ('class_2017', 'class_2021', 'image_2017', 'image_2021', 'what_is_there_2017', 'what_is_there_2021', 'notes'):
        d[column] = ''
    d = d.drop(columns=['x', 'y']).sample(frac=1, random_state=1)
    d.insert(0, 'id', range(1, len(d) + 1))
    key = ['map_says', 'year_built_in_map', 'scheme_group']  # kept apart so that the answers aren't nudged by the map
    d[['id'] + key].to_csv(path.with_name('spot_check_key.csv'), index=False, lineterminator='\n')
    d = d.drop(columns=key)
    path.parent.mkdir(exist_ok=True)
    d.to_csv(path, index=False, encoding='utf-8-sig', lineterminator='\n')


def main():
    first, transform = read(f'io_{YEARS[0]}')
    with ThreadPoolExecutor(4) as pool:
        stack = np.stack(list(pool.map(lambda y: read(f'io_{y}')[0], YEARS)))
    shape = first.shape
    area = tehsils()
    names = list(area.tehsil)
    place = rasterize(zip(area.geometry, range(1, len(area) + 1)), shape, transform=transform, dtype=np.uint8)
    inside = place > 0
    missing = [int(np.count_nonzero(inside & ~np.isin(s, (1, 2, 4, 5, 7, 8, 9, 11)))) for s in stack]
    print('cells with no class or cloud, by year:', dict(zip(YEARS, missing)))

    open_start = np.isin(first, tuple(IO_OPEN.values())) & inside
    year = conversion_year(stack, YEARS) * inside
    wc = {y: read(f'worldcover_{y}')[0] for y in (2020, 2021)}
    low, high = bounds(year, open_start, (wc[CHECK_YEAR] == WC_BUILT) & inside, CHECK_YEAR)

    outlines = gpd.read_parquet(WORK / 'outlines_status.parquet')
    # smaller outlines are drawn over larger ones, and outlines on a list over all the rest
    listed = outlines.group.isin(ON_A_LIST)
    order = outlines.assign(listed=listed).sort_values(['listed', 'ha'], ascending=[True, False])
    owner = rasterize(zip(order.geometry, order.index + 1), shape, transform=transform, dtype=np.int32)
    code = np.array([0] + [GROUPS.index(g) for g in outlines.group], np.uint8)
    group = code[owner]

    roads = gpd.read_parquet(WORK / 'roads.parquet')
    band = road_bands(roads, transform, shape)
    patch = np.digitize(patch_area((year > 0) & (year <= CHECK_YEAR)), PATCHES_HA[1:-1]).astype(np.uint8)

    near = ndimage.maximum_filter(wc[CHECK_YEAR] == WC_BUILT, NEAR_CELLS)

    # one table of counts for all land that was open at the start
    parts = {'tehsil': (place - 1, names), 'group': (group, GROUPS), 'road_band': (band, range(len(BANDS_KM) - 1)),
             'patch': (patch, range(len(PATCHES_HA) - 1)),
             'was': (np.searchsorted(sorted(IO_OPEN.values()), first), sorted(IO_OPEN, key=IO_OPEN.get)),
             'year': (np.where(year > 0, year - YEARS[0], 0), [0] + YEARS[1:]),
             'worldcover_built': ((wc[CHECK_YEAR] == WC_BUILT), [0, 1]), 'worldcover_near': (near, [0, 1])}
    assert list(parts) == KEYS
    sizes = [len(v) for _, v in parts.values()]
    index = np.ravel_multi_index([a[open_start].astype(np.int64) for a, _ in parts.values()], sizes)
    count = np.bincount(index, minlength=np.prod(sizes))
    hit = np.flatnonzero(count)
    cells = pd.DataFrame({k: np.array(v)[i] for (k, (_, v)), i in zip(parts.items(), np.unravel_index(hit, sizes))})
    cells['cells'] = count[hit]
    cells.loc[(cells.year == 0) | (cells.year > CHECK_YEAR), 'patch'] = -1
    cells = cells.groupby(KEYS, as_index=False).cells.sum()
    cells.to_csv(DATA / 'cells.csv.gz', index=False, lineterminator='\n', compression={'method': 'gzip', 'mtime': 0})
    print(len(cells), 'rows in cells.csv.gz')

    built = pd.DataFrame({'year': YEARS, 'built_km2': [np.count_nonzero((s == IO_BUILT) & inside) * HA / 100 for s in stack]})
    built.round(2).to_csv(DATA / 'built_by_year.csv', index=False, lineterminator='\n')

    rows = []
    kinds = list(roads.road.unique())
    with ThreadPoolExecutor(3) as pool:
        by_road = list(pool.map(lambda r: road_bands(roads[roads.road == r], transform, shape), kinds))
    for name, b in zip(kinds, by_road):
        for i in range(len(BANDS_KM) - 1):
            m = (b == i) & open_start
            rows.append((name, i, np.count_nonzero(m), *(np.count_nonzero(m & x) for x in
                                                         (low, (year > 0) & (year <= CHECK_YEAR), high, year > 0))))
    pd.DataFrame(rows, columns=['road', 'road_band', 'open_2017', 'both', 'annual_maps', 'either', 'annual_maps_to_2022']) \
        .to_csv(DATA / 'roads.csv', index=False, lineterminator='\n')

    n = len(outlines) + 1
    per = pd.DataFrame({'osm_id': outlines.osm_id, **{k + '_ha': np.bincount(owner[m], minlength=n)[1:] * HA for k, m in (
        ('open_2017', open_start), ('both', low), ('annual_maps', (year > 0) & (year <= CHECK_YEAR)), ('either', high),
        ('annual_maps_to_2022', year > 0))}}).round(2)
    old = pd.read_csv(DATA / 'outlines.csv')
    old[[c for c in old if c not in per or c == 'osm_id']].merge(per, on='osm_id', validate='1:1') \
        .to_csv(DATA / 'outlines.csv', index=False, lineterminator='\n')

    # agreement on what is built, cell by cell, and the full class table for 2021
    rows = [('WorldCover', y, '10 m', agreement(stack[YEARS.index(y)] == IO_BUILT, wc[y] == WC_BUILT, inside)) for y in wc]
    pd.crosstab(stack[YEARS.index(2021)][inside], wc[2021][inside], rownames=['io'], colnames=['worldcover']) \
        .to_csv(DATA / 'classes_2021.csv', lineterminator='\n')
    ghsl_rows = []
    for y in (2000, 2005, 2010, 2015, 2020):
        with rasterio.open(RAW / f'ghsl_{y}.tif') as src:
            surface, gt, gcrs = src.read(1).astype(np.float32), src.transform, src.crs
        gin = rasterize(area.to_crs(gcrs).geometry, surface.shape, transform=gt).astype(bool)
        surface[surface > 10_000] = 0  # no-data value
        ghsl_rows.append((y, surface[gin].sum() / 1e6))
    pd.DataFrame(ghsl_rows, columns=['epoch', 'built_surface_km2']).round(3).to_csv(DATA / 'ghsl.csv', index=False, lineterminator='\n')
    share = np.zeros_like(surface)
    reproject((stack[YEARS.index(2020)] == IO_BUILT).astype(np.float32), share, src_transform=transform, src_crs='EPSG:32643',
              dst_transform=gt, dst_crs=gcrs, resampling=Resampling.average)
    ours = share >= 0.5
    # GHSL counts roofs, not whole plots, so its cells are never "half built" in the same sense. Take the cut-off that
    # marks as many cells as ours does: the matrix then compares where, not how much.
    cut = np.sort(surface[gin])[-np.count_nonzero(ours & gin)]
    rows.append((f'GHSL (at least {cut:.0f} m2 per ha)', 2020, '100 m', agreement(ours, surface >= cut, gin)))
    pd.DataFrame([{'reference': a, 'year': y, 'cell': c, **r} for a, y, c, r in rows]).round(4) \
        .to_csv(DATA / 'agreement.csv', index=False, lineterminator='\n')

    # how much the answer moves with the choices made
    is_built = stack == IO_BUILT
    gb = rasterize(geoboundaries().geometry, shape, transform=transform).astype(bool)
    gyear = conversion_year(stack, YEARS)
    lasting = (year > 0) & is_built[-1]
    rows = [('rule as stated, to 2022', np.count_nonzero(year)),
            ('and still built in 2023', np.count_nonzero(lasting)),
            ('and open in 2018 as well as 2017', np.count_nonzero(year > YEARS[1])),
            ('no persistence rule: any built year after 2017, to 2022', np.count_nonzero(open_start & is_built[1:-1].any(0))),
            ('first built in 2023, not confirmed yet', np.count_nonzero(open_start & is_built[-1] & ~is_built[1:-1].any(0))),
            ('built in 2017 but not in 2023', np.count_nonzero(is_built[0] & ~is_built[-1] & inside)),
            ('geoBoundaries study area, to 2021', np.count_nonzero((gyear > 0) & (gyear <= CHECK_YEAR) & gb)),
            ('geoBoundaries study area, both', np.count_nonzero((gyear > 0) & (gyear <= CHECK_YEAR) & gb & (wc[2021] == WC_BUILT))),
            ('geoBoundaries study area, either', np.count_nonzero(gb & (((gyear > 0) & (gyear <= CHECK_YEAR)) | (
                np.isin(first, tuple(IO_OPEN.values())) & (wc[2021] == WC_BUILT)))))]
    pd.DataFrame(rows, columns=['case', 'cells']).assign(km2=lambda d: (d.cells * HA / 100).round(2)) \
        .to_csv(DATA / 'sensitivity.csv', index=False, lineterminator='\n')

    # is the 'structure nearby' share more than you'd get from being close to an existing settlement?
    done = (year > 0) & (year <= CHECK_YEAR)
    never = open_start & ~is_built[1:].any(0)  # not built in any year, so one-year flicker isn't in the comparison
    old = is_built[0]
    metres = ndimage.distance_transform_edt(~old, sampling=10).astype(np.float32)
    steps = np.minimum(metres // 10, 200).astype(np.int64)  # 10 m bins, everything beyond 2 km together
    near_new = ndimage.maximum_filter((wc[CHECK_YEAR] == WC_BUILT) & ~old, NEAR_CELLS)
    joined = patch_area(done | old)
    back = reversal_year(stack, YEARS) * inside
    evidence = {'near, converted': near[done].mean(),
                'near, never converted': near[never].mean(),
                'near, never converted, matched': matched_share(near, steps, done, never),
                'near new, converted': near_new[done].mean(),
                'near new, never converted': near_new[never].mean(),
                'near new, never converted, matched': matched_share(near_new, steps, done, never),
                'in blocks over 10 ha with 2017 built land': (joined[done] >= 10).mean(),
                'within 50 m of 2017 built land': (metres[done] <= 50).mean(),
                'reversed by 2021, km2': np.count_nonzero((back > 0) & (back <= CHECK_YEAR)) * HA / 100}
    rows, cols = np.indices(shape, dtype=np.int32) // 500  # 5 km blocks
    block = (rows * (cols.max() + 1) + cols).astype(np.int64)
    ends = matched_interval(near_new, steps, done, never, block)
    for k, (a, b) in zip(('near new, converted', 'near new, never converted, matched'), ends):
        evidence[f'{k}, low'], evidence[f'{k}, high'] = a, b
    for i, t in enumerate(names, 1):
        here = place == i
        evidence[f'near new, converted, {t}'] = near_new[done & here].mean()
        evidence[f'near new, never converted, matched, {t}'] = matched_share(near_new, steps, done & here, never & here)
    for y in range(2018, CHECK_YEAR + 1):
        evidence[f'near new, converted, {y}'] = near_new[year == y].mean()
    pd.Series(evidence, name='value').rename_axis('measure').round(4).to_csv(DATA / 'evidence.csv', lineterminator='\n')

    spot_check(year, never & ~high, place, names, transform, group)
    np.savez_compressed(WORK / 'maps.npz', year=year, low=low, high=high, place=place, group=group,
                        built_start=is_built[0] & inside, transform=np.array(transform)[:6])


if __name__ == '__main__':
    main()
