"""Draw the figures in docs/figures/.

    python scripts/make_figures.py
"""
import geopandas as gpd
import matplotlib
import matplotlib.patheffects
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from affine import Affine
from matplotlib.patches import Patch
from pyproj import Transformer
from scipy import ndimage

from common import DATA, RAW, ROOT, WORK, tehsils
from frontier.change import WC_BUILT
from frontier.tables import NEAR_CELLS

OUT = ROOT / 'docs' / 'figures'
BG, INK, MUTED, LINE = '#12181b', '#e8edef', '#93a1a7', '#3a464c'
ACCENT, SECOND, THIRD, GREY = '#38c5ec', '#d9a85b', '#a77bd8', '#5d6b72'
plt.rcParams.update({'figure.facecolor': BG, 'axes.facecolor': BG, 'savefig.facecolor': BG, 'text.color': INK,
                     'axes.edgecolor': LINE, 'axes.labelcolor': MUTED, 'xtick.color': MUTED, 'ytick.color': MUTED,
                     'font.size': 11, 'axes.titlesize': 13, 'axes.titlelocation': 'left', 'legend.frameon': False,
                     'axes.spines.top': False, 'axes.spines.right': False})
PLACES = {'Islamabad': (73.055, 33.72), 'Rawalpindi': (73.05, 33.60), 'New airport': (72.85, 33.552), 'Taxila': (72.80, 33.745),
          'Gujar Khan': (73.305, 33.255), 'Murree': (73.394, 33.907), 'Kahuta': (73.387, 33.591)}
CITY = (72.76, 33.32, 73.28, 33.78)  # lon/lat box for the close-up maps
to_utm = Transformer.from_crs(4326, 32643, always_xy=True)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255


