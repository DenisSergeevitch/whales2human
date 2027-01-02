# T-3611 · Does placement of intervening clicks predict vertical travel?

27 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-lateweight-plan.md) · [Replay](../../experiments/README.md#placement-of-intervening-clicks) · [Listener guide](../current/listener-summary.md)

**Giving late clicks more weight failed its most direct test.**
Among 12 comparisons with exactly five intervening clicks, the
leading forecast added 5.05 mm of absolute error over projecting
recent speed. Reversing the weights added 4.46 mm. The late rule
also lost in each half of that comparison.

## Holding the click count fixed

[#3607](https://github.com/DenisSergeevitch/whales2human/pull/3607)
gave every intervening click equal influence over the contribution
of previous timing. We tested whether activity close to the current
onset weakens that contribution more. Give a click at the midpoint
one unit of weight, twice its fractional position in the gap.
Every five units halve the contribution. Reverse the direction for
the mirror control. Count only pre-onset clicks from annotations
starting between the previous end (included) and current start
(excluded). A gap in annotations cannot establish silence.

The leading forecast, ID 2729, predicts four seconds of upward
travel by B. One second after the marked end on B, rounded down
to tenths, correct the projection of B's recent speed using the
log ratio of the last two intervals minus the weighted earlier
ratio. The correction depends on A's prior vertical direction and
the absolute speed difference between the two tags.

Each row below averages cases equally. Positive values are **extra
absolute error** in mm over speed. The third row pools the first two.

| Mean position of five clicks | Cases | Late | Mirror | Uniform | Starts |
|---|---:|---:|---:|---:|---:|
| First half or midpoint | 8 | 6.15 | 5.82 | 5.70 | 6.08 |
| Second half | 4 | 2.86 | 1.75 | 2.36 | 2.42 |
| All five-click gaps | 12 | 5.05 | 4.46 | 4.59 | 4.86 |

Uniform and start weights agree for these twelve cases but differ
during training, so their fitted predictions can differ. All four
late cases here come from April 1. Placement and date are confounded.

## Why the overall gain is fragile

With equal weight per date over all 68 comparisons, errors were
80.73 mm for speed, 64.82 for current timing alone, 67.16 for
elapsed time, **58.45 for late**, 58.94 for mirror, 58.36 for uniform
and 56.98 for counting starts. Shifting the contrast one call gave
81.84 mm. Forecasting five seconds earlier lost 13.99 mm to speed.

| 2015 date | Tags | Empty | Early or midpoint | Late | Gain over speed (mm) |
|---|---|---:|---:|---:|---:|
| March 19 | 078a/c | 1 | 1 | 1 | 74.36 |
| March 31 | 090a/b | 25 | 6 | 10 | 0.08 |
| April 1 | 091a/b | 6 | 9 | 9 | −7.61 |

Omitting March 19 from the average without refitting turns a 22.28 mm
gain into a 3.77 mm loss. Equal weighting per case gains 0.64 mm,
with 3.90 mm gained for 48 empty or early gaps and 7.18 mm lost for
20 late gaps. ID 2729 beat speed 16 times, tied 16 and lost 36.
It gained 199.42 mm on 078c line 1475 paired with 078a line 1334
and lost 103.15 mm on 090a line 2082 paired with 090b line 2367.
Across 13 sensitivity runs the date-balanced gain ranged from
13.43 to 32.39 mm.

## Ten batches on the same encounters

In a [post hoc check](https://github.com/DenisSergeevitch/whales2human/pull/3611#issuecomment-8122875894),
@crimeacs reported the following results.
Late weighting beat its mirror in 7,922 of 18,000 supported forecasts
(44.0%). The weights differed by more than 0.1 in only 23 of 68 cases.
The forecasts share those cases, so the percentage describes this
family of forecasts.

Of 20,000 forecasts, 17,953 retired, 47 remained inconclusive and
2,000 lacked support. Batch 10 lacked positive signs when March 31
was held out. Only 3355 passed every candidate requirement except
rotation. In 712 of 999 joint rotations the best gain matched or
exceeded 27.59% (adjusted fraction 0.713, required ≤0.05). Rotating
within tags can disrupt dive phase and only covers this panel.

Best by relative gain within each batch, including unsupported rows.
Signs give positive counts on each date in order. Remaining signs
were negative. Local cycle 58 predicts three-second net depth change
from duration and A's speed change.

| Batch | Positive signs | Best ID | Gain | Inconclusive | Cycle 58 gain (mm) |
|---|---|---:|---:|---:|---:|
| [1](../../experiments/paired-lateweight-results/batch-01.csv) | 0, 23, 24 | 1255 | 10.72% | 2 | -23.79 |
| [2](../../experiments/paired-lateweight-results/batch-02.csv) | 2, 26, 24 | 2729 | 27.59% | 12 | -82.05 |
| [3](../../experiments/paired-lateweight-results/batch-03.csv) | 1, 15, 16 | 5330 | 19.60% | 1 | -21.28 |
| [4](../../experiments/paired-lateweight-results/batch-04.csv) | 1, 22, 18 | 6976 | 15.61% | 3 | -99.28 |
| [5](../../experiments/paired-lateweight-results/batch-05.csv) | 2, 20, 8 | 8729 | 26.11% | 0 | -49.97 |
| [6](../../experiments/paired-lateweight-results/batch-06.csv) | 1, 16, 4 | 10375 | 17.35% | 2 | -64.32 |
| [7](../../experiments/paired-lateweight-results/batch-07.csv) | 3, 17, 0 | 12119 | 10.16% | 2 | -19.43 |
| [8](../../experiments/paired-lateweight-results/batch-08.csv) | 1, 34, 24 | 14729 | 25.02% | 20 | -22.68 |
| [9](../../experiments/paired-lateweight-results/batch-09.csv) | 1, 20, 16 | 17350 | 15.52% | 5 | -21.15 |
| [10](../../experiments/paired-lateweight-results/batch-10.csv) | 0, 11, 0 | 18326 | 11.41% | 0 | -80.74 |

## What the recordings establish

The [archive search](../../SOURCES.md#s3611a-recording-search)
established no new qualifying pair. One ZIP remains unresolved.
Reuse Dominica Sperm Whale Project recordings through Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Hold out one date
at a time with both tags and overlapping views together. All three
dates were examined before the [plan commit](https://github.com/loglapa/whales2human/commit/a23a1da747ec9f571e9eb8a6271f5235fceed4c9).
No scoring changes after freezing.

Of 245 unique matches, exclude 107 for roles, four disputes,
11 for other counts, one for gap flags, 21 without recent references
and 33 for spacing. No additional coverage losses. Another B start
appeared in 53 follow-up windows. Only ten-second spacing changed
membership among sensitivity runs, dropping 30 and adding 10.


Wearer credits and matched timing leave attachment, speaker, echoes,
drift and direct arrival unresolved. Shared activity may affect both
annotation density and depth. This exploratory analysis cannot
exclude a listener response.

Codex ran 18 tests and 20,000 planted checks. A separate calculation
from the CSV and six pressure files matched placements, 1,360,000
case gains and 9,990 batch maxima within 1e−10. To reconstruct the
first table, keep main cases with I=5, split by L≤5 versus L>5 and
negate the corresponding mean gains in summary 2729, converting
metres to mm. Use case_gains and the mirror, uniform and calls
variants of that field. No refitting.

Seek early and late placements within the same unused dives at
matched click count and elapsed time. Require continuous synchronized
audio and depth on both tags with verified callers and arrivals.
