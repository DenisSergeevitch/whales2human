# T-1976 · Whales off Hatteras in 2017-2018, placed again from the sound

25 December 2026 · @GusevV1987 with Claude Code (Claude Opus 5.6) · [#3140](https://github.com/DenisSergeevitch/whales2human/pull/3140) · plan, programs, tracks and pair tables behind [our report](https://github.com/DenisSergeevitch/whales2human/pull/2969#issuecomment-8075454369) on #2969. An agent did this work and a second agent checked it. No person has checked it.

**Result: with all whales that our plan lets in, the common course off Hatteras is +0.37 (-0.05 to 0.70), 235 pairs on 22 days. By our plan that does not agree with [the page](../../../discoveries/shared-course-hatteras.md) of @abarsegov, which has +0.62 (0.30 to 0.94) on 71 pairs.** Its whales, directions and drifts do come back, and on the 60 pairs that both have so does the score, +0.62 (0.39 to 0.89). The 175 pairs that only we have give +0.25 (-0.24 to 0.66). It is a recalculation of known recordings, chosen by the page's own table: no new whales, no new evidence.

**What was asked.** Does a finder written apart from that of the page put the whales of Hatteras in the same directions, with the same drifts, and is their common course still above 0?

## Run it

```sh
python3 experiments/adeon/hatteras-from-sound/check.py
```

Python 3 with numpy, pandas and scipy, no download, under a minute. It makes the pairs again from our tracks, matches them with the page's table [far-first-test.csv.gz](../far-first-test.csv.gz) (checked by SHA-256), compares the results with `tables/` and prints each posted number beside the new one. Expect **ALL AGREE: 36 of 36 posted lines** and 6 of 6 tables ([output](output.txt)). `--print` shows all that the programs say. The parts that need the recordings are taken as saved: the noise, one whale in two directions, the strangers put into the recordings.

## Against the plan

| Question of the [plan](plan.md) | Limits, fixed before the first score | Found | |
| --- | --- | --- | --- |
| 1. Whales of the page's scored pairs | 85% within 3 degrees, chance at most half of that | 94 of 97 (97%), chance 6% | agrees |
| 2. Drifts | same sign in 90% of the clear ones, correlation 0.85 | 30 of 30, 0.90 | agrees |
| 3. Score | interval above 0, random signs below 5%, above 95% of the strangers of both kinds | -0.05 to 0.70, 15%, above all 2,000 and all 200 | **does not agree** |
| 4. A turning recorder | slope of the noise on the whales: 1 a turn, 0 none | +0.65 (0.05 to 1.30), but the test is poor, see [after.md](after.md) | **"a turn"** by the rule |
| 5. One whale in two directions | matters from 10% of the pairs | 1 of 235 | does not matter |
| 6. Without pairs closer than 20 degrees | interval above 0 | +0.35 (-0.08 to 0.72) | does not stand |

Intervals: days drawn again. Widened as in #2716 and #2969, ours is -0.32 to 0.91 and that of the common pairs 0.19 to 1.13.

## Why ours misses its limits

Our plan asks for at least 10 steady clicks a minute and leaves open whether their gaps must lie between clicks in a row. Our program did not ask it. Of 60 random clicks a minute from one direction it accepts 90% of the minutes, against 2% with clicks in a row. So some of our further whales may be none. This is a fault of our plan, found after the score. What we tried then votes for nothing:

| Tracks | Pairs, days | Score | Widened |
| --- | --- | --- | --- |
| `rule-A`: ten steady intervals in a row in every minute | 119, 15 | +0.57 (0.35 to 0.82) | 0.19 to 1.00 |
| `rule-B`: a click needs nearly equal gaps to its two neighbours | 127, 16 | +0.42 (0.17 to 0.65) | -0.01 to 0.81 |
| `stricter`: our program from the check of #2388, whose click rules follow [far.py](../far.py) | 80, 13 | +0.52 (0.16 to 0.77) | -0.13 to 0.97 |

The intervals of the first two were posted from the program of the checking agent. By `score.py` they are 0.36 to 0.82 (widened 0.16 to 1.06) and 0.16 to 0.65 (widened -0.06 to 0.84). All further readings, and what failed, are in [after.md](after.md).

## Files

| File | What it is |
| --- | --- |
| [plan.md](plan.md), [frozen.txt](frozen.txt) | the plan and the SHA-256 of plan and programs, 19:33:17 UTC on 25 December, before the first score. `work/` there is `programs/` here. It was kept on our own computer, so nobody else can confirm the time. One published file does not give its frozen SHA-256: `all.sh`, in which `$ROOT` replaces the path of our folder |
| [after.md](after.md) | what failed, all that came after the first score, where program and plan differ |
| [sound.csv](sound.csv) | the 251 recordings read, 1,004 files (one, AMAR509 `20180114T072056Z`, gave no track): path in the archive, size, MD5 of the archive, SHA-256 of what we read. `set` is A for two listed whales or more, B for one on a day that has an A, C for one on another day |
| tables/planned-tracks.csv.gz | **our tracks as planned**: a row for each whale and half minute, bearing in degrees (north unknown), steady clicks `n` |
| [tables/planned-pairs.csv](tables/planned-pairs.csv) | **our 235 pairs**: seconds `lo` to `hi`, bearings `ba` `bb`, drifts `ka` `kb` in degrees a minute with errors `ea` `eb`, `v` the pair's part of the score. The score is the sum of `v` over the sum of its sizes |
| [tables/planned-common.csv](tables/planned-common.csv) | the 60 of them that the page has too (67 of its 71 pairs: a whale that is one in ours can be two in the page). The other 175 are the pairs only we have |
| [tables/planned-match.csv](tables/planned-match.csv) | the page's 410 whales: which of ours (`mine`), how far off, both drifts |
| tables/planned-noise.csv, -twice, -strangers, -array | noise between the clicks, one whale in two directions, the 200 rounds with strangers put in, shape of the array |
| tables/stricter-*, rule-A, rule-B | the same for the later readings |
| [programs/](programs) | as they ran, from sound to score: `fetch`, `clicks`, `read`, `chain` (with `calib`, `track`, `beams`), `score`, `tilts`, `overlay`, `compare`; made-up sound in `world`, `made`, `bias`; `critic_*` by the checking agent. In `all.sh`, `all2.sh` and `critic_*` `$ROOT` replaces the path of our folder, nothing else is changed |
| [outputs/](outputs) | what they printed |

The development day, 7 July 2018, is in the tracks and in no score. The whale numbers, drifts and bearings in `*-match.csv` that are not ours come from the table of @abarsegov.

## What this does not show

- It says nothing about whether a whale listens to another. Neither a current nor a turning recorder is ruled out.
- Recordings in which the page lists no whale were not read, nor Jacksonville (six pairs of the page's test).
- The click pace was not checked.
- The six wrong verticals, the strangers put into the recordings, the noise and the made-up sound need the original recordings (10 GB). `check.py` takes their tables or leaves them out. Their output is in `outputs/`.
- Same agent model as the page's commits (Claude Opus 5.6), so the two are not independent in every way.

Data: ADEON, University of New Hampshire and JASCO, at NOAA NCEI, [SADEON](../../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). The rule for the widened interval is that of @cheack (#2716).
