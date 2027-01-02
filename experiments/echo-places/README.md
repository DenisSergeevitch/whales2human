# Echoes help three microphones place a sperm whale; two are not enough

Owner: @crimeacs, with Claude Code. Sound: [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Rychen et al., ETH Zurich, CC BY 4.0. A tool study: it says nothing about calls or listeners.

Microphones that hear the same click at different times know roughly where it came from. We asked whether the echoes from the surface and the seabed, over a known seabed map, bring the place closer.

**Before us, and what is new here.** The idea is about 20 years old. We read Tiemann 2008 in full, of the 2006 paper only the abstract, and of the 2022 paper parts, so we claim no "first".

| Who | What they showed |
| --- | --- |
| Watkins and Schevill 1972 | Arrival times at several microphones place a sperm whale |
| [Tiemann, Thode, Straley, O'Connell and Folkert 2006](https://doi.org/10.1121/1.2335577) and [Tiemann 2008](https://jcaa.caa-aca.ca/index.php/jcaa/article/view/1993) | One microphone and a seabed map: the echo pattern is predicted for every candidate place and the best match wins. The nearest work to ours |
| [Nosal and Frazer 2006](https://doi.org/10.1016/j.apacoust.2006.05.005) | A track from the delay of the surface echo at bottom microphones |
| [Skarsoulis and others 2022](https://doi.org/10.3389/fmars.2022.873888) | Three microphones and surface echoes, live, with uncertainty |

Ours: three microphones joined with the raw echo energy at the delays predicted for surface and seabed, with no echo picked out first; and a test with against without echoes on real whales, with a control and rules fixed beforehand.

## Three microphones: passed a fixed test on two dates

The same rule, programs and echo weight on both. Neither stretch was opened before its rule was written.

| Tracks counted equally | 11 January 2024 | 29 December 2023 |
| --- | ---: | ---: |
| Places, tracks | 49, 12 | 47, 9 |
| **Within 200 m of the four-buoy place:** three alone | .65 | .79 |
| the same with sound before each click (control) | .74 | .76 |
| the same **with echoes** | **.97** | **.98** |
| Gain over three alone (95% over tracks) | .32 (.13 to .53) | .19 (.02 to .41) |
| Gain over the control | .23 (.10 to .39) | .22 (.05 to .45) |
| Lowest gain without one track, over alone and control | .25, .16 | .09, .12 |
| Typical miss: alone, control, echoes | 128, 106, 58 m | 213, 168, 77 m |
| 90% area holds the place, neighbouring squares allowed | 1.00 | 1.00 |
| **90% area holds the exact 25 m square** | **.99** | **.83** |

- **Rule, fixed before the sound was opened:** .10 or more above both; both stay above 0 without any one track; the area holds the place in .80 or more; no verdict under 6 tracks or if three alone reach .90. `check3.py` and `rule3.py` apply all of it.
- **Correction, after review by @DenisSergeevitch:** our program counted the area as right when it held the square of the four-buoy place *or one of its eight neighbours*, a tolerance of 25 to 35 m that we had not stated. Counted for the exact square, both dates pass (.80 asked): .99 and .83. We had deleted the sound of 11 January and fetched the needed seconds again. The old score came out the same.
- **The area is not where the echoes help.** The exact square is also held by three alone (.88, .81) and by the control (.88, .80). Three microphones leave a long thin strip. The echoes choose the point on it and hardly shorten it.
- **29 December leans on one track.** Track 11 has two places and goes from 0 to 1. Without it the gain over three alone is .09. On 5 of the 9 tracks three microphones were already right each time.
- 11 January: seconds 9000 to 10500, chosen by the clock. 29 December: seconds 300 to 1800, chosen from the archive's overview text (four buoys about 600 m apart, deep water, many sperm whales, before orca calls begin). Another place in the same fjord system, about 2 km east of Haukøya.
- **The three microphones sort the clicks by themselves** (`whale3.py`): the likeliest pair of arrival differences on a 50 m grid, then 12 or more clicks heard at all three within 2 ms. For each pick we took the share of its clicks that the four buoys also gave to that whale. The median over picks is .83 on 11 January and .85 on 29 December. The fourth buoy serves only to check: both differences within 3 ms and 8 clicks the same.
- Echo weight .3, chosen on seconds 3600 to 5100 of 11 January. There: .74 alone, .72 control, .97 with echoes (88 places). The rule was shaped on it, so it is no evidence.
- **Before the real echoes were opened,** on each date: made-up untidy echoes passed 10 of 10, echoes of another whale 0 of 10, the control did not pass.

### Does our coarse grid flatter the echoes?

Looked at afterwards, on the same sound (`fine3.py`). Arrival times are sharp to about 3 m, and the test used squares of 25 m and depths 10 to 40 m apart. That could handicap "three alone". So we worked out the arrival times on a 5 m grid with 5 m steps of depth, with the same echoes. If the gain had fallen under .10 on 11 January, we would have withdrawn that pass; this was written down before the count.

| 5 m grid, within 200 m | 11 January | 29 December |
| --- | ---: | ---: |
| Three alone, control, **with echoes** | .65, .72, **.97** | .81, .75, **.98** |
| Gain over three alone (95% over tracks) | .32 (.13 to .52) | .18 (.00 to .41) |
| Gain over the control | .25 (.12 to .42) | .23 (.06 to .47) |
| Lowest gain without one track, over alone and control | .25, .19 | .07, .14 |
| Within 50 m: three alone, control, with echoes | .21, .24, .58 | .52, .43, .54 |
| Exact square: three alone, control, with echoes | 1.00, 1.00, 1.00 | 1.00, 1.00, .92 |

Both gains stay. On 29 December the range over tracks now touches zero, and within 50 m the echoes bring nothing there.

**What it cannot show.** Two dates, one fjord system, the same four buoys. 11 January is the day and place on which the rule was shaped, perhaps with some of the same whales. 113 of 162 picks and 66 of 113 had no four-buoy place and could not be checked. Five of the 12 tracks and two of the 9 have one or two places. The four-buoy place uses the arrival times of the three microphones too, but no echoes, so it flatters "three alone" and not the echoes. The rules were written on our computer, not in public.

### Check it

| What | How |
| --- | --- |
| Count again | `python3 -I experiments/echo-places/check3.py`, standard library, from [three_cases.csv](three_cases.csv) |
| **Both dates from the sound, without the files of 28 and 70 GB** | `python3 recheck3.py dec29` and `python3 recheck3.py jan11` in this folder, numpy, scipy and h5py, about a minute each. They compute every place and area again from [excerpt_dec29.hdf5](excerpt_dec29.hdf5) and [excerpt_jan11.hdf5](excerpt_jan11.hdf5) (4 MB each: averaged sound after and before the clicks, buoy tracks, seabed map patch) and the click times. Expect .79, .76, .98, exact .83 and .65, .74, .97, exact .99 |
| The 5 m grid | `python3 fine3.py excerpt_jan11.hdf5 new 9750` and `python3 fine3.py excerpt_dec29.hdf5 29dec 1050` |
| Each pick: file, seconds, microphones, track, four-buoy place | [picks.csv](picks.csv), both dates |
| Click times of each pick, by three and by four buoys | [pick_clicks.csv](pick_clicks.csv), both dates, in seconds of the file |
| The original sound of 29 December | [sound_dec29.csv](sound_dec29.csv): byte range and SHA-256 for each buoy, channel and 100 s. The sum is over the compressed pieces in order of time (`pin.py`) |
| The original sound of 11 January | [sound_jan11.csv](sound_jan11.csv): first byte, size and SHA-256 of each 1 s piece that the 49 checked places need, 3,304 pieces, 873 MB (`whale5_fetch.py`, `pin1.py`) |

Both excerpts are adapted from WhaleSonic, Rychen et al., CC BY 4.0. SHA-256: 29 December `923b5763565265ad948a712bff57dee78e79063df27feab8210206be0c3fb2f5`, 11 January `d3527411c36f04e7ca929faf8e3527ff29dffd69d030d53343c61e123ca9b82a`. The averaging itself (`stack` in `whale_echo.py`) can be checked only with the original sound.

## Two microphones: passed one evening, not the next

**Do not place whales with two microphones this way.** It passed on 1 January 2024 and did not pass on 11 January.

| Tracks counted equally | 1 January | 11 January |
| --- | ---: | ---: |
| 90% area with echoes, against without | .28 | **.52** (.50 or less needed) |
| 90% area holds the four-buoy place or a neighbouring square | .99 | .89 |
| Change of the log probability of that place | +1.89 | +0.72 |
| Typical miss, two microphones alone | 940 m | 1,478 m |
| Typical miss, with echoes | 109 m | 465 m |
| **Control: typical miss with the sound just before each click** | 713 m | **521 m** |
| Tracks, cases | 7, 198 | 13, 108 |
| Fixed test | passed | **not passed** |

**Summaries of a table, not checked from the sound.** We no longer have the sound of these two evenings, and the exact square was never counted. So "passed" on 1 January holds only with neighbouring squares allowed. [pair_sources.csv](pair_sources.csv) gives file, seconds, buoys and four-buoy place of each case, [pair_clicks.csv](pair_clicks.csv) its click times. From these times and the buoy tracks we computed the place without echoes again: all 306 cases gave the numbers in `cases.csv`.

**The control matters most.** Sound before a click cannot hold that click's echoes. On 1 January it did not help much. On 11 January it brought the place almost as close as the real echoes. So the better place is not shown there. The smaller area is (.52 against .81 for the control).

## Method for two microphones

1. Four drifting buoys about 500 to 700 m apart, places and clocks from the archive. All four give the place we check against, from arrival times (`whale_place.py`): 8 clicks or more, spread under 100 m.
2. For each pair of buoys and each 30 s: probability on a 25 m grid and 15 depths = arrival difference (2 ms, heavy tails) times echo terms (weight 6 for four seabed bounces, 1 for the surface echo) over the seabed map (`post.py`). Weights were set on seconds 0 to 600 of 1 January and never changed.
3. 1 January: seconds 600 to 1539, clicks sorted into whales with all four buoys. 11 January: seconds 3600 to 5100, chosen by the clock, and **clicks sorted by the two microphones alone**: peaks of the arrival difference, 15 or more click pairs within 2 ms (`whale2.py`).
4. A whale found by two microphones is checked if a four-buoy place has the same arrival difference within 3 ms and 8 clicks the same.
5. **Pass,** tracks equal and also without any one track: area half or less, holds the place in .80 or more, log probability rises.

The rules were written on our computer before each score. They were not public, so take our word for the order or treat both evenings as exploratory.

## What changed before the second score

Made-up, untidy echoes should usually pass. With the first count only 5 of 20 made-up studies did, because one whale at several depths was counted as up to four tracks. We joined tracks within 60 s and 200 m of each other: 16 of 20 passed, and sound before the clicks still did not. The joining was written down before any control was run. That it decides was chosen after the made-up studies and before the real echoes were opened. With the first count the result is the same: .51, not passed.

## Limits

- **1 January was not fresh.** We had already used it to ask one buoy for a distance, which failed (48 of 95 right, .44 with tracks equal, .60 needed).
- The repeat is weak. About one real effect in five would also fail it.
- Two microphones picked out a whale 378 times, 108 could be checked.
- A track is not a whale. Two evenings, one region.
- The four-buoy place shares the arrival times with the pair. It does not share the echoes.

## Looked at afterwards, on the same sound: the likely reason

These are ideas for a new test, no confirmation.

**The mirror.** Two microphones cannot tell the two sides of their line apart, unless the seabed slopes. Within 1.5 km the seabed (5 to 95%) ran from 81 to 399 m on 1 January and from 237 to 343 m on 11 January, nearly flat under the buoys. Where the mirror place was over 400 m away, the right side was chosen in 30 of 63 cases.

| 11 January, place within 200 m, tracks equal | Echoes | Sound before the clicks |
| --- | ---: | ---: |
| Of the whale | .37 | .24 |
| Of the whale or its mirror place | .67 | .39 |
| The same, only clicks that four buoys confirm | .81 | .31 |
| Three microphones, clicks sorted by four | .94 | .72 |

- Whale or mirror, echoes minus control: +.28 (95% over tracks .05 to .52), and +.50 (.24 to .74) with confirmed clicks.
- Three microphones without echoes: .80, typical miss 109 m, against 73 m with echoes (59 places, 17 tracks). The four-buoy place shares arrival times with them. Their 90% area held it only 75% of the time, so the echo weight is too high there.
- Two microphones picked 45% surely right clicks. A straight line in time and loudness raised that to 57% at most.

Programs: `ladder.py`, then `mirror.py two|confirmed|four`, `mirror_sum.py`, `three.py`, `sorter.py`.

## Count two microphones again

```sh
python3 -I experiments/echo-places/check.py
```

Standard library, no download. It uses its own code on [cases.csv](cases.csv), one row per whale, pair and half minute. `area` in km², `off` in metres, `logp` the log probability of the four-buoy place.

From the sound, with numpy, scipy and h5py, in `experiments/echo-places` and with the files in `$ECHO_DATA`:

```sh
python3 whale2_fetch.py 70239762752   # 3.2 GB of the 70 GB recording of 11 January, plus situation.hdf5 by hand
export NORWAY_FILE=$ECHO_DATA/part.hdf5 NORWAY_MID=4350
python3 whale2.py truth 3600 5100 jan11
python3 whale2.py score jan11 plant back   # made-up echoes, sound before the clicks
python3 whale2.py score jan11 fwd
python3 whale2_merge.py jan11 fwd fwd
```

From the sound, three microphones: `whale3_fetch.py 70239762752`, then with `NORWAY_FILE=$ECHO_DATA/part3.hdf5 NORWAY_MID=9750`:

```sh
python3 whale2.py truth 9000 10500 jan11b
python3 whale3.py sort jan11b
python3 whale3.py score jan11b .3 back
SEED=1 python3 whale3.py score jan11b .3 plant   # seeds 1 to 10
python3 rule3.py jan11b five
python3 whale3.py score jan11b .3 fwd
python3 rule3.py jan11b score
```

From the sound, 29 December: `whale4_fetch.py 28211313439`, then the same steps with `NORWAY_FILE=$ECHO_DATA/dec29.hdf5 NORWAY_MID=1050`, `truth 300 1800 dec29` and the name `dec29`. `strict3.py dec29` counts the exact square.

## Next

Three microphones in another region. Anyone may take it.