def block_mean(mask, n):
    h, w = (s // n * n for s in mask.shape)
    return mask[:h, :w].reshape(h // n, n, w // n, n).mean((1, 3))


def paint(layers, shape):
    """Blend (share 0-1, colour) layers over the background."""
    img = np.ones((*shape, 3)) * rgb(BG)
    for share, colour in layers:
        a = np.clip(share, 0, 1)[..., None]
        img = img * (1 - a) + rgb(colour) * a
    return img


def furnish(ax, extent, km, names=PLACES):
    ax.set_xlim(extent[:2])
    ax.set_ylim(extent[2:])
    ax.set_aspect('equal')
    ax.axis('off')
    for name, p in names.items():
        x, y = to_utm.transform(*p)
        if extent[0] < x < extent[1] and extent[2] < y < extent[3]:
            t = ax.text(x, y, name, color=INK, fontsize=9.5, ha='center', va='center')
            t.set_path_effects([matplotlib.patheffects.withStroke(linewidth=2.5, foreground=BG)])
    x0, y0 = extent[0] + 0.03 * (extent[1] - extent[0]), extent[2] + 0.025 * (extent[3] - extent[2])
    ax.plot([x0, x0 + km * 1000], [y0, y0], color=INK, lw=2)
    ax.text(x0, y0 + 0.012 * (extent[3] - extent[2]), f'{km} km', color=INK, fontsize=9)


def credit(fig, text):
    fig.text(0.02, 0.012, text, color=MUTED, fontsize=8)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    z = np.load(WORK / 'maps.npz')
    year, built, low, high = z['year'], z['built_start'], z['low'], z['high']
    t = Affine(*z['transform'])
    area = tehsils()

    # 1. before and after
    n = 10
    b, c = block_mean(built, n), block_mean(year > 0, n)
    extent = (t.c, t.c + b.shape[1] * n * 10, t.f - b.shape[0] * n * 10, t.f)
    fig, axes = plt.subplots(1, 2, figsize=(12, 7.4))
    fig.subplots_adjust(0.01, 0.06, 0.99, 0.84, 0.02)
    for ax, layers, title in ((axes[0], [(b, GREY)], '2017: already built-up'),
                              (axes[1], [(b, GREY), (c, ACCENT)], '2018–2022: open land that became built-up')):
        ax.imshow(paint(layers, b.shape), extent=extent, interpolation='bilinear')
        area.boundary.plot(ax=ax, color=LINE, lw=0.7)
        furnish(ax, extent, 20)
        ax.set_title(title)
    fig.suptitle('Built-up land around Islamabad and Rawalpindi, from annual satellite maps', x=0.02, ha='left', fontsize=15)
    fig.legend(handles=[Patch(color=GREY, label='built-up in 2017'), Patch(color=ACCENT, label='became built-up (built two years running)')],
               loc='upper left', bbox_to_anchor=(0.01, 0.945), ncol=2)
    credit(fig, 'Impact Observatory / Esri annual land cover. "Built-up" there means settled ground, not only buildings. '
                'Boundaries © OpenStreetMap contributors.')
    fig.savefig(OUT / 'before_after.png', dpi=150)
    plt.close(fig)

    # 2. by year, split by how much the second map supports it
    d = pd.read_csv(DATA / 'cells.csv.gz')
    d = d[d.year > 0].assign(km2=d.cells / 1e4)
    kind = np.where(d.year > 2021, 'none', np.where(d.worldcover_built == 1, 'on', np.where(d.worldcover_near == 1, 'near', 'far')))
    p = d.groupby([d.year, kind]).km2.sum().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(9, 5.2))
    fig.subplots_adjust(0.08, 0.13, 0.98, 0.76)
    base = np.zeros(len(p))
    for k, colour, label in (('on', SECOND, 'WorldCover 2021 also maps a structure on that cell'),
                             ('near', ACCENT, 'WorldCover 2021 maps a structure within about 50 m'),
                             ('far', GREY, 'no structure nearby in WorldCover 2021'),
                             ('none', BG, 'after WorldCover ends: can’t be checked')):
        some = p.index[p[k] > 0]
        ax.bar(some, p[k][some], bottom=base[p[k] > 0], width=0.62, color=colour, label=label, edgecolor=MUTED if k == 'none' else BG,
               linewidth=1.2, linestyle='--' if k == 'none' else '-')
        base += p[k].to_numpy()
    for x, y in zip(p.index, base):
        ax.text(x, y + 1.5, f'{y:.0f}', ha='center', color=INK)
    ax.set_ylabel('km² a year')
    ax.set_xticks(p.index)
    ax.tick_params(length=0)
    ax.grid(axis='y', color=LINE, lw=0.5)
    ax.set_axisbelow(True)
    ax.spines['left'].set_visible(False)
    fig.suptitle('Open land that became built-up, by the first year it was mapped as built', x=0.02, ha='left', fontsize=14)
    fig.legend(loc='upper left', bbox_to_anchor=(0.01, 0.93), ncol=2, fontsize=9.5)
    credit(fig, 'Impact Observatory annual maps, checked against ESA WorldCover 2021. Later years had less time to fill with buildings by 2021.')
    fig.savefig(OUT / 'by_year.png', dpi=150)
    plt.close(fig)

    # close-up window
    x0, y0 = to_utm.transform(CITY[0], CITY[1])
    x1, y1 = to_utm.transform(CITY[2], CITY[3])
    c0, r0 = (int(v) for v in ~t * (x0, y1))
    c1, r1 = (int(v) for v in ~t * (x1, y0))
    w = np.s_[r0:r1, c0:c1]
    m = 4
    h_, w_ = ((s // m) * m for s in year[w].shape)
    ext = (t.c + c0 * 10, t.c + (c0 + w_) * 10, t.f - (r0 + h_) * 10, t.f - r0 * 10)
    small = block_mean(built[w], m).shape

    # 3. schemes by official status
    g = gpd.read_parquet(WORK / 'outlines_status.parquet').sort_values('ha', ascending=False)
    fig, ax = plt.subplots(figsize=(10, 10.6))
    fig.subplots_adjust(0.01, 0.045, 0.99, 0.84)
    ax.imshow(paint([(block_mean(built[w], m) * 0.28, GREY), (block_mean(year[w] > 0, m) * 0.6, GREY)], small), extent=ext)
    styles = [(['no match on the lists', 'name too general', 'needs review'], GREY, 0.15, 'no clear match on either list'),
              (['approved with conditions', 'larger than approved', 'approval incomplete', 'lists disagree'], THIRD, 0.5,
               'approval incomplete or conditional, outline much larger than approved, or lists disagree'),
              (['illegal'], SECOND, 0.5, 'on a CDA or RDA list of illegal schemes'),
              (['approved'], ACCENT, 0.55, 'on a CDA or RDA list of approved schemes')]
    for groups, colour, alpha, _ in styles:
        s = g[g.group.isin(groups)]
        s.plot(ax=ax, facecolor=colour, alpha=alpha, edgecolor='none')
        s.boundary.plot(ax=ax, color=colour, lw=1)
    area.boundary.plot(ax=ax, color=LINE, lw=0.8)
    labels = {n: tuple(g[g.name == n].to_crs(4326).geometry.iloc[0].representative_point().coords[0])
              for n in ('Blue World City', 'Capital Smart City', 'Bahria Enclave', 'Mumtaz City')}
    furnish(ax, ext, 5, {'Islamabad': PLACES['Islamabad'], 'Rawalpindi': PLACES['Rawalpindi'], **labels})
    fig.suptitle('Named residential areas on OpenStreetMap, by status on the official lists', x=0.02, y=0.98, ha='left', fontsize=15)
    fig.legend(handles=[Patch(facecolor=c, label=l, alpha=0.8) for _, c, _, l in styles[::-1]], loc='upper left',
               bbox_to_anchor=(0.01, 0.96), fontsize=10)
    counts = pd.read_csv(DATA / 'official_counts.csv').groupby('official_status')[['entries', 'with_outline']].sum().loc['illegal']
    credit(fig, f'CDA and RDA lists as published on 22 December 2026. Only {counts.with_outline} of their {counts.entries} "illegal" '
                'entries could be matched to an outline, so most listed schemes are not on this map.\nCDA sectors and villages are not drawn. © OpenStreetMap contributors.')
    fig.savefig(OUT / 'schemes.png', dpi=140)
    plt.close(fig)

    # 4. where the maps agree
    with rasterio.open(RAW / 'worldcover_2021.tif') as src:
        near = ndimage.maximum_filter(src.read(1) == WC_BUILT, NEAR_CELLS)[w]
    annual = (year[w] > 0) & (year[w] <= 2021)
    fig, ax = plt.subplots(figsize=(10, 10.6))
    fig.subplots_adjust(0.01, 0.035, 0.99, 0.84)
    ax.imshow(paint([(block_mean(built[w], m) * 0.22, GREY), (block_mean(annual & ~near, m), GREY),
                     (block_mean(annual & near & ~low[w], m), ACCENT), (block_mean(high[w] & ~annual, m), THIRD),
                     (block_mean(low[w], m) * 1.5, SECOND)], small), extent=ext)
    area.boundary.plot(ax=ax, color=LINE, lw=0.8)
    furnish(ax, ext, 5)
    fig.suptitle('Became built-up by 2021: where the two maps agree', x=0.02, y=0.98, ha='left', fontsize=15)
    fig.legend(handles=[Patch(color=SECOND, label='both maps say built'),
                        Patch(color=ACCENT, label='annual maps only, WorldCover structure within about 50 m'),
                        Patch(color=GREY, label='annual maps only, no structure nearby (darkest grey: built before 2018)'),
                        Patch(color=THIRD, label='WorldCover only')], loc='upper left', bbox_to_anchor=(0.01, 0.96), fontsize=10)
    credit(fig, 'Impact Observatory annual maps and ESA WorldCover 2021. Boundaries © OpenStreetMap contributors.')
    fig.savefig(OUT / 'agreement.png', dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    main()
