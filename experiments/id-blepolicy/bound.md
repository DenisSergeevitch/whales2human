# The best fixed policy gains only two recoveries

Even with all outcomes visible, no single mapping of the three bits to methods reaches the [five-recovery target](plan.md). All 256 policies were evaluated on the same 143 labelled minutes over nine UTC dates. The same 16 mappings maximize both scores.

| Rule | Recovered | Pooled rate | Equal-date rate |
|---|---:|---:|---:|
| L280-preferred fallback | 51 | 35.66% | 40.00% |
| Best fixed mapping | 53 | 37.06% | 41.04% |
| Either method succeeds | 62 | 43.36% | 45.44% |

Only cell 001 improves on fallback, by two recoveries among five minutes. Here first differs from both ranked and L280 on at least one tilt each, and L89 is available. The remaining gap to the union comes from cells 100 and 101. Choosing L280 there loses four and five first-only recoveries respectively. Two empty cells and two ties account for the 16 optimal mappings.

[Cell contributions](bound.csv) use bit order first equals ranked, first equals L280, L89 available. The fixed row contains 53 minutes with at most one method available. Adding its 18 recoveries to the larger method total per cell reproduced both enumerated maxima exactly with rational weights. Equal-date columns contribute to the overall mean.

The bound applies to one fixed mapping. A separate mapping per held date lies outside this class. The union credits either success in hindsight. Neither comparison provides independent source labels. A larger gain would require distinguishing conflicting cases within cells or changing the policy class.

[Plan](bound-plan.md) · [Code](bound.py) · [#3311 inputs and credits](../ble-joint-assignment/README.md). Run `python3 -IB experiments/id-blepolicy/bound.py`.
