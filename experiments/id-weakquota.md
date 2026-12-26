# Prior medians recover more marks but lose perfect rejection in one file

[Plan 77d50599f](id-weakquota-plan.md) · [Frozen thresholds a436d6b00](id-weakquota-support.txt) · [Decisions](id-weakquota-decisions.csv) · [Full counts](id-weakquota-results.txt)

**Both chronological cutoffs admit the same two wrong represented
calls and three masked calls.** All come from AMAR384 on October 31
at 09:46 UTC. The previous 42 calls give a median of .61416, below
the original within-file cutoff of .77338. Both natural errors recur
after masking (samples 847195 and 855559). The third masked error
is at sample 1830957. Only three distinct queries are implicated.

## Like-for-like coverage

| Files with history | Known / outside | Rule | Correct / calls | Wrong known | Outside | Accepted masks |
|---|---:|---|---:|---:|---:|---:|
| Four after first file | 254 / 81 | Timing | 192/213 | 4 | 17 | 29 |
| Same | 254 / 81 | Within-file half | 105/105 | 0 | 0 | 0 |
| Same | 254 / 81 | Earlier files | 125/127 | 2 | 0 | 3 |
| Three after first date | 230 / 81 | Timing | 181/202 | 4 | 17 | 24 |
| Same | 230 / 81 | Within-file half | 100/100 | 0 | 0 | 0 |
| Same | 230 / 81 | Earlier dates | 127/129 | 2 | 0 | 3 |

The earlier-file median adds 25 correct calls and loses five compared
with the half rule on the same files. The earlier-date median adds
27 and loses none. Neither comparison has a fixed call volume. Both
reject all 17 available outsider timing calls.

## Costs including no history

| UTC 2019 | Earlier files, hits/calls | Earlier dates, hits/calls | Within-file half |
|---|---:|---:|---:|
| Oct 30 | 3/3 | no history | 20/20 |
| Oct 31 | 67/69 | 72/74 | 45/45 |
| Nov 5 | 55/55 | 55/55 | 55/55 |
| All | 125/127 | 127/129 | 120/120 |

The timing gate initially refuses 66/286 represented, 98/122 outside
and 253/286 masked queries. No prior file costs 31 natural calls
including 24 hits, plus four masked calls. No prior date costs 42
including 35 hits, plus nine masks. Among the remaining timing calls,
the respective medians refuse another 86 and 73 natural calls and
26 and 21 masks. Relative to the full 286 represented queries the two
rules recover 43.7% and 44.4% versus 42.0% for the within-file half.

Pool earlier natural timing winners, one correlation per call, and
apply their median inclusively to natural and masked cases. No outcome
or masked score enters the cutoff. The five filename pairs are ordered
on both clocks. Each complete file lasts less than 540 seconds and the
next B file starts more than 540 seconds after the preceding A start.
The offline timing and automatic tracks are unchanged. Only two
subsequent dates have a previous date. Scores and errors were already
known from [lagbias](id-lagbias.md). These observations cannot establish
a deployment error rate or identify individual animals.

## Replay

Use Python 3.11 standard library with the [lagbias](id-lagbias.md#replay)
tables and [manifest](id-twoarrays.csv) together in experiments.
Original recordings via UNH and JASCO, [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).
The support script verifies input table hashes and the scorer replays
the frozen support file.

```bash
set -eo pipefail
python3 -IB experiments/id_weakquota.py experiments | cmp - experiments/id-weakquota-support.txt
python3 -IB experiments/id_weakquota_score.py experiments | cmp - experiments/id-weakquota-results.txt
git diff --exit-code -- experiments/id-weakquota-decisions.csv
```
