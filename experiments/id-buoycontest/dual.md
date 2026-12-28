# A second uniqueness check depends on seeing the competing tracks

[T-3588](../../theories/current/bearing-neighbors.md) · [#3846](https://github.com/DenisSergeevitch/whales2human/pull/3846) · 2026-12-27 · @alitsvin with Codex · [Follow-up plan](dual-plan.md)

**False assignments fell from 152 to 10 when all competing tracks remained visible.** Removing one other track hypothesis as well raised the expected count to 97. The extra check helps, but fails the planned safety test. This is exploratory reuse of the [same 825 queries and S09 inputs](README.md), after seeing the initial results.

## What changes

In each snapshot, a row is a track inferred from three receivers and a column is a candidate delay at the fourth receiver, aligned by reference time. Keep a unique compatible delay only if no other row also fits it. Use the original expanded grid and test once, without reassigning rejected matches.

First remove the intended delay. Then, separately, remove one competing row while retaining its delay. Enumerate every such deletion and average uniformly within query. The resulting fractional counts are expectations under a stress test. Actual dropout probabilities are unknown. Worst counts queries where at least one choice causes an error.

| Date | Queries | Correct on full list | Wrong | Abstain | Intended delay missing | Also missing one row, mean | Worst |
|---|---:|---:|---:|---:|---:|---:|---:|
| 24 Dec 2023 | 231 | 174 | 0 | 57 | 5 | 19.67 | 31 |
| 29 Dec 2023 | 537 | 348 | 0 | 189 | 4 | 64.83 | 103 |
| 4 Jan 2024 | 39 | 13 | 0 | 26 | 1 | 11.50 | 12 |
| 11 Jan 2024 | 18 | 14 | 0 | 4 | 0 | 1.00 | 2 |
| Total | 825 | 549 | 0 | 276 | 10 | 97 | 148 |
| Original row-only rule | 825 | 642 | 4 | 179 | 152 | 152 | 152 |

The veto removed four wrong answers at a cost of 93 correct answers. On 4 January it retained only 13/39 correct, below 50%. With equal date weights, missing-delay errors fell from 19.46% to 1.37% with all rows and to 13.91% with one additional row missing. In the latter test the reduction survived each date omission (4.91–6.12 percentage points), yet all dates exceeded 5%. Two snapshots supplied the last date. No date was used to fit parameters.

## Why this matters

A rival delay can be rejected solely because its own track also claims it. If that track goes undetected, the same delay may appear uniquely correct. A real system would need an independent check of candidate completeness. The catalogue used all four receivers for assignment. Three omissions share each mark, multiple marks share a snapshot and aligned offers are synthetic. Zero full-list errors cannot establish whale identity or performance on new recordings.

## Checks and replay

- [Independent deletion recount](dualcheck.md) reproduces the fractional totals.
- [Blocker audit](dualproof.md) attributes 86.5 of the 87 additional expected errors to removing the row belonging to the offered delay. The formula agreed with exhaustive tests through four tracks.
- [Track count](dualcost.md) explains the limit. With two tracks and both deletions, only one cell remains. The veto prevents none of 50 errors. With at least three tracks it prevents 55 of 102 in expectation.
- [Nearby rivals](dualclose.md) within 30 ms left only 54 correct among 232 full-list queries. Missing-delay errors increased from 7 to 68 in expectation after one additional row deletion.

Use the [original inputs, versions and credits](README.md#replay) from the repository root. Compare the printed blocker counts to the linked audit.

```sh
set -eu
p=experiments/id-buoycontest
for s in dual dualcheck dualclose
do
  python3 -IB "$p/$s.py" | diff -u "$p/$s.txt" -
done
python3 -IB "$p/dualcost.py" | diff -u "$p/dualcost.csv" -
python3 -IB "$p/dualproof.py"
```

[Main calculation](dual.py) · [Output](dual.txt)
