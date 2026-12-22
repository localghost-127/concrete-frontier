"""Pull named residential outlines and the main roads out of the OSM extract into data/work/.

    python scripts/extract_osm.py
"""
import re

import geopandas as gpd
import osmium
import shapely
import yaml

from common import CRS, OSM_PBF, ROOT, TEHSILS, WORK, tehsils

HIGHWAYS = {'motorway', 'trunk', 'primary', 'secondary'}


def extract_tehsils():
    wkb, found = osmium.geom.WKBFactory(), {}
    for o in (osmium.FileProcessor(OSM_PBF).with_areas()
              .with_filter(osmium.filter.TagFilter(('boundary', 'administrative')))):
        name = o.tags.get('name:en') or o.tags.get('name')
        if o.is_area() and name in TEHSILS:
            assert name not in found, f'{name} is mapped twice'
            found[name] = shapely.from_wkb(wkb.create_multipolygon(o))
    g = gpd.GeoDataFrame({'tehsil': TEHSILS}, geometry=[found[n] for n in TEHSILS], crs=4326).to_crs(CRS)
    g['tehsil'] = g.tehsil.str.replace(' Tehsil', '')
    overlap = g.area.sum() - g.union_all().area
    assert overlap < 1e4, f'tehsils overlap by {overlap:.0f} m2'
    g.to_parquet(WORK / 'tehsils.parquet')
    print(g.assign(km2=g.area / 1e6)[['tehsil', 'km2']].round(1).to_string(), '\ntotal', round(g.area.sum() / 1e6, 1))


def is_outline(t, name, rule):
    if any(t.get(k) is not None and ('*' in v or t.get(k) in v) for k, v in rule['any_of'].items()):
        return True
    return any(w in name.lower() for w in rule['or_name_contains']) and not any(k in t for k in rule['not_tagged'])


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    config = yaml.safe_load((ROOT / 'config/osm_tags.yaml').read_text(encoding='utf-8'))
    rule = config['outlines']
    drop = re.compile(rule['drop_name_pattern'], re.I)
    extract_tehsils()
    area = tehsils()
    box = shapely.box(*area.buffer(20_000).to_crs(4326).total_bounds)  # wide enough for roads just outside
    wkb = osmium.geom.WKBFactory()
    outlines, roads, broken = [], [], 0
    for o in (osmium.FileProcessor(OSM_PBF).with_areas()
              .with_filter(osmium.filter.KeyFilter('highway', 'name', 'name:en'))):
        t = o.tags
        name = t.get('name:en') or t.get('name') or ''
        is_road = o.is_way() and t.get('highway') in HIGHWAYS
        if not is_road and not (o.is_area() and name and is_outline(t, name, rule)):
            continue
        try:
            geom = shapely.from_wkb(wkb.create_linestring(o) if is_road else wkb.create_multipolygon(o))
        except (RuntimeError, osmium.InvalidLocationError):
            broken += 1
            continue
        if not geom.intersects(box):
            continue
        if is_road:
            for road, r in config['roads'].items():
                if 'not_ref' in r and re.search(r['not_ref'], t.get('ref') or ''):
                    continue
                if any(k in r and re.search(r[k], v, re.I) for k, v in (('name', name), ('ref', t.get('ref') or ''))):
                    roads.append((road, geom))
        else:
            osm_id = f"{'way' if o.from_way() else 'relation'}/{o.orig_id()}"
            outlines.append((osm_id, name, t.get('place') in rule['village_places'], geom))
    print(f'{broken} broken geometries skipped')

    g = gpd.GeoDataFrame(outlines, columns=['osm_id', 'name', 'village', 'geometry'], crs=4326).to_crs(CRS)
    g['geometry'] = g.make_valid()
    study = area.union_all()
    g = g[g.intersects(study)]
    g['ha'] = g.area / 1e4
    dropped = g.name.str.contains(drop) | (g.ha < rule['min_hectares'])
    g = g[~dropped].reset_index(drop=True)
    print(f'{len(g)} outlines kept, {dropped.sum()} too small or not a place name')
    g.to_parquet(WORK / 'outlines.parquet')
    r = gpd.GeoDataFrame(roads, columns=['road', 'geometry'], crs=4326).to_crs(CRS)
    r['km'] = r.length / 1000
    print(r.groupby('road').km.agg(['size', 'sum']))
    r.to_parquet(WORK / 'roads.parquet')


if __name__ == '__main__':
    main()
