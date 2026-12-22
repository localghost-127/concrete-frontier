# Method notes

## Study area

Islamabad Capital Territory and the tehsils of Rawalpindi and Murree districts (one district until 2022), 6,112 km², from OSM administrative boundaries.

I didn't use geoBoundaries. Its ADM2 Rawalpindi, sourced from Wikipedia, takes in part of Chakwal tehsil. Its ADM3 Islamabad leaves out the south-east of the territory, including Soan Gardens and CBR Town, which CDA's own list places in Zone 5. On the geoBoundaries ADM3 area the headline would be 21 to 304 km² (annual maps 293), so the choice hardly moves it.

## Conversion rule

Open land is Impact Observatory class trees (2), crops (5), bare (8) or rangeland (11) in 2017. The conversion year is the first year from 2018 that is built (7) and followed by another built year. Water and flooded vegetation are left out.

| Variation | km² first built 2018–2022 |
|---|---|
| Rule as stated | 376 |
| and still built in 2023 | 348 |
| and open in 2018 as well as 2017 | 290 |
| Built in any year from 2018 to 2022, no persistence | 439 |

Another 57 km² was first built in 2023 and can't be confirmed yet. Going the other way, 37 km² that was built in 2017 is not built in 2023. Buildings rarely vanish on that scale, so it gives a feel for the error in single maps. By the same two-year rule as conversion, 49 km² went from built to open by 2021. The 2018 figure leans on one map (2017) being right about the starting point, so don't read the year-to-year changes as a trend.

## Agreement between maps

Built or not, over the whole study area:

| Compared with | Year | Cell | Agreement | IoU of built | Cohen's kappa |
|---|---|---|---|---|---|
| WorldCover | 2020 | 10 m | 84% | 0.34 | 0.44 |
| WorldCover | 2021 | 10 m | 84% | 0.36 | 0.45 |
| GHSL | 2020 | 100 m | 92% | 0.70 | 0.77 |

The full 2 × 2 counts are in `data/agreement.csv` and the class-by-class table for 2021 in `data/classes_2021.csv`. In 2021 the annual maps have 1,496 km² built and WorldCover 553 km²; 97% of WorldCover's built land is inside the annual maps' built land. So the two mostly nest: one draws settlements, the other the structures in them.

For GHSL, a 100 m cell is built in the annual maps if at least half of it is. GHSL gives square metres of building per cell, so I took the cut-off that marks the same number of cells. That tests whether they agree on *where*, not on *how much*. GHSL's 2020 layer is modelled forward from 2018 images.

I didn't subtract WorldCover 2020 from 2021 to get change. They were made with different versions of the algorithm, and the difference would mix real change with the update.

## Range

- Low: converted by 2021 under the rule, and built in WorldCover 2021.
- High: open in 2017, and either converted by 2021 or built in WorldCover 2021. This includes structures older than 2017 that the 2017 annual map missed.
- "Structure nearby": at least one WorldCover built cell in the 11 × 11 cells (110 m) around the cell. It is supporting evidence, not proof. 65% of converted land passes and 6% of open land that was never mapped as built, but 60% of converted land is within 50 m of land built in 2017, so the plain comparison mostly measures location. Weighting the never-built land to the same distances from 2017 built land (10 m steps) raises its share to 34%. Counting only WorldCover structures on land that wasn't built in 2017, the shares are 42% (38–45%) and 6% (6–7%). The intervals are 95%, from drawing 5 km blocks 1,000 times, because neighbouring cells aren't independent. The share falls for land dated later, from 48% for 2018 to 28% for 2021. The comparison allows for distance to older settlement and nothing else, such as slope or density, and WorldCover doesn't date its structures. Everything, with the figures by tehsil, is in `data/evidence.csv`.

## Patches

A patch is a group of cells converted by 2021 that touch, corners included. Infill beside a town counts as a patch of its own, so a small patch isn't always a small settlement. Joined to land built in 2017, 87% of converted land is in blocks over 10 ha.

## Roads

Distances are to the nearest of the five roads in `config/osm_tags.yaml`, worked out on a 50 m grid. The new airport road is Airport Avenue and Airport Way. Srinagar Highway stops where it becomes the Murree road (N-75).

## Schemes

