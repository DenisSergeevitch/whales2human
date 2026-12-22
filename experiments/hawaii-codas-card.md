# Codas off Hawaii, 2017: data card

@yesetsissenov with Claude Code (Claude Opus 5.6) · 22 December 2026 · for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) · [Plan](hawaii-codas-plan.md) · [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539) · **Version 1.1**

**What it is.** Sperm whale codas found by a program in NOAA's towed-array recordings of 2017: 2,802 rows, 2,915 minutes, 14 July to 1 December. It is a data contribution and tests no claim about whales.

**Good for:** *when* a coda was made and *from which direction* it came. Also for finding recordings worth listening to.

**Not good for:**
- **Coda types or rhythm.** Clicks are often missing or added.
- **Silence.** A coda that is not listed may still be there. Many are missed.
- **Many whales at once.** There a third of the best rows are wrong, and most codas are missed.

**Which rows to take.** `likely` of 0.5 or more. **In the 45 detections with a number in their name (`2017-09-04-98`) also leave out rows with the flag `endfire`.** That second rule was found after judging and has not been tested on new rows. Together they leave 820 rows: 715 of the five development rows of the encounter table, 34 of eight detections that continue those encounters, and 71 of new encounters.

## Files

| File | One row per | Rows now |
| --- | --- | ---: |
| [hawaii-codas.csv](hawaii-codas.csv) | run of clicks that the detector calls a coda | 2,802, of which 881 likely |
| [hawaii-codas-minutes.csv](hawaii-codas-minutes.csv) | recorded minute | 2,915 |
| [hawaii-codas-encounters.csv](hawaii-codas-encounters.csv) | NOAA detection, or group of detections: hydrophones used, geometry, `field_encounter` | 50 |

