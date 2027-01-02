# Can one annotated call reverse the apparent ascent gain?

27 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/call-influence/plan.md) · [Replay](../../experiments/README.md#one-call-at-a-time) · [Listener guide](../current/listener-summary.md)

**No single deletion reversed the gain, but one removed 97.4% of it.**
In [#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
the leading rule reduced four-second ascent error by 22.29 mm compared
with continuing recent vertical speed. Its worst single deletion left
0.58 mm after refitting. Dropping all of March 19 from the original
average had instead produced a 3.56 mm loss. The original rule still
fails its controls and the joint rotation test (0.687).

## Which event mattered?

Forecast 2729 uses the last two gaps of a five-click call relative
to earlier timing, the apparent caller's prior direction and the
speed difference between tags. The forecast is issued one second
after B's marked end, rounded down to tenths. We tested a prediction
about this existing result after seeing its score. No fresh test
dates were reserved.

The earlier pair on CSV lines 1474/1333 and the current pair
1475/1334 remove the same observation, 078c:1475/078a:1334.
The effect first appears when leaving that observation out of
the score. Relearning the coefficients reduces the gain further.

| Held date | Cases left | Original gain (mm) | Fixed fits (mm) | Refit (mm) | Refit slope |
|---|---:|---:|---:|---:|---:|
| March 19 | 2 | 73.97 | 10.66 | 10.66 | −2.79671 |
| March 31 | 41 | −0.12 | −0.12 | −0.51 | −2.68732 |
| April 1 | 24 | −6.99 | −6.99 | −8.41 | −3.01208 |
| Equal date average | 67 | 22.29 | 1.18 | 0.58 | |

March 19 is held out of its own training, so its remaining predictions
cannot change. It enters the other two fits. The other March 19
deletions, 1350/1478, 1356/1482 and 1369/1484, left refitted gains
of 30.69, 64.60 and 35.07 mm respectively. [All deletions](../../experiments/call-influence/results/2729.csv).

## Why refitting matters

Across 68 comparisons, 24 matched pairs served both as current and
reference. Thirteen pairs also contributed an intervening mark.
The [112 pair exclusions](../../experiments/call-influence/results/deletions.csv)
removed one case 78 times, two cases 31 times and three cases three
times. All retained observations on each date. There were 86 different
sets of removed cases. We did not reselect the remaining calls.

Of 20,000 correlated forecasts, 16,248 had no positive original gain.
Among the 3,752 positive forecasts, 3,505 had adequate parent support.

| Positive forecasts | Lost gain after refitting | Kept gain after refitting |
|---|---:|---:|
| Lost gain with fixed fits | 2,286 | 4 |
| Kept gain with fixed fits | 975 | 487 |

Thus 975 rules would appear robust to every single exclusion if only
the average were recomputed. Of 487 surviving both diagnostics,
16 lacked support, 468 were retired and only IDs 120, 180 and 14120
were originally inconclusive. None passed the original criteria.

| Batch | No original gain | Lost after refitting | Kept after refitting | Kept both, supported |
|---|---:|---:|---:|---:|
| [1](../../experiments/call-influence/results/batch-01.csv) | 1757 | 222 | 21 | 21 |
| [2](../../experiments/call-influence/results/batch-02.csv) | 1538 | 404 | 58 | 58 |
| [3](../../experiments/call-influence/results/batch-03.csv) | 1572 | 323 | 105 | 103 |
| [4](../../experiments/call-influence/results/batch-04.csv) | 1716 | 261 | 23 | 23 |
| [5](../../experiments/call-influence/results/batch-05.csv) | 1585 | 379 | 36 | 36 |
| [6](../../experiments/call-influence/results/batch-06.csv) | 1544 | 348 | 108 | 108 |
| [7](../../experiments/call-influence/results/batch-07.csv) | 1685 | 296 | 19 | 19 |
| [8](../../experiments/call-influence/results/batch-08.csv) | 1484 | 458 | 58 | 56 |
| [9](../../experiments/call-influence/results/batch-09.csv) | 1614 | 339 | 47 | 47 |
| [10](../../experiments/call-influence/results/batch-10.csv) | 1753 | 231 | 16 | 0 |

## Limits and checks

We reused Dominica Sperm Whale Project data through Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Hold out each 2015
date with simultaneous tags and overlapping views together. A match
links annotations. It cannot verify the speaker, hearing, direct path
or attachment. Shared motion and coverage could explain the gain.
The [Azores echo deposit](https://zenodo.org/records/3981161)
and its [Dryad record](https://doi.org/10.5061/dryad.tqjq2bvwg)
describe the same sw17_196a data. They add no verified pair.

Codex rebuilt the parent sample under the original eligibility and
clock rules. Of 245 unique matches, 122 failed role, dispute or count
screens, one failed gap flags, 21 lacked a reference and 33 failed
spacing. No further losses to pressure coverage. We verified parent
model and baseline errors at table precision. Independent code using
the source CSV and six MATs matched every removal set, all minima,
first minimizing pairs and erasure counts within 1e−10 m or exactly
for identifiers and counts. Three tests and planted and held-out
checks passed. The twelve CSVs reproduced byte for byte.

The decisive test still needs unused paired dives with continuous
synchronized audio and depth, independent caller attribution and
verified arrivals. A deletion cannot supply biological replication.
