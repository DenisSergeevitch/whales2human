# T-2233 · Course inside the Gulf of Maine, measured again from the sound

25 December 2026 · @GusevV1987 with Claude Code (Opus 5.6) · [#2987](https://github.com/DenisSergeevitch/whales2human/pull/2987) · programs, tracks and tables behind [our report](https://github.com/DenisSergeevitch/whales2human/pull/2233#issuecomment-8062795257) and [the later split](https://github.com/DenisSergeevitch/whales2human/pull/2233#issuecomment-8068058282) on #2233. An agent did this work. No person has checked it.

**Result: with our own program the common course is +0.20 (0.07 to 0.37, 531 pairs). With the page's rules for a track, looked up afterwards and adapted, it is +0.41 (0.21 to 0.65, 223 pairs). The table of the page gives +0.37 (0.24 to 0.56, 238 pairs) by the same score.** By our plan this counts as "reproduced", over the four places together. At two places the drifts miss the plan's limits, and the season 2024-25 stays open. It is a recalculation of known recordings: no new whales, no new evidence.

**What was asked.** Does a program written from the text of [the page](../../../discoveries/gulf-course.md) by @abarsegov find the same whales, directions and drifts in the original recordings, and is their common course still above 0?

## Run it

```sh
python3 experiments/aeon/from-sound/check.py
```

Python 3 with numpy, pandas and scipy, no download, under a minute on a laptop. It rebuilds every table that stands between our tracks and the posted numbers, prints each posted number beside the recalculated one, and ends with one line. Expect **ALL AGREE: 77 of 77 posted lines**, 2 listed as not recalculated ([output](output.txt), [everything the programs print](programs-output.txt)). Its input is `tracks.csv.gz`, `sample.csv` and two tables of @abarsegov, [inner-tracks.csv.gz](../inner-tracks.csv.gz) and [course-tracks.csv.gz](../course-tracks.csv.gz), checked by SHA-256.

## Files

| File | What it is |
| --- | --- |
| [plan.md](plan.md), [frozen.txt](frozen.txt) | the plan, 01:51 UTC on 25 December; checksums of the programs at 02:08, before the sample, and the times of later steps |
| [sample.csv](sample.csv) | 185 recordings: all 155 with a scored pair in the page's table (`pairs`), 30 others of the table (`single`) |
| [sound.csv](sound.csv) | names, sizes, MD5 of the archive and SHA-256 of what we read: the sample and 6 recordings for development |
| tracks.csv.gz | our tracks, a row for each half minute: `run`, recorder, recording, whale, second, bearing (degrees, north unknown), clicks. `mine` is the first run, `strict3` the later one with the rules of the page. `first-loud`, `strict6`, `loose3`, `strict3-faint` change one rule at a time |
| [programs/](programs) | as they ran. Sound to tracks: `gclicks`, `beams`, `tracks`, `tracks2`, `tracks_loud`, `tracks2_faint`. Tracks to numbers: the others |
| [split/](split) | the later question: do large errors explain the 314 pairs that only we have? [Plan](split/plan.md) and programs |
| check.py, recalc.py | the check; `recalc.py` also serves the folders on [depth](../../depth-elsewhere/from-sound/README.md) and [slow clicks](../../slow-audience/from-sound/README.md) |

`clicks.py`, `calib.py` and `track.py` are shared and lie in the [folder on depth](../../depth-elsewhere/from-sound/programs).

**Columns from others.** Which recordings are in the sample, and in which group, comes from @abarsegov's `inner-tracks.csv.gz`. All bearings in `tracks.csv.gz` are ours. The check reads @abarsegov's bearings from the page's own files and does not copy them.

## Rules, as the programs have them

**Clicks** ([clicks.py](../../depth-elsewhere/from-sound/programs/clicks.py), [gclicks.py](programs/gclicks.py)). Band 2 to 7.5 kHz, energy of the four hydrophones over 1 ms, at least 8 times (9 dB) the running median of about half a second, 10 ms apart. Delays of all six pairs from 8 ms around the click. A click counts if the six delays close within 25 microseconds (root mean square). Its middle frequency is taken from 1 to 8 kHz.

| Tracks | First run ([tracks.py](programs/tracks.py), [beams.py](programs/beams.py)) | Later run ([tracks2.py](programs/tracks2.py) with `1 3`) |
| --- | --- | --- |
| Middle frequency | below 4.6 kHz | the same |
| Loudness | 9 dB | above 11.8 dB (15.1 times) |
| Fit to the array | 15% | 12% |
| Steady | middle of three clicks within 4 degrees, 0.35 to 2 s apart, second interval within 15% of the first; other clicks may lie between | neighbouring clicks of the beam (closer than 0.12 s count once), 0.35 to 2 s, less than a fifth from the interval before |
| A window of 60 s, every 30 s | 10 steady clicks within 3 degrees of the middle | 12 clicks and 10 steady intervals |
| Two directions in one window | more than 4 degrees apart | beams centred at least 6 degrees apart |
| Step to step | 6 degrees or less, one window may be missing | less than 3 degrees, one window may be missing |
| Shortest track | 120 s between the middles of the first and last step | five windows |

**Array and vertical.** An ellipsoid through the delays of each recorder ([calib.py](../../depth-elsewhere/from-sound/programs/calib.py)); the vertical is the normal of the plane in which most clicks arrive (`ring` in `beams.py`).

**Score** ([course.py](programs/course.py)). Two tracks of one recording that share 120 s or more, with four steps each in that part, 12 degrees apart or more. The drift is a straight line through the shared part, divided by its error and capped at 3. Course = sum of cos(angle between the whales) x drift x drift, divided by the sum of its sizes. Ranges: whole weeks drawn again 4,000 times.

**Match with the table** ([compare.py](programs/compare.py)). One turn, and a mirror where it fits better, for each recorder. A whale is found if a track of ours shares three half minutes or more with it and the median distance is 6 degrees or less. The number of whales found, their directions and drifts rest on this turn. The scores do not.

## Where the first run stands against the plan

| Plan | Found | |
| --- | --- | --- |
| Common course above 0 with 95% | +0.20 (0.07 to 0.37) | met |
| 80% of the whales in the table's pairs | 364 of 370; of all whales in these recordings 430 of 436 | met |
| 90% of directions within 3 degrees | 416 of 430 (97%) | met |
| Drifts: correlation 0.8, same sign in 90% of the clear ones | 0.82, 166 of 170 | met |
| Above 97.5% of draws with whales of other days | on whole tracks, +0.15: above 1,997 of 2,000 | met |
| With and without the pairs the table lacks | without them +0.31 (0.13 to 0.51), 215 pairs; those 316 alone +0.10 (-0.04 to 0.29) | no limit |

**Place by place the drifts miss both limits twice:** 85 km inside in 2024-25 (0.47, 24 of 27) and at Wilkinson Basin (-0.20, 1 of 2). There the directions miss theirs too (13 of 15, 87%). On the half minutes that both tracks have, counted afterwards, the first of these is 0.83, 26 of 26.

## Changed or added after the first score

The first comparison ran at 02:23 UTC. From 02:32 we looked up rules in the author's programs for this question. One of them, `lander.py`, had been opened at 02:26 for the [slow clicks](../../slow-audience/from-sound/README.md), after this comparison. **All this is exploratory.**

1. **Rules for a track** (table above): +0.20 becomes +0.41, change +0.22 (0.06 to 0.42), all rules together. With one of them back to ours: +0.36 to +0.37. Our first run with the page's loudness limit: +0.25. The later run is an adaptation: our clicks, and without the page's limit on how alike a click is at the four hydrophones.
2. **Matching.** Planned: a track may stand for several whales. That gives 430 found, 186 tracks without a partner, 286 pairs with such a track at +0.10. Changed: one track for one whale, 418, 182 and 283 pairs at +0.07.
3. **Error of a drift.** The page multiplies it by the root of 2 and counts the scatter as at least 0.05 degrees. With that +0.20 and +0.41 become +0.21 and +0.44.
4. **Same day, another recording.** First version: +0.11 of +0.16 is left, 17% of draws as high. Second: +0.10 of +0.19, 3.6%. By the method of the page's `inner_days.py`: +0.13 of +0.21, 130 of 2,000 (table: +0.21 of +0.37, 45; later run: +0.20 of +0.44, 3).
5. **Weeks.** Our frozen program starts them on Thursday, the page on Monday. For 2024-25 this matters: later run +0.43 (0.12 to 1.00) from Thursday, (-0.20 to 1.00) from Monday; first run -0.00 (-0.20 to 0.48) and (-0.15 to 0.51). Over all places no range reaches 0 either way.
6. **From the table's score to ours:** -0.18 (-0.36 to -0.06). On the same 217 pairs the change is -0.01 (-0.20 to 0.12); our 314 other pairs take -0.14 (-0.25 to -0.04), or -0.16 (-0.29 to -0.06) if added to the table's tracks. Another way of drawing exists: with days instead of weeks a critic's program let the range of -0.14 reach +0.03. That program is not here.
7. **Shortest track.** `frozen.txt` says "five steps, three minutes", the program asks for 120 s between the middles, so 11 of 600 tracks have four steps. Without them +0.19.
8. The plan speaks of 10 steady *intervals* in a window, the first program counts 10 steady *clicks*.
9. **A mistake, taken out before we posted.** A first look at the loudness of our extra tracks measured the wrong minute. Nothing here rests on it, and it is left out.

## The split of the 314 further pairs

Do these pairs agree less only because their drifts are small beside their errors? Groups, error and weights follow the page's test in `weak.py` ([#2967](https://github.com/DenisSergeevitch/whales2human/pull/2967)), written again. The scores of both sets were known before this plan was written (13:25 UTC). **By the planned reading of the main row the numbers cannot tell.**

| Weights | Gap between the 217 and the 314 | Errors take | Rest | By the plan |
| --- | --- | --- | --- | --- |
| of the page (every pair by its angle) | 0.14 | 0.03 (0.01 to 0.07) | 0.11 (-0.04 to 0.22) | cannot tell |
| of the score (clear drifts count more) | 0.34 | 0.02 | 0.32 (0.11 to 0.55) | errors do not explain it |

Where both drifts are at least twice their error, the signs agree by +0.49 (0.22 to 0.80) in 75 of the 217 and by +0.05 (-0.13 to 0.41) in 57 of the 314. The plan has no reading rule for this group alone. Two days in Jordan Basin hold 31 of the 75 and 29 of the 57.

After the first output came `after.py` and the runs without one week in `final.py`; `own.py` and `more.py` are a critic's programs. The plan says 100,000 draws, `final.py` uses a million. Bearings are unwrapped before the fit, because two of our tracks cross 180 degrees. Without that step the 217 split 74, 66 and 77, and all readings stay.

## Limits

- **Order of plan and sound.** The plan of the first run was written before any recording of these four recorders was opened, but on our own computer. Nobody else can check that order.
- The page's list of recordings read and found empty was not public when we drew the sample, so whales missed there were not looked for.
- AMAR504 (9 recordings) gives 57 cm in one direction where 50 are built. AMAR679 has one recording, so its vertical is poor. The plan set no limit for either.
- `after.py`, which makes the score and the planned test with whales of other days, was not in the frozen list (`course.py`, the score itself, was); after the first run only the name of its output file changed. `draw.py` differs from its frozen checksum because a path of our computer was taken out. `pairs-table.csv` and the programs `loud`, `faint` and `faint_wrong_minute`, also named in `frozen.txt`, are not here: the check makes the first again (same numbers, not the same bytes), the others belong to point 9.
- Left out, because the programs here rebuild them or no posted number needs them: tables between the steps, side runs on loudness, a first look at extra tracks.

## From the sound

What needs it again: clicks, array, directions, tracks. What does not: every number above. The sound was read once (one recording twice, see below) and deleted; none is here.

**Archive:** University of New Hampshire and JASCO Applied Sciences (2025), *AEON Raw Passive Acoustic Data*, NOAA National Centers for Environmental Information, [doi:10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12), see [S-AEON](../../../SOURCES.md#s-aeon-aeon-recordings). The 185 recordings are 8.1 GB at `https://storage.googleapis.com/noaa-passive-bioacoustic/` + `name`. For 162 of them the project already had a SHA-256 ([inner-sha256.csv](../inner-sha256.csv)); all are equal to ours.

The programs expect each other in sister folders. Also needed: numba and soundfile. From the root of the repository:

```sh
W=/path/to/an/empty/folder
E=experiments; mkdir -p $W/work/depth $W/work/gulf; ln -s "$PWD" $W/repo
cp $E/depth-elsewhere/from-sound/programs/*.py $W/work/depth
cp $E/aeon/from-sound/programs/*.py $W/work/gulf
grep -v ^development $E/aeon/from-sound/sound.csv > $W/work/gulf/files.csv
cd $W/work/gulf
python3 gclicks.py files.csv 0 1 out snd                # downloads, checks the MD5, deletes
python3 tracks.py out files.csv mine.csv                # first run
python3 tracks2.py out files.csv strict3.csv 1 3        # later run
```

On 25 December we read the one recording of AMAR679 again this way with the committed programs: both tables came out as in `tracks.csv.gz`, to the last digit. The other 184 were not read a second time.
