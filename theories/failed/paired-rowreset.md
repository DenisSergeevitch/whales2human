# T-3636 · Do boundaries between intervening calls predict vertical travel?

27 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-rowreset-plan.md) · [Replay](../../experiments/README.md#intervening-call-boundaries) · [Listener guide](../current/listener-summary.md)

**Respecting the marked boundaries made the leading forecast worse.**
Across the 16 cases with two or more intervening rows, estimating
spacing separately in each row added 1.87 mm of error per case
relative to recent speed. Pooling the same clicks saved 0.93 mm.
Even moving the boundaries by one click cost less than keeping them.

## The comparison that can separate the rules

In [#3622](https://github.com/DenisSergeevitch/whales2human/pull/3622),
a long gap between calls could outweigh smaller gaps within them.
If tightly packed clicks convey redundant timing information within
a call, the discount might start afresh at each new call. We therefore
calculated an effective click count in each intervening annotation
and summed the counts. Every five effective clicks halve the earlier
call's contribution. A rival shifts the first click to the end of the
list and splits the times back into blocks of the original sizes.
The total number and times of the clicks stay fixed.

Use each annotation beginning from the previous end up to but excluding
the current start on B, and only its clicks preceding that start.
Count one for a single time, otherwise one plus the squared span
divided by the sum of squared consecutive gaps. Annotation choices
and overlapping trains may affect the result. No marks need not mean
silence.

ID 2729 led again. One second after B's marked end rounded down
to tenths, forecast four seconds of upward travel. Correct B's recent
speed projection using the log ratio of the last two gaps minus the
weighted earlier ratio. A's prior vertical direction sets the sign
of the predictor, and the absolute speed difference between tags
scales it.

These are mean reductions in absolute error in mm versus speed.
Positive means better. Each case has equal weight within the row.
No refitting for subsets. With one or zero rows all three boundary
rules give identical counts but their fitted coefficients can differ.

| Intervening rows | Cases | Per row | Pooled | Displaced | Uniform clicks | Starts |
|---|---:|---:|---:|---:|---:|---:|
| Two or more | 16 | −1.87 | 0.93 | −0.88 | −1.92 | −1.81 |
| Zero or one | 52 | 1.52 | 1.55 | 1.53 | 1.55 | 2.07 |

For multiple rows the effective count ranged from 7.9341 to 22.4964
with original boundaries and 4.1649 to 14.3587 with displaced ones.
Both ranged from 0 to 4.9901 for the remaining cases.

## Why the average is misleading

| 2015 date | Tags | Cases | Multiple rows | Gain over speed (mm) |
|---|---|---:|---:|---:|
| March 19 | 078a/c | 3 | 1 | 73.97 |
| March 31 | 090a/b | 41 | 9 | −0.12 |
| April 1 | 091a/b | 24 | 6 | −6.99 |

With equal date weights, absolute error was 80.73 mm for speed,
64.82 for current timing alone, 58.44 for per-row spacing, 58.00
for pooling, 58.32 for displaced boundaries and 56.98 for starts.
Shifting the contrast one call gave 81.84 mm. Forecasting five
seconds earlier lost 13.51 mm to speed. Omitting March 19 without
refitting turned the 22.28 mm gain into a 3.56 mm loss. Equal case
weighting gave a 0.72 mm gain. ID 2729 beat speed 16 times, tied
16 and lost 36. It gained 200.57 mm on 078c line 1475 paired with
078a line 1334 and lost 102.87 mm on 090a line 2082 paired with
090b line 2367.

## Ten batches sharing the same dates

17,993 retired, 7 inconclusive, 2,000 insufficient and no candidates.
Batch 10 lacked positive signs when March 31 was held out. Only
ID 120 passed every candidate condition except rotation. In 686 of
999 within-tag rotations the best relative gain matched or exceeded
27.61% (adjusted fraction 0.687, required ≤0.05). This check covers
only this panel and can disrupt dive phase.

Best by relative gain including unsupported rows. Positive signs by
date in order, remaining signs negative. Local cycle 58 forecasts
three-second net depth change from duration and A's speed change.

| Batch | Positive signs | Best ID | Gain | Inconclusive | Cycle 58 gain (mm) |
|---|---|---:|---:|---:|---:|
| [1](../../experiments/paired-rowreset-results/batch-01.csv) | 0, 23, 24 | 120 | 12.34% | 2 | -29.68 |
| [2](../../experiments/paired-rowreset-results/batch-02.csv) | 2, 26, 24 | 2729 | 27.61% | 2 | -84.75 |
| [3](../../experiments/paired-rowreset-results/batch-03.csv) | 1, 15, 16 | 5330 | 19.58% | 0 | -26.32 |
| [4](../../experiments/paired-rowreset-results/batch-04.csv) | 1, 22, 18 | 7913 | 16.17% | 0 | -104.40 |
| [5](../../experiments/paired-rowreset-results/batch-05.csv) | 2, 20, 8 | 8729 | 25.99% | 0 | -55.64 |
| [6](../../experiments/paired-rowreset-results/batch-06.csv) | 1, 16, 4 | 10254 | 17.28% | 1 | -63.55 |
| [7](../../experiments/paired-rowreset-results/batch-07.csv) | 3, 17, 0 | 12119 | 11.55% | 1 | -25.62 |
| [8](../../experiments/paired-rowreset-results/batch-08.csv) | 1, 34, 24 | 14729 | 25.24% | 1 | -30.11 |
| [9](../../experiments/paired-rowreset-results/batch-09.csv) | 1, 20, 16 | 17350 | 16.23% | 0 | -22.52 |
| [10](../../experiments/paired-rowreset-results/batch-10.csv) | 0, 11, 0 | 18114 | 12.19% | 0 | -83.90 |

## What the recordings establish

The [archive search](../../SOURCES.md#s3636a-recording-search)
established no new qualifying pair.
Reuse Dominica Sperm Whale Project recordings through Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Hold out one date
at a time with both tags and overlapping views together. All three
dates were examined before the [plan commit](https://github.com/loglapa/whales2human/commit/ff4284b22d46dcf99ee17a0869ca5d5fd02fe9ae).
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

Codex ran 21 tests and 20,000 planted checks. A separate calculation
from the CSV and six pressure files matched effective counts, 1,360,000
case gains and 9,990 batch maxima within 1e−10.
The full replay reproduced all ten tables byte for byte. The
[subset script](../../experiments/paired_rowreset_subset.py)
rebuilds the first table directly from the audit.

Seek unused paired dives with continuous synchronized audio and depth,
verified callers and direct arrivals. Compare genuine and shifted
boundaries on calls separated independently of their gap lengths.
