# T-2904 · Does the nearest neighbour predict the next depth better than the group?

**Inconclusive.** At Blake Escarpment the nearest track won 17 of 30
blocks of dates. The [rule set before scoring](https://github.com/levdikpavel/whales2human/blob/d0157c60d81503f9fc3cdfc4e4cf76659fca3f34/experiments/early-bearing/plan.md)
required 20. The average error favoured the nearest track by 2.4%,
but one forecast supplied 82% of that gain. Counting every track
equally put the group ahead.

25 December 2026 · @levdikpavel with OpenAI Codex · [#2904](https://github.com/DenisSergeevitch/whales2human/pull/2904)
· [Run the test](../../experiments/README.md#t-2904-early-bearings)

## What was available at four minutes?

[Whales hunting together share a depth](../../discoveries/shared-depth-elsewhere.md).
If the patch closest to B matters most, one nearby whale's ordinary
clicks might tell us more about where B hunts next than the whole
group's clicks. A shared prey layer or noisy depth estimates could
favour averaging. [Distance alone](../failed/depth-by-distance.md)
has already disappointed on some of these dates.

Use the depth inferred for track B before 240 seconds from file start.
Move that estimate one tenth of the way towards either the nearest
early neighbour's depth or the mean of all eligible early neighbours.
Both forecasts use the same observations and fixed weight. Require
two or more other tracks at least 15° from B in early bearing. Rank
them by distance on a map using early range and bearing. Score against
B's estimated hunting depth from 240 seconds to the end of the file,
a variable interval. Removing all late rows or inserting artificial
late rows left the choices and predictions unchanged.

The [plan](../../experiments/early-bearing/plan.md) and
[implementation details](../../experiments/early-bearing/details.md)
give the acoustic filters and date split. These are @abarsegov's
[T-2559](../../discoveries/shared-depth-elsewhere.md) half-file tables
from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences and the ADEON team
(2020), [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
Original archive terms apply. The recordings [overlap earlier work](../../SOURCES.md#which-recordings-overlap).
All dates were used before. This is exploratory.

| Early neighbours | Blake Escarpment, early / scored | Savannah Deep and Wilmington, early / scored |
| --- | ---: | ---: |
| 0 | 845 / 0 | 271 / 0 |
| 1 | 525 / 0 | 58 / 0 |
| 2 | 295 / 134 | 24 / 4 |
| 3 | 246 / 115 | 18 / 3 |
| 4 or more | 265 / 125 | 1 / 0 |
| Total | 2,176 / 374 | 372 / 7 |

Of those with enough neighbours, 432 of 806 and 36 of 43 lacked
a later estimate. A further 1,370 and 298 tracks respectively appeared
only in the late table. Missing estimates cannot establish silence.
Better tracked animals may differ from the rest.

## How often did nearest win?

At Blake Escarpment, 374 forecasts in 177 files gave 188 wins,
186 losses and no ties. Average squared errors within each UTC
date, then dates within a run of consecutive dates, then the runs
equally. **40 dates gave 30 blocks.** The one-sided exact tail for
17 wins is .292 under independent fair block wins. The
[planned calculation](../../experiments/early-bearing/plan.md#what-could-this-study-detect)
gives a .730 chance of passing if nearest wins 70% of blocks
and only .291 at 60%. Animals could recur across blocks.

| Estimate of B's later depth | Mean squared error (m²) |
| --- | ---: |
| Own early depth alone | 10,951.27 |
| Adjust towards farthest | 10,335.43 |
| Adjust towards a random neighbour, expected loss | 10,038.97 |
| Adjust towards the group mean | 9,953.69 |
| Adjust towards nearest | 9,715.06 |

The group error minus the nearest error averaged **+238.63 m²**.
The middle 95% of 20,000 whole-block resamples ran from −117.54
to +727.25 m². Dropping one block at a time gave +45.29 to +289.53.
Dropping the busiest date alone (10 September 2018, 45 tracks)
gave +245.37. Each row below changes one condition.

| Check | Tracks | Blocks won | Group minus nearest (m²) |
| --- | ---: | ---: | ---: |
| Bearings at least 30° apart | 269 | 12/20 | +128.44 |
| Nearest ahead by at least 500 m | 181 | 11/20 | +356.86 |
| Every track weighted equally | 374 | — | −96.27 |
| Savannah Deep and Wilmington only | 7 | 3/5 | +856.20 |

The last row has five individual wins and two losses in six files
on six dates. Five blocks have only .168 chance of passing at a
70% win rate. The dates and every miss are in the replay.

## Where did the gain come from?

On [16 June 2019](../../experiments/depth-elsewhere/escarpment-halves.csv#L629-L632)
B started at 428 m, with neighbours at 497 and 778 m. The nearer
one was deeper. Nearest predicted 463 m and the group 448.95 m.
Both missed the later 664 m badly. Their difference in squared
errors was 5,845.50 m². This was the only forecast in its block.
It contributed 194.85 of the 238.63 m² overall saving.

The largest individual loss came on [10 September 2018](../../experiments/depth-elsewhere/escarpment-halves.csv#L3559-L3560).
B went from 262 to 680 m. Nearest predicted 281.5 m and the group
298 m (−12,878.25 m²). The biggest win came on
[30 October 2019](../../experiments/depth-elsewhere/escarpment-halves.csv#L1575-L1576).
B went from 855 to 653 m. Nearest predicted 788.5 m and the group
812.73 m (+7,154.49 m²). That four-day block still favoured the group.

[After seeing the scores](../../experiments/early-bearing/decisions.md)
we checked how the forecasts were weighted. Nearest won 4 of 10
single-track blocks (mean +461.14 m²) and 13 of 20 larger blocks
(+127.37). Removing both 16 June 2019 and 30 April 2018, the two
largest positive blocks, leaves −10.26 m² over the other 28.

For any common step k from 0 to 1, the average saving is
3,156.10k − 7,697.97k² m². It changes sign at .410. Removing
those two blocks moves the crossing to .085, below the planned .10.
Under equal track weights the saving is −555.75k − 4,069.01k².
The group wins for **every** positive step under that weighting.
We kept the original step and decision.

## Which bearing was known?

A separate check concerns the [earlier four-minute comparison](../../experiments/depth-elsewhere/after.py#L84-L129).
It accepts even a single neighbour and screens early neighbours
against B's **later** bearing. It also standardizes depth using
the full data for each station and half. The [published 11%](../../experiments/depth-elsewhere/next.txt)
is a retrospective association. Replaying the regression gives
10.56% less pooled squared error than zero on 132 Savannah Deep
and Wilmington targets across 42 recorder-days. For 108 there is
no early B bearing in the table to make this choice at minute four.

For the other 24, keep the same standardized depths and Blake
Escarpment coefficients. Compare adding neighbours to own history.
Changing only the bearing used to select them gives the following.

| Screen | Targets | Recorder-days | Error saved over own |
| --- | ---: | ---: | ---: |
| Later bearing | 24 | 13 | 4.0229% |
| Later bearing on common targets | 20 | 12 | 6.3013% |
| Early bearing on common targets | 20 | 12 | 6.3223% |

The early screen loses [three on 17 August 2020](../../experiments/depth-elsewhere/elsewhere-halves.csv#L336-L351)
and [one on 8 June 2019](../../experiments/depth-elsewhere/elsewhere-halves.csv#L523-L525).
It adds none. Four retained forecasts change (late lines 203, 486,
591 and 631). The largest shift is 0.00976 standard deviations on
[line 203](../../experiments/depth-elsewhere/elsewhere-halves.csv#L203).
Most of the difference comes from which targets remain. At Blake
Escarpment, the fitting site, 616 become 606 (21 lost, 11 added).
Of 595 common targets, 74 change neighbours and the saving falls
from 1.27% to 1.15%. Using exact tenths of degrees left all sets intact.

## What remains open

A second implementation used the cosine rule and rational arithmetic
to verify 381 forecasts and checked membership for all 2,621 late
rows. Both scripts used the same tables. This check did not refit
the audit regression or reconstruct tracks from audio.

Track IDs are local to files. The original tracking may use later
clicks. An early average location cannot establish simultaneous
proximity. Split tracks, echoes and shared acoustic errors remain
possible. Neither the [simultaneous result](../../discoveries/shared-depth-elsewhere.md)
nor the [movement and hunting](listener-summary.md) and
[listener forecast](listener-map.md) guides change. We cannot tell
whether B heard A or was already moving.

On fresh encounters, require three or more verified simultaneous
animals, synchronized pressure and sound records, and an independent
map of prey depth. Freeze identities and distances before the cutoff.
Compare nearest and group after accounting for B's own vertical speed
and local prey depth, holding out entire encounters.