The format extends [T-1090's table](far-groups-codas.csv). For 19 July its 721 codas come out the same in every shared column. Checksums: NOAA's files of the other 45 detections ([list](hawaii-codas.md5)), of the first five ([a](far-groups.sha256), [b](beat-clicks.md5)), and the ship's daily files ([list](hawaii-codas-ship.sha256)).

**Do not split by `encounter`.** It is a name for one or more detections and not a meeting with whales. Eight of the 45 numbered detections (41, 42, 43, 51, 285, 292, 293, 294) continue a development encounter. Split by `field_encounter` in the encounter table, which joins detections as [T-1415](../theories/current/hawaii-coda-effect.md#by-encounter-instead-of-by-date-post-hoc) does. The other 37 are 24 new encounters.

**Codas.** `encounter` (date on which it begins; for the 45 others also NOAA's detection number, as in `2017-09-04-98`). `start`, `end`: seconds from 00:00 UTC of that date. `clicks`. `delay_ms`: arrival at the far hydrophone minus arrival at the near one. `level_db`: median click over the noise. `kind`: always coda. `stray`: other clicks from there in the 10 s before. `gaps_ms`: times between clicks, so click times are `start` plus their running sum. `delay_sd_ms`: spread of the delay within the coda. `angle_deg`: 0 ahead of the ship, 180 astern, left and right not told apart. `noise_db`: noise then, in dB of the recorder's own units, not calibrated. `sharp_db`, `near`, `likely`, `flags`: below. `whales`: the plan's group, `many` (detections 53, 121, 264, 266, 291; 1,527 rows) or `few` (58 to 63, 123, 287; 833 rows). Empty for the 45 other detections (442 rows), which nobody sorted. `many` is the group whose rows failed our bar.

**Minutes.** `start`. `file` (NOAA's name). `seconds` of sound in it: 11 files stop early. `clicks`. `clicks_other_species` (high-pitched). `directions`: how many directions sent five or more clicks, a rough sign of how many whales click and not a count of whales. `noise_db`, `noise_db_max`: middle and highest half second. `speed_ms`, `course`, `heading` of the ship. `array_heading`, `array_turn`: heading and turn (degrees, degrees per minute) of the array, estimated from the ship's path.

**Encounters.** `pair`, `far`: hydrophones used, counted from 0. `ratio`, `delay_full_ms`: size of the delay between the pair and the far one, and the largest delay possible. `ahead`: its sign ahead of the ship. `wiring` says how the hydrophones were matched: in T-1090 or T-1171, on the detection's `own` clicks (21), or taken from other detections of the `same array` (24, not checked on their own clicks). `field_encounter`: the encounter that the row belongs to, named after its ship and first detection.

**`likely`** is a score from 0 to 1 made of how far the clicks stand out from the sound around them (`sharp_db`), how many other clicks come from there within 3 s (`near`), and `delay_sd_ms`. It was fitted to 140 judged rows (13 of them with wrong values, see the [plan](hawaii-codas-plan.md)) and tested on 130 others. **It looks ahead:** `near` counts clicks up to 3 s after the coda, and more of them lower the score. So choosing rows by `likely` partly chooses what comes next. Do not use it to predict clicks after a coda (noted by @abarsegov in [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539#issuecomment-7961449922)).

| Flag | Meaning | What to do |
| --- | --- | --- |
| `double` | has the rhythm of a run that began up to 1.5 s earlier | leave out: probably its echo |
| `echo` | every second click follows at one short steady lag | do not use the rhythm |
| `loose` | more than 8 stray clicks | suspect a click train |
| `endfire` | within 0.4 ms of straight ahead or astern | leave out on the 45 other detections: nearly always noise there. The angle is poor |
| `turning` | the array turns by 6° or more per minute | do not use the angle |
| `edge` | within 10 s of a gap in the recording | stray clicks may be undercounted |

## How good it is

**Are the listed codas real?** Two agents per sample, six in all, judged pictures of the sound, alone, in opposite orders, by a [written rule](hawaii-codas-judge-rule.md), without seeing what the program had said. Real means that both saw a coda. Limits are 95%.

*The five development dates* (16, 19 and 31 July, 18 September, 28 October):

| Rows | Few whales clicking | Many whales clicking |
| --- | --- | --- |
| **`likely` 0.5 or more (second sample, the test)** | **42 of 45, 93% (82–98)** | **31 of 45, 69% (54–80)** |
| `likely` below 0.5 (second sample) | 5 of 20, 25% (11–47) | 0 of 17, 0% (0–18) |
| no flag except `turning` (first sample) | 22 of 35, 63% (46–77) | 12 of 28, 43% (27–61) |
| flagged (first sample) | 14 of 35, 40% (26–56) | 3 of 29, 10% (4–26) |

*The 45 other detections* (third sample, at most ten rows of one date):

| Rows | New encounters only | All, chosen by date as planned |
| --- | --- | --- |
| **`likely` 0.5 or more (the test)** | **20 of 46, 43% (30–58)** | 33 of 60, 55% (42–67) |
| of these, without `endfire` (split made afterwards) | 18 of 18, 100% (82–100) | 31 of 32, 97% (84–99) |
| of these, with `endfire` (split made afterwards) | 2 of 28, 7% (2–23) | 2 of 28, 7% (2–23) |
| `likely` below 0.5 | 5 of 25, 20% (9–39) | 9 of 30, 30% (17–48) |

**Corrected on 22 December, after review.** We had called all 60 rows new. The plan chose them by date, and 14 of them, 13 real, are from detections 43, 51, 292 and 293, which continue the development encounters of 16 July and 18 September. The left column is without them. The score script now stops if a row called new shares an encounter with development.

- Our bar was 80%, with a lower limit above 65%. **The likely rows pass it on the development dates with few whales. They fail it with many whales, and they fail it on new encounters.**
- **On new encounters the errors sit in one place.** Weak pulses from almost straight ahead or astern look like codas to the score, above all from October to December: none of 22 such rows was real. The flag `endfire` was set before the judging, but we saw that it separates them only afterwards. On the development dates it does not separate: 6 of 6 likely rows with it were real. The 18 rows without it come from only four new encounters.
- "Few" is mostly one day: 42 of those 45 rows are from 19 July. Many whales here means detections 53, 121, 264, 266 and 291. In minutes with 0–2, 3–5 and 6 or more directions, 12 of 13, 45 of 50 and 16 of 27 likely rows of the second sample were real (counted afterwards). In the 45 other detections only 19 of 1,617 minutes have 6 or more.
- `likely` also drops real codas: on the development dates about 22% of those that the detector lists with few whales. On new encounters 5 of 25 rows below 0.5 were real.
- The judges agreed whether it is a coda in 94%, 95% and 98% of pictures (kappa 0.87, 0.88 and 0.96). They accepted 39 of 40 codas that we had hidden, and none of 38 empty places. Those are easy cases. The hard one, a short piece of a click train, has no known answer.
- Of the 73 real likely rows in the second sample, 23 got a B from at least one judge: two or more clicks missing or added. In the first sample the judges' click count was the table's in 65% and within one of it in 91%.
- Of 87 near misses, runs that the detector did not call codas, the judges took 2 for codas.
- **Corrected since version 0.1.** The last 50 minutes of 28 October had wrong `sharp_db` and `likely`. 31 judged pictures from there showed the wrong second and are left out above. Ten likely rows from there, judged anew, were all real. Of 16 rows shown again, 7 were real.

**What is missed?** We hid loud real codas of the five development encounters, made fainter, in every second minute: 3,255 of them. The first number is the share found with every click, the second the share that left any coda row, perhaps with clicks missing.

| Loudness over the noise | 0–2 directions in the minute | 3–5 | 6 or more |
| --- | --- | --- | --- |
| 6–12 dB | 0.14, 0.41 | 0.08, 0.38 | 0.03, 0.25 |
| 12–18 dB | 0.56, 0.81 | 0.38, 0.76 | 0.21, 0.58 |
| 18–24 dB | 0.76, 0.90 | 0.64, 0.82 | 0.40, 0.78 |

- **Click counts and gaps are often incomplete.** The table is better for when and from where than for coda types. For rhythm, take loud rows in quiet minutes and expect some broken ones.
- By encounter, at 12 dB or more, found with every click: 19 July 0.68, 31 July 0.59, 18 September 0.50, 28 October 0.38, 16 July 0.36. Version 0.1 gave 0.29 for 28 October, because some of the codas hidden there were chosen by the wrong scores.
- T-1090's test, which hides one perfect click on all hydrophones, gives 0.95, 0.73 and 0.39 at 12–18 dB. It is too kind, because real clicks differ between hydrophones.
- Even the real ones are flattered. They come from codas that the detector had found.

This was not measured on the 45 other detections. In 36 windows of ten seconds without marks, both judges saw 15 codas. The table has 8 of them (53%).

**Direction.** Clicks of one coda scatter by 0.018 ms (90% of codas: up to 0.05 ms), at any loudness. The detector only joins clicks within 0.12 ms, so this is a lower limit. Against a largest delay of 18 to 28 ms that is about 0.05° to the side of the ship and 0.3° near its line. So codas can be told apart by direction finely. **The compass bearing is much worse**: it depends on the shape of the towed cable, which nobody measured. Do not use angles while the array turns.

**Echo doubles.** 13 rows are marked `double`. The ten on development dates all look like true echoes: six on 28 October, 7 to 8 ms from their twin, and four on 31 July, 0.33 to 0.38 s after it. **An echo can arrive from 0.4 to 3.4 ms away in delay, so it looks like another whale copying the coda.** Leave them out of any count of answers or shared starts. The three of 4 September were not looked at. An echo of which only three clicks were heard can escape.

## Where it is thin

- **Five days hold most of it:** of the 881 likely rows 345 are from 19 July, 130 from 18 September, 112 from 28 October, 71 from 31 July and 57 from 16 July.
- **The 45 other detections have 166 likely rows, 105 without `endfire`. New encounters have 132 and 71.** 39 of the 105 are from 4 September and 20 from 22 July. 23 of the 45 have no likely row. In a first count codas came from two directions on only 7 dates of the survey, development dates included.
- **Seven of NOAA's 63 detections are left out:** 45, 48, 49 and 50 (15 and 16 July, front array failing, too few loud clicks), 236 (1 September, only three channels), 105 (5 September) and 269 (29 October), where the order of the hydrophones could not be found.
- Rows are not whales. Nobody knows who called, how far away, or whether another whale heard it.
- Times are exact to a fraction of a millisecond within a recording, and to about 1 s in absolute terms, because NOAA's file names give the start.
- The judges are agents of one model and may share an error. No biologist has checked them.

## Source and terms

Recordings: **NOAA Pacific Islands Fisheries Science Center. 2022. Hawaiian Islands Cetacean and Ecosystem Assessment Survey (HICEAS) towed array data. Edited and annotated for the 9th International Workshop on Detection, Classification, Localization, and Density Estimation of Marine Mammals Using Passive Acoustics (DCLDE 2022). NOAA National Centers for Environmental Information. [doi:10.25921/e12p-gj65](https://doi.org/10.25921/e12p-gj65)** ([S08](../SOURCES.md#s08-hawaiian-array)). The archive's page names no licence. It asks for this citation and gives no warranty. The table holds our measurements and no audio. Ship's track: [S1090S](../SOURCES.md#s1090s-samos-ship-track). Detector and first table: [@lemonleks, #1090](https://github.com/DenisSergeevitch/whales2human/pull/1090) and [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171).

We found no other published table of codas from this survey (searched 22 December 2026). NOAA's workbook lists detections. [Barkley et al. 2024](https://doi.org/10.1121/10.0025540) use sperm whale clicks from the towed arrays of the same NOAA center.

## Rebuild

With `D` a folder outside the repository, Python 3.11 or newer, numpy 2.3.5, scipy 1.16.3 and the `flac` command. The download passes about 550 GB through and keeps about 50 GB. Try `--only 2017-07-22-77` first: two minutes.

```sh
python3 -I experiments/hawaii_codas.py "$D" --fetch --procs 6
python3 -I experiments/hawaii_codas.py "$D" --procs 6 --out "$D"
cmp "$D/hawaii-codas.csv" experiments/hawaii-codas.csv
python3 -I experiments/hawaii_codas_score.py            # error rates and row counts above, from the committed tables, no audio
python3 -I experiments/hawaii_codas_quality.py "$D" plant --procs 6 --out "$D"   # hidden codas
```

`draw-third` makes the third set of pictures again and needs matplotlib 3.11.2. `draw` and `draw-second` now show the right second on 28 October, so those pictures differ from the ones judged. `draw-second` also picks other rows, because the corrected table has other likely rows on that day. The rows that were judged are in the committed [keys](hawaii-codas-key-second.csv).

The hidden codas are kept as [counts](hawaii-codas-planted.csv) and not one by one: they serve only the table of what is missed.
