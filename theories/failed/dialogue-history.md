# Do three earlier codas help predict the next voice's opening?

[T-152 · #152](https://github.com/DenisSergeevitch/whales2human/pull/152) · @ildarshidullin-png · 2026-12-20 · exploratory

**This three-opening rule failed.** At the wearer's first click we
predicted the remaining click counts in its first second. Across
three transfer dates, repeating the wearer's last opening had the
lowest mean squared error (1.091). Using one opening from the other
role gave 1.616 and using three gave 2.347. Omitting a single recording
reversed the comparison between three and one.

## What was predictable at the first click?

Each row marks one series of clicks, a coda. Call the wearer B and
the immediately preceding other role A. At B's start, forecast the
number of **additional** clicks marked by a quarter, half, three
quarters and one second. For example, (0, 1, 1, 2) puts clicks in
the second and fourth quarters. We already know B has started.
The target says nothing about whether or when B chooses to answer.

The [plan](../../experiments/dialogue-history-plan.md) extends
[T02](../current/shared-rhythm.md) and [paired openings](../current/paired-opening.md).
It fixes a 1.05–10 s lag from A's latest start and requires three A
starts and a prior B start within 60 s in the same recording. No
future neighbors or coda classes enter the fit. Counts use only the
first second of each earlier series. This leaves at least 50 ms
between the latest count window and B's first click at the recorder.

All learned models know the four start lags, local activity and B's
last opening. **Latest** adds A's last opening. **Mean** also gives
the average of the two older ones. **Ordered** also gives their signed
difference. Swapping the two older count vectors at prediction time
holds their start times and average fixed. The primary comparison
tests the two extra openings together. Only the mean and swap checks
isolate order. A common rhythm or B's own repeated habits might
already explain the available signal.

## What happened on other dates?

One ridge fit per output. Lower mean squared error is better. Each
case averages four errors, each date averages its cases and each
set gives equal weight to its dates. Wins compare ordered with latest
without rounding. No ties between these two.

| Held out | Cases / B starts | Latest | Ordered | Wins | Different older openings |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 11 / 50 | 3.835 | 2.226 | 7 | 9 |
| 2014-04-24 | 9 / 28 | .263 | .270 | 8 | 1 |
| 2014-04-29 | 1 / 54 | .154 | .315 | 0 | 0 |
| 2015-03-02 | 93 / 413 | 5.323 | 5.619 | 23 | 48 |
| 2015-03-19 | 14 / 71 | .223 | 1.496 | 7 | 4 |
| 2015-03-26 | 36 / 203 | .490 | 1.531 | 26 | 13 |
| 2015-03-31 | 20 / 142 | .228 | .296 | 8 | 5 |
| **Development** | **184 / 961** | **1.502** | **1.679** | **79** | **80** |
| 2016-04-12 | 5 / 47 | .357 | .542 | 0 | 0 |
| 2018-05-20 | 25 / 131 | .813 | 1.194 | 10 | 15 |
| 2018-05-23 | 15 / 97 | 3.680 | 5.304 | 8 | 7 |
| **Transfer** | **45 / 275** | **1.616** | **2.347** | **18** | **22** |
| 2023-07-08, separate | 600 / 5,731 | 10.198 | 10.409 | 260 | 476 |

| Date average | Repeat B | Own + timing | Latest | Mean | Ordered | Swapped |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 1.223 | 1.492 | 1.502 | 1.749 | 1.679 | 2.243 |
| Transfer | 1.091 | 1.176 | 1.616 | 1.660 | 2.347 | 2.345 |
| Birth | 10.241 | 9.996 | 10.198 | 10.174 | 10.409 | 10.702 |

Both main sets passed the planned coverage floors and missed even
zero gain. The improvement over swapping on development did not
transfer. On the only transfer date with numbered other roles, all
five older pairs had identical count vectors. Every informative
transfer swap came from sheets that pool other animals.

## Try to break that conclusion

Gain is latest error minus ordered error. Positive favors three.
Ranges describe sensitivity to groups. Repeated windows share calls,
and date counts are too small for precise population estimates.

| Check on original fit unless specified | Development | Transfer |
| --- | ---: | ---: |
| All cases | −.176595 | −.730342 |
| Omit one test date | −.474077 to +.006067 | −1.002693 to −.283478 |
| Refit without largest training date per fold | −.038390 | −.637649 |
| Remove possible delayed copies | −.176986 (183) | −.730342 (45) |
| Require 500 ms after A's window | +.004790 (166) | −.704691 (39) |
| Omit one test recording keeping all dates, post hoc | −.435297 to +.003978 | −1.120240 to +.237822 |

On May 23, sheet `sw143a_Coda_7`, A rows 23, 25 and 28 precede
B row 29. Repeating B row 27 gets (0, 1, 1, 2) exactly. Latest
scores .051. Ordered predicts four negative values and scores 24.801.
Its excess error on this single case exceeds the whole day's net
loss. Leaving out sheet 7 removes ten cases and changes the transfer
gain from −.730342 to +.237822.

In the opposite direction, row 19 of `sw143a_Coda_3` starts at
76.57817 s with 12 further clicks through 77.28768 s. Its cumulative
counts are (2, 8, 12, 12). Ordered improves on latest here despite
large errors for both, 30.260 vs 37.335. Both sheets stay in.

### Could impossible forecasts explain the loss?

Negative or decreasing counts occurred for 54 ordered vs 32 latest
forecasts in development and 11 vs 7 in transfer. After seeing all
scores we [specified one change](../../experiments/dialogue-history-check.md)
in `6ad5d60`. Replace each forecast with the closest nonnegative,
nondecreasing vector, keeping every case, fit and date weight.

| Post hoc | Latest | Ordered | Gain |
| --- | ---: | ---: | ---: |
| Development | 1.500556 | 1.564413 | −.063856 |
| Transfer | 1.465434 | 1.610029 | −.144594 |
| Birth | 10.182012 | 10.363551 | −.181538 |

The constraint reduced the loss and flipped May 23 alone to +.117181.
Transfer gain still ranged from −.275482 to −.034229 dropping a
date, but from −.349498 to +.243152 dropping a recording. Combining
the constraint with a 500 ms margin gave +.127324 in development
and +.024397 in transfer. These are sensitivities on used data.
They cannot rescue the original prediction.

## Whose clicks and which opportunities?

Use one tag per date in [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues),
holding out whole development dates. Train on all seven to score
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
sw103a and [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings).
We excluded eight nonbinary sheets and two disputed sheets before
selection. In [Aluma et al. S05](../../SOURCES.md#s05-birth-encounter)
any segment-local role can be B. The 17 segments cover one birth.
All transfer and stress dates are now used for this test.

| Sequential filter or volume | Development | Transfer | Birth |
| --- | ---: | ---: | ---: |
| Records with a case / records | 40 / 103 | 12 / 31 | 17 / 17 |
| Marked clicks / series | 13,969 / 2,490 | 2,902 / 533 | 31,367 / 5,731 |
| Candidate B starts | 961 | 275 | 5,731 |
| No preceding other role | −400 | −137 | −2,726 |
| Outside lag | −245 | −67 | −1,894 |
| Short history | −74 | −22 | −216 |
| Ties, short marks or invalid gaps | −7 | 0 | −127 |
| Disputed credit to wearer | −1 | 0 | 0 |
| Competing click within 2 ms | −50 | −4 | −168 |
| Scored | 184 | 45 | 600 |

Source labels are assigned independently of this forecast. We use
the focal flag or local role, with no tracking across recordings.
A matching focal series on another tag excludes either B credit.
Other tags never supply additional forecasts. Collisions, invalid
continuations and disputed credits are retrospective quality checks.
The echo check drops close matches of both initial gaps across roles.
These checks cannot establish direct paths, exclude unmarked sounds
or show that B heard A. A recording boundary can truncate a count.
An absent mark cannot establish silence.

## Reproduction and next test

[Commands and row key](../../experiments/README.md#three-earlier-codas) ·
[scorer](../../experiments/dialogue_history.py). OpenAI Codex designed
and ran the analysis for @ildarshidullin-png. Plan `0eef6d5` preceded
scoring. A second Codex agent implemented it independently from the
raw files and returned development scores before the primary scorer
was complete. We matched those scores and froze `c53eca3` before
either transfer run. A chronological sweep and augmented least squares
matched all 829 case keys, 3,316 targets, 19,896 predictions and
4,974 errors to nine decimals. An exhaustive check over the eight
contiguous partitions of each four-vector matched all 4,974 projected
forecasts within 2 × 10⁻⁹. These check arithmetic on shared inputs.

Retire this specific forecast. A stronger order test needs new
paired tags or independently localized calls that follow the same
two animals through several different openings. Freeze a constrained
forecast before scoring those encounters and require enough distinct
older pairs on multiple dates for swapping to change the input.
