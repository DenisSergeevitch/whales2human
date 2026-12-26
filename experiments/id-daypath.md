# A change in track availability explains one of five removed false assignments

[Plan](id-daypath-plan.md) · [Code](id_daypath.py) · [Counts](id-daypath.csv)

On the [same two-seed histories](id-daytruth.md), updating with the
previous reference label removed five false assignments at 0.95 and
two at the calibrated threshold on the extra BLE dates. The prediction
that age limits explain most removals failed at both thresholds.

| Repeat panel | Removed by age check | Removed with both tracks eligible | Added | Persisted |
|---|---:|---:|---:|---:|
| Fixed 0.95 | 1 | 4 | 0 | 2 |
| Calibrated | 0 | 2 | 0 | 1 |

The columns describe changes within each policy on the same 137 marks
outside the initial tracks. Never add the rows together. A removal
with both tracks eligible means that neither score exceeded the
required gate under the corrected history. It cannot identify which
feature changed the decision. An age failure prevents an assignment
regardless of what its score might have been.

## Why did the total number of hits fall?

After seeing the lost hits, we applied the same accounting to seeded
marks. The two components have opposite signs on the extra BLE dates.

| Gate | Hits gained / lost when only one arm eligible | Both eligible | Net |
|---|---:|---:|---:|
| Fixed 0.95 | 26 / 247 | 359 / 295 | −157 |
| Calibrated | 18 / 190 | 328 / 239 | −83 |

When both histories allowed a decision, the corrected history gained
64 and 89 hits on balance. When only one allowed a decision it lost
221 and 172. A refreshed track may become too recent to use again.
These retrospective counts use the same test channel in the reference
and are sensitive to [date composition](id-daypair.md). They neither
establish who clicked nor show that relaxing the age limit would help.

## Replay

After generating the paired log outside the repository, run
`python3 -IB experiments/id_daypath.py ../inputs | cmp - experiments/id-daypath.csv`.
The script rebuilds both histories from the initial query and prior
choices. A separate local recount using previous track labels and a
rolling list of issued updates matched the age and score breakdowns.
