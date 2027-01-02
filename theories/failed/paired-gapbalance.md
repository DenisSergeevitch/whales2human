# T-3622 · Do evenly spaced intervening clicks predict vertical travel?

27 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-gapbalance-plan.md) · [Replay](../../experiments/README.md#spacing-of-intervening-clicks) · [Listener guide](../current/listener-summary.md)

**The forecast lost to projecting recent speed where spacing could matter.**
On the 29 comparisons with at least three intervening clicks, weighting
even spacing added 1.48 mm of error per comparison. The opposite rule
added 3.23 mm. When we held the count at five, the ordering reversed.

## How much information does a cluster add?

Two trains can have the same count, span and mean position but
different internal gaps. For clicks at 0, 1, 2, 3 and 4 seconds,
our rule counts five. At 0, 0.5, 2, 3.5 and 4 it counts 4.2.
It adds one to the squared span divided by the sum of squared gaps.
This discounts closely spaced clicks as potentially redundant.
The rival subtracts this effective count from twice the raw count,
so the second train counts as 5.8. These are working hypotheses.
Neither establishes what a whale heard.

Follow [#3611](https://github.com/DenisSergeevitch/whales2human/pull/3611)
on the same annotations. Each five effective clicks halve the earlier
call's contribution. Pool clicks strictly before the current start
from annotations beginning between the previous end (included) and
current onset (excluded). Missing marks and pooling different callers
can create irregular gaps. A gap in annotations cannot establish silence.

The largest relative improvement again came from ID 2729. Predict
four seconds of upward travel by B one second after the annotated end
on B, rounded down to tenths. Adjust B's recent speed projection
using the log ratio of the last two gaps minus the weighted earlier
ratio. A's prior vertical direction sets the sign of the predictor.
The absolute speed difference between tags scales it.

## Where the rules disagree

The table gives reductions in absolute error in mm against recent
speed with equal weight per case. Negative means worse. These are
the planned subsets of the same held-date fits. The first row is
part of the second. Separate training fits can differ even where
the test weights coincide.

| Intervening clicks | Cases | Effective count | Even spacing | Clusters | Uniform | Late | Starts |
|---|---:|---|---:|---:|---:|---:|---:|
| Five | 12 | 4.46–4.99 | −4.74 | −4.43 | −4.59 | −5.05 | −4.86 |
| Three or more | 29 | 2.24–10.63 | −1.48 | −3.23 | −3.04 | −3.40 | −3.14 |
| Fewer than three | 39 | 0–2 | 3.55 | 3.55 | 3.54 | 3.65 | 4.35 |

Ten of twelve five-click cases came from April 1 and two from
March 31. This narrow range of effective counts gives little leverage
to separate the explanations. No claim of absent response follows.

Across all cases with dates equally weighted, mean absolute errors
in mm were 80.73 for recent speed, 64.82 for current timing alone,
58.36 for uniform clicks, 58.45 for late clicks, 58.29 for clusters,
**58.00 for even spacing** and **56.98 for starts**. A one-call shift
gave 81.74 mm. Forecasting five seconds earlier lost 13.60 mm to speed.

| 2015 date | Tags | Fewer than three | Three or more | Gain over speed (mm) |
|---|---|---:|---:|---:|
| March 19 | 078a/c | 2 | 1 | 73.82 |
| March 31 | 090a/b | 30 | 11 | 0.57 |
| April 1 | 091a/b | 7 | 17 | −6.23 |

Omit March 19 from the average without refitting and the 22.72 mm
gain becomes a 2.83 mm loss. Equal weighting per case gains 1.41 mm.
ID 2729 won 16 times against speed, tied 18 and lost 34. The largest
gain was 201.84 mm on 078c line 1475 paired with 078a line 1334.
The largest loss was 102.67 mm on 090a line 2082 paired with 090b
line 2367. Date-balanced gains ranged from 13.26 to 33.54 mm
across 13 sensitivity runs.

## Ten batches on the same encounters

Of 20,000 forecasts, 17,955 retired, 45 remained inconclusive and
2,000 lacked support. Batch 10 lacked positive signs when March 31
was held out. Only 14660 and 15355 passed every candidate requirement
except rotation. In 759 of 999 joint rotations the best gain matched
or exceeded 28.15% (adjusted fraction 0.760, required ≤0.05).
Rotation can disrupt dive phase and covers this panel only.

The table includes unsupported rows. Signs are positive counts by
date in order, all other signs negative. Local cycle 58 predicts
three-second net depth change from duration and A's speed change.

| Batch | Positive signs | Best ID | Gain | Inconclusive | Cycle 58 gain (mm) |
|---|---|---:|---:|---:|---:|
| [1](../../experiments/paired-gapbalance-results/batch-01.csv) | 0, 23, 24 | 1536 | 9.70% | 1 | -13.95 |
| [2](../../experiments/paired-gapbalance-results/batch-02.csv) | 2, 26, 24 | 2729 | 28.15% | 12 | -70.05 |
| [3](../../experiments/paired-gapbalance-results/batch-03.csv) | 1, 15, 16 | 5517 | 20.56% | 0 | -4.36 |
| [4](../../experiments/paired-gapbalance-results/batch-04.csv) | 1, 22, 18 | 6526 | 23.46% | 5 | -84.04 |
| [5](../../experiments/paired-gapbalance-results/batch-05.csv) | 2, 20, 8 | 8729 | 24.65% | 2 | -39.52 |
| [6](../../experiments/paired-gapbalance-results/batch-06.csv) | 1, 16, 4 | 11917 | 18.56% | 9 | -44.52 |
| [7](../../experiments/paired-gapbalance-results/batch-07.csv) | 3, 17, 0 | 13399 | 10.69% | 0 | -12.61 |
| [8](../../experiments/paired-gapbalance-results/batch-08.csv) | 1, 34, 24 | 14729 | 25.46% | 10 | -17.66 |
| [9](../../experiments/paired-gapbalance-results/batch-09.csv) | 1, 20, 16 | 16530 | 23.10% | 6 | -6.38 |
| [10](../../experiments/paired-gapbalance-results/batch-10.csv) | 0, 11, 0 | 18254 | 16.28% | 0 | -65.42 |

## What the recordings establish

The [archive search](../../SOURCES.md#s3622a-recording-search)
established no new qualifying pair.
Reuse Dominica Sperm Whale Project recordings through Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Hold out one date
at a time with both tags and overlapping views together. All three
dates were examined before the [plan commit](https://github.com/loglapa/whales2human/commit/918e9d216f25b00dd0b29e317590c94dbe1035a2).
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

Codex ran 20 tests and 20,000 planted checks. A separate calculation
from the CSV and six pressure files matched effective counts, 1,360,000
case gains and 9,990 batch maxima within 1e−10.
The full replay reproduced all ten tables byte for byte. The
[subset script](../../experiments/paired_gapbalance_subset.py)
rebuilds the first table directly from the audit.

Seek paired unused dives with continuous synchronized sound and depth,
independent caller identification and verified arrivals. Compare
even and clustered clicks within dives at matched count, span and
mean position before testing movement.
