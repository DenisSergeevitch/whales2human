# T-3607 · Do individual clicks predict movement better than call starts?

27 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-clickload-plan.md) · [Replay](../../experiments/README.md#clicks-between-calls) · [Listener guide](../current/listener-summary.md)

**Counting clicks lost to counting starts on the leading forecast.**
The apparent gain over recent speed came from just three comparisons
on March 19. Across the other two dates the forecast added 3.57 mm
of error on average, giving each date equal weight.

## Where the predictions differ

[#3597](https://github.com/DenisSergeevitch/whales2human/pull/3597)
halved the contribution of an earlier call for every intervening call
marked on B's tag. Here five intervening clicks halve it. A single
click leaves about 87% of that contribution. Count only annotated
clicks before the current onset from rows starting after or at the
previous end. Short calls and overlapping calls can both give low
counts. Neither establishes how many clicks reached an animal.

The best relative gain came from the same forecast as before, ID 2729.
One second after the end marked on B, rounded down to tenths, project
B's recent vertical speed for four seconds. Correct the upward travel
using the log ratio of the final two gaps compared with the weighted
earlier ratio. The sign depends on A's prior vertical direction and
the magnitude scales with the absolute speed difference between tags.

| Forecast | Date-balanced absolute error (mm) |
|---|---:|
| Recent speed | 80.73 |
| Current timing alone | 64.82 |
| Discount by elapsed time | 67.16 |
| Discount by starts | 56.98 |
| Discount by clicks | 58.36 |
| Move click contrasts one call forward | 81.85 |

The two rules give different weights on just 18 of 68 comparisons.
Separate training fits also change predictions when weights agree.
Below, positive numbers mean less error than projecting speed.
Each comparison gets equal weight within a row. The last two rows
divide the 20 single starts and overlap the first two rows.

| Intervening annotations | Cases | Click gain (mm) | Start gain (mm) |
|---|---:|---:|---:|
| Equal weights, including 32 without starts | 50 | 3.81 | 3.89 |
| Different weights | 18 | −7.81 | −6.43 |
| One start, five clicks | 12 | −4.59 | −4.86 |
| One start, fewer than five clicks | 8 | −12.70 | −9.83 |

Across all 20 single starts the click rule lost 7.84 mm and the
start rule lost 6.85 mm. ID 2729 won 16 times against speed, tied
15 and lost 37. The largest loss was 102.91 mm on 090a CSV line
2082 paired with 090b line 2367. The largest gain was 201.47 mm
on 078c line 1475 paired with 078a line 1334. Moving B back five
seconds lost 13.44 mm. Equal weighting of all calls gained 0.73 mm.

## Ten batches on the same encounters

Of 20,000 forecasts, 17,939 lost to a rival or baseline, 61 remained
inconclusive and 2,000 lacked support. No candidate passed.
Batch 10 lacked a positive sign when March 31 was held out.
Only IDs 120 and 3355 passed every candidate requirement except
the joint rotation check. In 693 of 999 within-tag rotations the
best relative gain matched or exceeded 27.71% (adjusted fraction
0.694, required ≤0.05). Circular shifts may disrupt dive phase.
This check covers this panel only. Selection over previous studies
and reuse of dates preclude confirmation.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
these are 120 and 7380. Forecast 3355 loses .01 mm on April 1 and drops
out. No forecast passes, as before.

Best by relative gain within each batch, including unsupported rows.
Signs give positive counts on the three dates in order. All remaining
signs were negative. Local cycle 58 predicts net depth change over
three seconds from duration and A's speed change.

| Batch | Positive signs | Best ID | Gain | Inconclusive | Cycle 58 gain (mm) |
|---|---|---:|---:|---:|---:|
| [1](../../experiments/paired-clickload-results/batch-01.csv) | 0, 23, 24 | 120 | 12.20% | 6 | -28.71 |
| [2](../../experiments/paired-clickload-results/batch-02.csv) | 2, 26, 24 | 2729 | 27.71% | 21 | -83.60 |
| [3](../../experiments/paired-clickload-results/batch-03.csv) | 1, 15, 16 | 5330 | 19.61% | 1 | -25.22 |
| [4](../../experiments/paired-clickload-results/batch-04.csv) | 1, 22, 18 | 7913 | 16.03% | 3 | -103.01 |
| [5](../../experiments/paired-clickload-results/batch-05.csv) | 2, 20, 8 | 8729 | 26.14% | 3 | -54.30 |
| [6](../../experiments/paired-clickload-results/batch-06.csv) | 1, 16, 4 | 10254 | 17.27% | 0 | -62.66 |
| [7](../../experiments/paired-clickload-results/batch-07.csv) | 3, 17, 0 | 12119 | 11.46% | 4 | -24.63 |
| [8](../../experiments/paired-clickload-results/batch-08.csv) | 1, 34, 24 | 14729 | 25.39% | 16 | -28.93 |
| [9](../../experiments/paired-clickload-results/batch-09.csv) | 1, 20, 16 | 17350 | 16.17% | 7 | -21.45 |
| [10](../../experiments/paired-clickload-results/batch-10.csv) | 0, 11, 0 | 18114 | 12.12% | 0 | -82.89 |

## What the recordings establish

The [archive search](../../SOURCES.md#s3607a-recording-search)
established no new qualifying pair. One ZIP remains unresolved.
Reuse Dominica Sperm Whale Project recordings through Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Hold out one date
at a time with both tags and overlapping views together. All three
dates were examined before the [plan commit](https://github.com/loglapa/whales2human/commit/acfd399124733d3995c8151ba442725d12f3bbd4).
No scoring changes after freezing.

| 2015 date | Tags | Cases | One start, fewer than five clicks | ID 2729 gain (mm) |
|---|---|---:|---:|---:|
| March 19 | 078a/c | 3 | 1 | 74.25 |
| March 31 | 090a/b | 41 | 5 | −0.08 |
| April 1 | 091a/b | 24 | 2 | −7.06 |

Of 245 unique matches, exclude 107 for roles, four disputes,
11 for other counts, one for gap flags, 21 without recent references
and 33 for spacing. No additional coverage losses. Another B start
appeared in 53 follow-up windows. Only ten-second spacing changed
membership among sensitivity runs, dropping 30 and adding 10.
ID 2729 gains ranged from 13.19 to 33.09 mm across reruns.

Matching times and intervals with wearer credits is retrospective.
Attachment, speaker, echoes, clock drift and direct arrival remain
unverified. Shared activity and annotation coverage could affect
both counts and movement. The test concerns marked timing and
depth on a possible listener's tag. It cannot exclude a response.

Codex implemented the panel and ran 17 synthetic tests and 20,000
planted checks. A separate calculation from the CSV and six pressure
files reconstructed the references and counts, 1,360,000 case gains
and 9,990 batch rotation maxima within 1e−10. Full replay reproduced
the ten tables byte for byte. To reproduce the single-start comparison,
select main cases with M=1 and split by I. Average case_gains and
calls_case_gains at their matching positions in summary 2729.

The decisive next comparison holds elapsed time and one intervening
start fixed on unused dives with varying verified click counts.
It needs continuous synchronized raw audio and depth on both tags,
independent caller identification and direct arrivals across dives.
