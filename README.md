# Concrete frontier: land that became built-up around Islamabad and Rawalpindi

How much farmland and open land around Islamabad–Rawalpindi became built-up after 2017, where, and how much of it lies inside housing schemes that the development authorities list as illegal?

![Checks](https://github.com/localghost-127/concrete-frontier/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/code-MIT-lightgrey)

<p align="center"><img src="docs/figures/before_after.png" width="900" alt="Two maps: land already built-up in 2017, and open land that became built-up in 2018 to 2022"></p>

## Headline numbers

| Question | Answer |
|---|---|
| Open land that became built-up, 2018–2021 | **20 to 301 km²** out of 4,809 km² that was open in 2017 |
| The annual maps alone | 289 km² by 2021, and another 87 km² first built in 2022 that no second map can check |
| How much of the annual maps' figure held up in 25 random converted places, checked in dated high-resolution images | 5 of 25 converted places had been open land in 2017 and were settled by 2021. Weighted by area that is 20% (9–39%), or about **25 to 113 km²** of the 289 |
| Converted land (annual maps) with a WorldCover structure within about 50 m, on land not mapped as built in 2017 | 42% (38–45%), against 6% (6–7%) of never-built open land at the same distances from older settlement |
| Converted land inside a named OpenStreetMap area | 26% where both maps agree; 11% on the annual maps |
| Inside schemes listed as illegal by CDA or RDA | 0.15 to 0.73 km² in the schemes I could place so far. **Not an estimate of the total**: only 15 of 775 list entries could be matched to an outline |

**Why the range is so wide.** The two satellite products mean different things by "built". The annual maps mark whole settled areas, including yards, empty plots and streets. ESA WorldCover marks only structures, cell by cell. The low end counts cells both maps call built by 2021, the high end cells that either does. In both cases only the annual maps say the land was open in 2017. This is not a confidence interval, and the true figure could lie outside the range. The spot check shows that much of what the annual maps add isn't real change, but it can't cap the total, because it can't measure what the maps missed.

## What I found

1. **Much of what the annual maps call converted looks the same as before.** Of 25 random converted places, 15 were still fields, trees or open ground around 2021, often close to houses. By area that is 61% (41–77%). 5 had become part of a settlement: a plot, a yard or a cleared lot. The other 5 were already built or laid out as housing in 2017. So 20% (9–39%) changed from open land to settlement. If the two borderline places count as unchanged it is 12% (4–31%), and if everything settled by 2021 counts, whenever it began, 39% (23–59%, or 66 to 170 km²). Of 25 random unchanged places, 24 were open in 2021 and none had gone from open to settled. So the annual maps' 289 km² overstates what they mark as converted. This doesn't cap the total, because the check can't put a figure on conversion the maps missed: open land is so large that even a few misses in a hundred would add up to a lot.

The items below describe what the maps mark as converted. The spot check suggests much of it isn't, and the error may differ from area to area.
2. **The amount depends on what counts as built.** The high end is about 15 times the low end. 65% of the land the annual maps call converted has a WorldCover structure within about 50 m, but 34% of never-built land at the same distances from older settlement does too. Counting only structures on land that wasn't built in 2017, the gap is clearer: 42% (95% interval 38–45%) against 6% (6–7%). So the second map supports there being buildings around much of this land. It can't show when they were built: a settlement the 2017 map missed would pass too. The support is weakest in the hills (12% against 5% in Murree) and strongest in Rawalpindi Saddar (64% against 11%). A structure within 50 m isn't the same as a changed cell, though: several of the spot-check places that hadn't changed are fields beside houses.
3. **What it was before.** By the annual maps, 43% was cropland, 46% rangeland (grass and scrub), 11% trees and 1% bare ground. Cropland lost: 5 to 128 km².
4. **Where.** Islamabad Capital Territory has the largest share (32% where both maps agree, 27% on the annual maps). Rawalpindi City lost the largest part of its open land (2.3% to 24.7%). Conversion was more common near main roads: 1.3% to 13.2% of open land within 1 km of one, against 0.2% to 4.6% beyond 10 km. There is far more open land out there, though, so it still adds up to 4 to 126 km².
5. **Schemes.** 74% (both maps) to 89% (annual maps) of converted land is outside every named area on OpenStreetMap, so its legal status can't be read from these sources at all. Only 6.0% and 2.7% lies in an outline I could tie to an entry on an official list.
6. **Small or large.** On the annual maps 55.3% of converted land is in patches under 10 ha, where a growing village and a small scheme look the same, and 44.7% in larger ones. A patch here is new land only: joined to what was already built in 2017, 87% is part of a block over 10 ha. Much of the change is at the edge of existing settlement.
7. **Longer view.** GHSL, which estimates building footprints, shows growth of 5.5 km² a year in 2000–2005, 6.6 in 2005–2010, 6.9 in 2010–2015 and 5.0 in 2015–2020. Its 2020 layer is modelled forward from 2018 images, so it can't settle whether growth sped up or slowed down after 2015.

### By tehsil, 2018–2021

| Area | Both maps (km²) | Annual maps (km²) | Either map (km²) | Share of 2017 open land (annual maps) |
|---|---|---|---|---|
| Islamabad Capital Territory | 6.6 | 77.6 | 80.2 | 13.3% |
| Rawalpindi City | 1.9 | 20.2 | 20.8 | 23.9% |
| Rawalpindi Cantonment | 3.1 | 27.8 | 29.3 | 6.6% |
| Rawalpindi Saddar | 2.2 | 17.9 | 20.8 | 2.3% |
| Taxila | 2.9 | 28.7 | 29.6 | 15.0% |
| Gujar Khan | 2.1 | 34.1 | 36.1 | 2.7% |
| Kallar Syedan | 0.6 | 16.9 | 17.4 | 3.8% |
| Kahuta | 0.7 | 28.4 | 28.8 | 5.5% |
| Kotli Sattian | 0.2 | 19.8 | 19.9 | 7.3% |
| Murree | 0.2 | 17.5 | 17.8 | 7.2% |

### By patch size, 2018–2021

| Patch of newly converted land | Both maps (km²) | Annual maps (km²) | Share of converted land (annual maps) |
|---|---|---|---|
| under 1 ha | 1.9 | 44.9 | 15.6% |
| 1–10 ha | 6.1 | 114.6 | 39.7% |
| over 10 ha | 12.4 | 129.2 | 44.7% |

Patches are drawn from the annual maps, so land only WorldCover calls built isn't in this table.

### Islamabad sectors with the most converted land, 2018–2021

| Sector | Both maps (ha) | Annual maps (ha) | Either map (ha) |
|---|---|---|---|
| I-14/2 | 7 | 36 | 36 |
| I-16/2 | 7 | 30 | 31 |
| I-12 | 3 | 27 | 35 |
| I-15/4 | 0 | 22 | 22 |
| I-16 | 9 | 15 | 27 |
| G-12 | 0 | 15 | 15 |
| I-14/1 | 2 | 14 | 14 |
| I-14 | 1 | 12 | 12 |
| I-15/1 | 1 | 10 | 10 |
| I-16/3 | 4 | 10 | 12 |

Only sectors named on OpenStreetMap, 97 areas in all. A whole sector's row leaves out sub-sectors that are drawn separately.

### By distance from the nearest main road, 2018–2021

Main roads are Srinagar Highway, GT Road, Islamabad Expressway, Motorway M-2 and the new airport road.

| Distance | Both maps (km²) | Annual maps (km²) | Either map (km²) | Share of 2017 open land (annual maps) |
|---|---|---|---|---|
| 0–1 km | 2.8 | 24.5 | 27.9 | 11.6% |
| 1–2 km | 2.4 | 23.4 | 24.1 | 10.3% |
| 2–5 km | 6.7 | 65.2 | 67.6 | 9.4% |
| 5–10 km | 4.4 | 52.6 | 54.7 | 5.5% |
| over 10 km | 4.1 | 123.1 | 126.4 | 4.5% |

### Within 2 km of each road, 2018–2021

| Road | Both maps (km²) | Annual maps (km²) | Either map (km²) | Share of 2017 open land (annual maps) |
|---|---|---|---|---|
| Srinagar Highway | 1.4 | 13.0 | 13.4 | 28% |
| Islamabad Expressway | 0.9 | 6.9 | 7.2 | 21% |
| New airport road | 0.8 | 6.2 | 6.4 | 29% |
| GT Road | 2.1 | 26.2 | 27.3 | 13% |
| Motorway M-2 | 1.6 | 9.9 | 12.3 | 6% |

The areas around different roads overlap, so these rows can't be added up.

### By official status of the mapped area, 2018–2021

| Group | Outlines | Both maps (km²) | Annual maps (km²) | Either map (km²) | Share of all converted land (annual maps) |
|---|---|---|---|---|---|
| On an approved list | 20 | 0.90 | 5.96 | 6.19 | 2.1% |
| On an approved list, with conditions in the note | 2 | 0.02 | 0.42 | 0.43 | 0.1% |
| On an approved list, but the outline is over 1.5 times the approved area | 4 | 0.05 | 0.56 | 0.66 | 0.2% |
| CDA: layout plan or NOC missing or cancelled | 4 | 0.05 | 0.21 | 0.22 | 0.1% |
| Listed as illegal | 19 | 0.15 | 0.69 | 0.73 | 0.2% |
| The two lists disagree | 2 | 0.04 | 0.07 | 0.07 | 0.0% |
| Needs review | 12 | 0.98 | 5.25 | 5.38 | 1.8% |
| Sector of the CDA grid | 97 | 0.40 | 2.74 | 3.04 | 0.9% |
| Named, no match found by name | 122 | 1.18 | 7.79 | 7.85 | 2.7% |
| Name too general to match, or not in Latin letters | 64 | 1.46 | 6.84 | 6.88 | 2.4% |
| Village | 28 | 0.05 | 0.80 | 0.80 | 0.3% |
| Outside any named area | – | 15.14 | 257.38 | 268.52 | 89.1% |

Status comes from the lists CDA and RDA had on their websites on 22 December 2026. It is their current status, not the status when the land was built on. Notes on the groups:

- **Listed as illegal.** One area, Yar Muhammad Society (CDA list), makes up 63% of the annual-map figure. The name is the same and CDA's entry says Banni Gala; the outline is about 4 km from the point OpenStreetMap labels Bani Gala, but Bani Gala Road runs through it. CDA lists it under Zone 3, while Park View City right next to it is under Zone 4, and I haven't checked the outline against a zone map. So it is probably the same site, but not confirmed. Also, 4 of the 19 show no conversion on the annual maps even by 2022. By 2022 the same areas reach 1.35 km² on the annual maps, 45% of it in Blue World City (RDA list).
- **Approved, with conditions.** RDA's list has Taj Residencia with the note "sanction letter withdrawn", and three of its blocks (Blue Bell, Cosmos, Lotus) are on RDA's illegal list. For Qurtaba City the note says the extension is illegal.
- **Needs review.** The name was close to a listed one, and I couldn't settle by hand whether it is the same scheme. Most are phases, blocks or extensions whose limits aren't on the map. 11 of the 12 have a possible match on an illegal list; they hold 5.3 km² of converted land on the annual maps. Some of those possible matches will be wrong.
- **The lists disagree.** Safari Valley's Rafi Block is part of a scheme on RDA's approved list, and RDA's illegal list has "Raffi Block Bahria Town" at the same place. Safari Villas 2 is on RDA's approved list, and CDA's illegal list has Bahria Safari Villas-II. The Safari Villas 2 outline is in Islamabad, and its size fits RDA's approval.
- **Same name, other authority.** CDA lists OPF Housing as approved, and RDA lists a scheme of the same name as illegal. The outline is in Islamabad, so I went by CDA's list.
- **Name too general.** Mostly lettered or "Overseas" sectors that look like parts of larger developments. They hold more converted land than all the groups tied to a list, so outlines of the parent schemes would help most here.
- Close names were settled by hand: 27 yes, 72 no and 17 left open. The reason for each is in the file. Where the list gives a location I used it. All other matches are by name only. "No match" means no match found by name, not that the scheme is missing from the lists. Faisal Town Phase 1 is one example: RDA's approved list has "Faisal Town (Rev & Extension)", which is too different for the name matching. A listed scheme can also lie inside an area mapped as a village, such as Morgah or Jhangi Sayedan.
- List entries aren't schemes one for one: RDA's illegal list repeats some names.

<p align="center"><img src="docs/figures/by_year.png" width="720" alt="Converted land by year, split by how far WorldCover supports it"></p>
<p align="center"><img src="docs/figures/agreement.png" width="720" alt="Close-up map of where the two land cover maps agree on converted land"></p>
<p align="center"><img src="docs/figures/schemes.png" width="720" alt="Named residential areas coloured by their status on the official lists"></p>

## Method in brief

- **Conversion rule.** A cell counts if it was crops, rangeland, trees or bare ground in 2017, then built in at least two years running. A cell first built in 2023, the last year, can't pass and isn't counted.
- **Range.** Low: converted by 2021 and built in WorldCover 2021. High: open in 2017 and built by 2021 in either.
- **Schemes.** OSM names are matched to official names with `rapidfuzz`. A score of 90 or more is accepted, 80 to 89 goes to [`review/needs_review.csv`](review/needs_review.csv) to be settled by hand, below 80 is no match. A different phase, block or extension can never be accepted automatically.

Details, agreement tables and sensitivity checks: [`notes/method.md`](notes/method.md). Plain-English version: [`docs/case-study.md`](docs/case-study.md).

## Run it

```
python -m venv .venv
.venv/Scripts/python -m pip install -e ".[geo,figures,dev]"     # .venv/bin/python on Linux and macOS
.venv/Scripts/python scripts/download.py      # about 200 MB, mostly the OSM extract, which goes to ../data/
.venv/Scripts/python scripts/extract_osm.py
.venv/Scripts/python scripts/run_schemes.py
.venv/Scripts/python scripts/run_change.py
.venv/Scripts/python scripts/make_figures.py
.venv/Scripts/python -m pytest
.venv/Scripts/python -m frontier.results      # checks the result numbers in this file against data/
```

The last two need only what is in the repository. The official lists and the OSM extract change over time, so a fresh download will give slightly different scheme results.

## Limits

- **The check is small and nobody visited.** It is 50 places, seen once in Google Earth's dated images by an AI model. The readings were committed before they were compared with the map's answers, which were in a separate file. No second reader has gone over them, and 25 per group leaves a wide interval, which covers the luck of the draw and not misread images. The "2021" images run from 2020 to 2022, depending on what Google Earth has. Some places are borderline, such as a cleared lot. The readings are in [`review/spot_check.csv`](review/spot_check.csv) and the map's answers in `spot_check_key.csv`.
- **"Built" isn't "housing".** It includes roads, industry, markets and public buildings.
- **The annual maps also run backwards.** By the same two-year rule, 49 km² went from built to open by 2021. Land rarely does that, so it is a sign of how much error there is. It can't simply be subtracted from the total: there was 3.8 times as much open land as built land in 2017, so more open land to get wrong.
- **The 2017 starting point rests on one map.** A mistake in the 2017 map would show up as land converted in 2018. Without that year the low end is 10 km² instead of 20, and the annual maps give 203 km² instead of 289. For the same reason, don't read the yearly bars as a trend.
- **The illegal-scheme figure can't be scaled up.** The matched outlines are the ones volunteers happened to draw, not a random sample of the lists.
- **A village and a gated scheme can look alike from space.** 55% of converted land on the annual maps is in patches under 10 ha, where the maps can't tell one from the other.
- **The high end includes some older structures.** Where WorldCover sees something in 2021 that the 2017 map missed, such as parts of the M-2 motorway, it counts as new.
- **OSM boundaries.** The study area uses OSM's tehsil boundaries. The new airport itself is just outside, in Attock District.

## Data and credits

Land cover: Impact Observatory / Esri annual LULC v02 (CC BY 4.0); ESA WorldCover 2020 v100 and 2021 v200 (CC BY 4.0); both from Microsoft Planetary Computer. Built-up surface: GHSL GHS-BUILT-S R2023A, European Commission JRC (CC BY 4.0). Roads, outlines and boundaries: © OpenStreetMap contributors (ODbL), Geofabrik extract. Comparison boundaries: geoBoundaries ADM3 (ODbL). Scheme lists: Capital Development Authority and Rawalpindi Development Authority websites. Files, addresses, dates and checksums are in [`data/sources.csv`](data/sources.csv). Code: MIT.
