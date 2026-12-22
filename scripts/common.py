"""Paths and the shared study area."""
from pathlib import Path

import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]
RAW, WORK, DATA = ROOT / 'data' / 'raw', ROOT / 'data' / 'work', ROOT / 'data'
OSM_PBF = ROOT.parent / 'data' / 'pakistan-latest.osm.pbf'  # shared by my projects
CRS = 'EPSG:32643'
YEARS = list(range(2017, 2024))
# OSM administrative areas: Islamabad plus the tehsils of Rawalpindi and Murree districts (one district until 2022).
TEHSILS = ['Islamabad Capital Territory', 'Rawalpindi City Tehsil', 'Rawalpindi Cantonment Tehsil',
           'Rawalpindi Saddar Tehsil', 'Taxila Tehsil', 'Gujar Khan Tehsil', 'Kallar Syedan Tehsil', 'Kahuta Tehsil',
           'Kotli Sattian Tehsil', 'Murree Tehsil']
GB_NAMES = ['ISLAMABAD', 'GUJAR KHAN', 'KAHUTA', 'KALLAR SAYYEDAN', 'KOTLI SATTIAN', 'MURREE', 'RAWALPINDI', 'TAXILA']


def tehsils():
    """Study area by tehsil, from OSM (scripts/extract_osm.py)."""
    return gpd.read_parquet(WORK / 'tehsils.parquet')


def geoboundaries():
    """The same area from geoBoundaries ADM3: sets the download window, and a check on the headline.

    Not used for results: its Islamabad leaves out places that CDA lists as inside, such as Soan Gardens and CBR Town.
    """
    g = gpd.read_file(RAW / 'PAK_ADM3.geojson').to_crs(CRS)
    g = g[g.shapeName.isin(GB_NAMES)]
    assert len(g) == len(GB_NAMES), 'a tehsil is missing or duplicated'
    return g
