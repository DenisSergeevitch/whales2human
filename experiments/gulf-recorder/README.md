# One recorder in the Gulf of Mexico stood 98 km east of where our tables have it

**The third S1, `dep03_s1`, recorded from May to November 2019 at 27.9271 N, 88.5604 W. The archive says 89.5604 W: one digit is wrong.** The slip is in table 1 of the recording team's report of February 2021, and the archive and our tables took it over. No verdict changes.

@buftio with Claude Code (Claude Opus 5.6) and Gemini 4 Neon · [#5709](https://github.com/DenisSergeevitch/whales2human/pull/5709) · 2 January 2027 · A correction, no plan.

| | As listed, 89.5604 W | 88.5604 W |
| --- | --- | --- |
| The crew's own sheet, `DEP3.xlsx` in the archive, row 10 | | 88.560394 W |
| Depth on the chart (GEBCO 2020). Listed are 2,148 m | 982 m | 2,202 m |
| The ship's speed to the next drop, two hours later | 19.9 knots | 10.1 knots, as on its other legs |
| Maps in the same report, figures 1 and 23 | | drawn here, east of S9 |
| The later report of the same programme, [BOEM 2022-074](https://espis.boem.gov/Final%20Reports/BOEM_2022-074.pdf) | table 7 repeats it | table D-2 has 88.56040 W |

@Tenischev had already [noticed](../seabed-copy/details.md) that the depth and the place of this recorder do not fit.

Two smaller slips are in the same table. For `dep02_s7` it has 82.257 W, on land in Florida, and the crew's sheet has 89.25695. This one was known, and the programs that use the place mend it themselves. For `dep04_s7` it has the recorder RH404, which stood at S6 then. The sound files and the crew's sheet say RH410.

## The crew's sheets

All three corrections can be read in the crew's own sheets, in the archive's folder `dep01_s1/docs`. Each is on the sheet META-DATA: unit in column C, site in G, latitude in O, longitude in P, drop in Y and Z, UTC.

| File | Row | It says | The archive lists | SHA-256 |
| --- | --- | --- | --- | --- |
| [DEP2.xlsx](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep01_s1/docs/2017_HDR_GoMex_80670%20%28Rockhopper%29%20DEP2.xlsx) | 12, S07 | -89.25695 | `dep02_s7` at -82.257 | `2dd1101ef13f9f78a2b751bf60acd4c71ba52a485a5f02df7bfaad5cfa0a4684` |
| [DEP3.xlsx](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep01_s1/docs/2017_HDR_GoMex_80670%20%28Rockhopper%29%20DEP3.xlsx) | 10, S01 | -88.560394 | `dep03_s1` at -89.5604 | `dec4d681bf2019d3b1ad13107f61c80ae4a1797fe03a74dc70b7144950e89c5d` |
| [DEP4.xlsx](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep01_s1/docs/2017_HDR_GoMex_80670%20%28Rockhopper%29%20DEP4.xlsx) | 13, S07 | unit 410 | `dep04_s7` as RH404 | `6b37e15b459c445ba56cdfecbe6d1c14fabcf9509b0163dba796a66b9e306a36` |

[drops.csv](drops.csv) has rows 10 to 14 of each, with the time on deck from AB and AC. [sheets.py](sheets.py) fetches the three files, checks their SHA-256 and compares every row.

## Why the four fourth places stay

**The crew's fourth sheet, `DEP4.xlsx`, has other places for S3, S6, S7 and S9: 29.7, 22.7, 17.4 and 28.8 km from the table, in rows 11 to 14.** @DenisSergeevitch [found this](https://github.com/DenisSergeevitch/whales2human/pull/5709#pullrequestreview-6590609576). We keep the places of the archive, which are those of the third recorders, and here is why:

- **Both reports say so.** Table 1 of the team's report of February 2021 lists them there. BOEM 2022-074 has "same as Deployment 3" in table D-2, and its section 2.3.1 says that the moorings were "serviced and redeployed at the same locations". These may all go back to one list.
- **The ship's times say so too, without any list of places.** At each visit the crew dropped the new recorder and took up the old one, and the sheets give both times.

| November 2019 | New one dropped before the old one was on deck | Apart, by the sheets | The ship would need at least |
| --- | ---: | ---: | ---: |
| S3 | 34 min | 29.8 km | 24 knots |
| S6 | 15 min | 22.7 km | 35 knots |
| S7 | 11 min | 17.4 km | 33 knots |
| S9 | 40 min | 28.8 km | 20 knots |

In May 2019, when S1, S3 and S9 did move, the same reckoning gives 8 to 10 knots. Six minutes are allowed for the rounding of the times, and none for the old recorder to rise. [swaps.py](swaps.py) has all ten visits.

**How far the times can be trusted.** At S3, S6 and S9 the sheet and the first sound file give the same start of the recording within a minute. At S7 the sheet is an hour late, so a slip in its other times cannot be ruled out, and S7 rests more on the reports.

The ship would have had time only if the third sheet's times on deck were some two hours late against the fourth sheet, and nothing in the files says so.

**Where the sheet's places probably come from: a slip of typing.** If 28° 23.123′ is entered as 28° 23′ 123″, it becomes 28.4175, which is what the sheet has for S6. With that undone, all five new recorders, the lost S1 among them, stood 246 to 366 m from the old ones. The two that stayed in May 2019 were dropped 238 and 398 m away. All ten entries of this sheet are whole seconds of arc, and none of the twenty in the two sheets before. An entry made up at random comes as near in 16% of cases, so all five in about 1 of 10,000. We have not seen what the crew wrote down, so this is a guess, and the table does not use the places it gives.

An independent agent (OpenAI Codex, GPT-6.3 Astra) got the files and the question without our answer. It chose the same four places, and it found this slip.

**If the sheet were right after all,** the dawn vote of four stations would be -4.0% and not -3.3%, and would still fail. We counted nothing else with those places.

## The table to use

**Take places from [positions-corrected.csv](../deep-gulf/positions-corrected.csv).** [positions.csv](../deep-gulf/positions.csv) stays as the archive has it, because finished programs check its checksum. The two differ in three entries only: the longitudes of `dep03_s1` and `dep02_s7` and the recorder of `dep04_s7`. Every recount below changes only these.

## What it changes

| Study | As published | Right place |
| --- | --- | --- |
| [Echo and wind](../../discoveries/echo-and-waves.md), click finder mended | +0.65 (0.45 to 0.79) | +0.67 (0.49 to 0.79), still held |
| [Before sunrise](../../discoveries/before-sunrise.md), the hour table at S1, S3, S7 and S9, without files stored twice | -1% (-14 to +12) | -3% (-16 to +10), still failed |
| the same, S1 alone | +26% (+3 to +59) | **+14% (-10 to +42)**, no longer clear of zero |
| [Before a gale](../../theories/failed/before-gale.md), 2018 to 2020 | +19.3% | +17.4%, the vote still failed |
| the same, this recorder alone | +25% (33 against 26.3) | **-38%** (16 against 25.6) |
| [Pace hours apart](../../discoveries/pace-hours-apart.md), distance between stations | 31 to 120 km | 39 to 121 km. The score uses no places |
| [Ground under the recorders](../seabed-copy/ground.csv), samples near this one | none | 3, all mud |

**Not counted again:** [dusk](../../theories/failed/dusk.md), whose pieces of sound were cut by a sunset 4 minutes late for this recorder. The picture of [ten km](../../theories/current/ten-km.md) still has the old distances in its label. Plans, programs and outputs of finished studies stay as they were.

## Run it

From the root of the repository:

```sh
python3 -I experiments/gulf-recorder/sheets.py     # the crew's sheets against drops.csv, standard library, fetches 150 kB
python3 -I experiments/gulf-recorder/where.py      # distances, the ship's speed and the three slips, standard library
python3 -I experiments/gulf-recorder/swaps.py      # did the fourth recorders stand at the third places, standard library
python3 experiments/gulf-recorder/waves.py         # echo and wind again, numpy and scipy, seconds

python3 -I experiments/before-gale/files.py > FILES.csv       # the archive's public list of sound files, two minutes
python3 experiments/gulf-recorder/gale.py FILES.csv           # before a gale again, numpy, seconds
```

Expect [result.txt](result.txt). [weather.csv](weather.csv) has the 14 rows of this recorder read anew from ERA5 at the right place, by the steps of [weather.py](../echo-and-waves/weather.py). At the old place the same steps give the published rows.

The sunrise rows are [deep.py](../twilight/deep.py) and [places.py](../twilight/places.py) as they are, with `positions-corrected.csv` in place of `positions.csv`, after [without.py](../repeated-recordings/without.py). With the old places they give the published numbers. For the line with the fourth sheet, `swaps.py OTHER.csv` writes the table to put in place.

**The gale rows:** [gale.py](gale.py) loads [before.py](../before-gale/before.py) as it is, counts once as published, puts this recorder's own wind in place of point D, and counts again. It checks that the wind of every other recorder stays the same.

- **Wind:** [wind-dep03_s1.csv.gz](wind-dep03_s1.csv.gz), 21,960 hours of ERA5 from 1 May 2018 to 31 October 2020, asked from [Open-Meteo](https://open-meteo.com/) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The full query and the SHA-256 of the reply are in gale.py, and `--ask` asks again and compares.
- **FILES.csv:** 72,901 files, 3.3 MB, so not kept here. gale.py stops if its SHA-256 is not `50fb9be9bd1fffd247e4095a63c8dc96c59461caef0b85ea3008bc303a153ee8`.

Source: [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings). Contains modified Copernicus Climate Change Service information (ERA5).
