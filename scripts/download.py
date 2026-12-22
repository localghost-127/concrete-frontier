"""Download every input into data/raw/ and log it in data/sources.csv.

    python scripts/download.py

Files already there are kept; delete one to fetch it again. Satellite layers are cropped to the study area as they are
read. The Pakistan OSM extract is shared between projects and lives in ../data/.
"""
import csv
import hashlib
import json
import os
import shutil
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import rasterio
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from rasterio.windows import Window, from_bounds

from common import CRS, DATA, OSM_PBF, RAW, YEARS, geoboundaries

PC = 'https://planetarycomputer.microsoft.com/api'
IO = 'https://ai4edataeuwest.blob.core.windows.net/io-lulc/io-annual-lulc-v02/43S_{}0101-{}0101.tif'
# JRC's own bucket: its download server was offline on 22 Dec 2026 (notice: back on 4 January). Same R2023A release.
GHSL = ('https://jrc-ghsl.s3.amazonaws.com/ghs-built-s/r2023a/54009/100m/{0}/'
        'GHS_BUILT_S_E{0}_GLOBE_R2023A_54009_100_V1_0.tif')
CDA = 'https://www.cda.gov.pk/public/'
RDA = 'https://rda.gop.pk/backend/api/societies/'
GB = 'https://www.geoboundaries.org/api/current/gbOpen/PAK/ADM3/'
os.environ.update(GDAL_HTTP_MAX_RETRY='5', GDAL_HTTP_RETRY_DELAY='3', GDAL_HTTP_RETRY_CODES='ALL',
                  GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')  # connections to the buckets drop now and then
WINDOW_MARGIN = 3_000  # metres; the OSM boundaries used later reach a little further out
LOG = DATA / 'sources.csv'


def open_url(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'download-script/1.0'}), timeout=300)


def fetch(url, path):
    part = path.with_name(path.name + '.part')
    with open_url(url) as response, open(part, 'wb') as out:
        shutil.copyfileobj(response, out)
    part.replace(path)


def signed(url, collection):
    token = json.load(open_url(f'{PC}/sas/v1/token/{collection}'))['token']
    return f'{url}?{token}'


def write(path, a, transform, crs):
    part = path.with_name(path.name + '.part')
    with rasterio.open(part, 'w', driver='GTiff', width=a.shape[1], height=a.shape[0], count=1, dtype=a.dtype, crs=crs,
                       transform=transform, compress='deflate', tiled=True) as dst:
        dst.write(a, 1)
    part.replace(path)


def crop_io(year, path, bounds):
    with rasterio.open(signed(IO.format(year, year + 1), 'io-lulc-annual-v02')) as src:
        assert src.crs == CRS
        w = from_bounds(*bounds, src.transform)
        w = Window(int(w.col_off), int(w.row_off), int(w.width) + 2, int(w.height) + 2)
        write(path, src.read(1, window=w), src.window_transform(w), CRS)


def crop_worldcover(year, path, grid):
    """WorldCover is in degrees: take the nearest cell on the Impact Observatory grid."""
    items = json.load(open_url(f'{PC}/stac/v1/search?collections=esa-worldcover&bbox=72.4,33.0,73.9,34.2'
                               f'&datetime={year}-06-01T00:00:00Z'))['features']
    urls = [i['assets']['map']['href'] for i in items]
    out = None
    for url in urls:
        with rasterio.open(signed(url, 'esa-worldcover')) as src, \
                WarpedVRT(src, resampling=Resampling.nearest, nodata=0, **grid) as vrt:
            a = vrt.read(1)
        out = a if out is None else out + a * (out == 0)
    write(path, out, grid['transform'], CRS)
    return ' '.join(urls)


def crop_ghsl(year, path, bounds):
    with rasterio.open(GHSL.format(year)) as src:
        w = from_bounds(*bounds, src.transform)
        w = Window(int(w.col_off), int(w.row_off), int(w.width) + 2, int(w.height) + 2)
        write(path, src.read(1, window=w), src.window_transform(w), src.crs)


def rda_list(kind, path):
    """The RDA website reads its lists from this address, a page at a time. Keep every page as it came."""
    pages, total = [], 1
    while len(pages) < total:
        pages.append(json.load(open_url(f'{RDA}{kind}?page={len(pages) + 1}')))
        total = pages[-1]['totalPages']
    path.write_text(json.dumps(pages, ensure_ascii=False, indent=1), encoding='utf-8')


def boundary(path):
    url = json.load(open_url(GB))['gjDownloadURL']
    fetch(url, path)
    return url


def run(jobs, log):
    """Each job is (file name, url, function). The function may return a more exact url."""
    def one(job):
        name, url, function = job
        path = OSM_PBF if name == OSM_PBF.name else RAW / name
        if path.exists() and name in log:
            return None
        if not path.exists():
            url = function(path) or url
        with open(path, 'rb') as f:
            sha = hashlib.file_digest(f, 'sha256').hexdigest()
        print('logged', name, flush=True)
        return {'file': name, 'url': url, 'downloaded': date.fromtimestamp(path.stat().st_mtime).isoformat(),
                'bytes': path.stat().st_size, 'sha256': sha}

    with ThreadPoolExecutor(6) as pool:
        for row in pool.map(one, jobs):
            if row:
                log[row['file']] = row
    with open(LOG, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, ['file', 'url', 'downloaded', 'bytes', 'sha256'], lineterminator='\n')
        w.writeheader()
        w.writerows(log[k] for k in sorted(log))


def main():
    (RAW / 'official').mkdir(parents=True, exist_ok=True)
    OSM_PBF.parent.mkdir(exist_ok=True)
    log = {r['file']: r for r in csv.DictReader(open(LOG, encoding='utf-8'))} if LOG.exists() else {}
    osm = 'https://download.geofabrik.de/asia/pakistan-latest.osm.pbf'
    run([('PAK_ADM3.geojson', GB, boundary), (OSM_PBF.name, osm, lambda p: fetch(osm, p))]
        + [(f'official/cda_{page}.html', CDA + page, lambda p, u=CDA + page: fetch(u, p))
           for page in ('housing-schemes', 'illegal-housing-schemes')]
        + [(f'official/rda_{kind}.json', RDA + kind, lambda p, k=kind: rda_list(k, p))
           for kind in ('approved', 'unapproved', 'illegal')], log)

    area = geoboundaries().buffer(WINDOW_MARGIN)
    bounds, moll = tuple(area.total_bounds), tuple(area.to_crs('ESRI:54009').total_bounds)
    run([(f'io_{y}.tif', IO.format(y, y + 1), lambda p, y=y: crop_io(y, p, bounds)) for y in YEARS]
        + [(f'ghsl_{y}.tif', GHSL.format(y), lambda p, y=y: crop_ghsl(y, p, moll))
           for y in (2000, 2005, 2010, 2015, 2020)], log)

    with rasterio.open(RAW / 'io_2017.tif') as src:
        grid = {'crs': src.crs, 'transform': src.transform, 'width': src.width, 'height': src.height}
    run([(f'worldcover_{y}.tif', 'esa-worldcover', lambda p, y=y: crop_worldcover(y, p, grid)) for y in (2020, 2021)], log)


if __name__ == '__main__':
    main()