- Outlines: 374 named OSM areas of at least 1 ha, by the tags in `config/osm_tags.yaml`. Smaller outlines are drawn over larger ones, and areas matched to a list over all others, so no land is counted twice.
- Lists: CDA registered schemes (69) and illegal schemes (165); RDA approved (78) and illegal (610). RDA's site also has an "unapproved" list, which was empty on 22 December 2026. The lists contain repeats, which I left in the counts.
- "Approved" for CDA means layout plan approved and NOC issued. If either is missing or cancelled, the group is "approval incomplete". For RDA it means the entry is on its approved list. If the note says something was withdrawn, not granted, cancelled, illegal or in court, the group is "approved with conditions". Many other notes say a deed is pending; those stay in "approved", and every note is kept in `data/scheme_matches.csv`.
- "Larger than approved": the outline is more than 1.5 times the area in the approval note.
- An authority's lists apply only where at least 5% of an outline is in its area. The same name on the other authority's list goes to review.
- When two names share their only distinctive word ("PWD Housing Society" and "Pak PWD Employees Housing Scheme"), or one is the other's initials, the pair goes to review.
- An entry that names two schemes ("A & B"), or a block with the same name, also goes to review. Safari Homes and Khalid Block are there because RDA's illegal list has "Safari Homes & Khalid Block Bahria Town".
- Names with a personal title (such as "Ch."), and land subdivisions that carry only an owner's name, are left out of the files in this repository.
- `data/scheme_matches.csv` has the best match on each list for every outline, with its score. The official name is left blank below 80, where the closest name means nothing.

## Matches settled by hand

`review/needs_review.csv` holds the close names and the decision on each: 27 yes, 72 no, 17 left blank. The reason for each is in the file, along with the location the list gives. Where a decision puts an area in the "illegal" group, it rests on:

- Police Foundation: CDA's entry says O-9, and OpenStreetMap has "O-9 NPF Islamabad" inside the outline.
- Police Foundation Housing Society, a separate outline: RDA's entry says Rawat, which is 2.4 km from it.
- Gulberg Town: CDA's entry says Lehtrar Road, which touches the outline.
- PWD Housing Society: CDA's illegal list has one PWD entry, Pak PWD Employees Housing Scheme, under Zone 5, and this is the only PWD scheme mapped there.
- Safari Homes and Khalid Block: RDA's entry names the two together, at Takht Pari, and on the map they are neighbours. One of the Safari Homes sectors, E, is on the Islamabad side of the boundary, but it belongs to the same scheme.

When a name is ruled out, the next closest one on the same list is looked at, until one is accepted or left open, or none scores 80 or more. A no means a different name, or another phase or place. A blank means the outline could be the listed phase or its neighbour, or that two entries fit equally well.

## Spot check

`review/spot_check.csv` has 25 cells converted by 2021 and 25 that were never built in any annual map and aren't built in WorldCover 2021, drawn at random within each tehsil. Land that only WorldCover calls built isn't sampled. Each place was viewed in Google Earth at the last image before the end of 2017 and before the end of 2021, in a view about 600 m wide with the cell at the centre. The image dates are in the file; three views hadn't finished loading, so their dates are blank. Where the 2021 view was from 2018, a 2022 image was used instead. Five "2021" images are from 2020. Two of those are converted cells, so I had them looked at again on a September 2022 image, after the answers were known: both were still fields.

- An AI model (Claude) read the images once. The readings were committed before they were joined to `review/spot_check_key.csv`, which has the map's answers. That file was already in the repository. There was no second reader.
- Classes: *open*; *laid out* (housing streets or plots, or ground graded for them); *settled* (a yard, street, plot or cleared lot in or beside a development); *building*. "Settled" is generous, because the annual maps mean whole settled areas.
- Converted cells: 15 open in 2021, 5 changed from open to settled, 5 already laid out or built in 2017. Unchanged cells: 24 of 25 open in 2021, none changed.
- Weighted by each tehsil's converted area, 20% (9–39%) changed from open to settled, which is 25 to 113 km² of the 289 km². Counting everything settled by 2021, whenever it began, gives 39% (23–59%, 66 to 170 km²). Counting the two borderline places as unchanged gives 12% (4–31%, 13 to 89 km²).
- The intervals are 95% Wilson intervals with the sample size reduced for uneven weights. They cover sampling only, not misread images. Two of the five changed places (a lot cleared beside a road, and ground cleared beside a house) are borderline, and so is one open one (a terrace between houses).
- With none going from open to settled among 25 unchanged places, the check can't measure conversion the maps missed.
