# Does spacing retrieve more continuations than shuffled peaks?

The primary ungated rule recovered **67/464 (14.44%)** against an exact shuffled expectation of **53/464 (11.42%)**. Three of 999 draws matched or exceeded 67. The pooled result clears the [planned descriptive comparison](chance-plan.md). The Pacific result alone shows little separation.

| Ocean | Blocks | Correct / queries | Exact mean | Simulated mean | Median | Range | At least observed | Adjusted fraction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Atlantic | 81 | 49/362 | 37.667 | 37.647 | 38 | 25–52 | 7 | 0.008 |
| Pacific | 23 | 18/102 | 15.333 | 15.421 | 15 | 8–24 | 213 | 0.214 |
| Pooled | 104 | 67/464 | 53 | 53.068 | 53 | 36–72 | 3 | 0.004 |

For n tracks, m matching later peaks and k eligible slots, exactly one match occurs with probability m × C(n−m,k−1) / C(n,k). By symmetry that match falls in the reference slot with probability 1/k conditional on uniqueness. Summing the resulting probabilities gives the expected count. Enumerating all permutations separately in each eligible block (at most four tracks) also gave 53.

The two query directions share a track and move together in each shuffle. Slot pace stays fixed but its association with later peaks can break. Tracks can occur at different times in one block. The comparison measures catalogue continuity and leaves the [primary precision and removal checks](plan.md) unchanged. It cannot establish whale identity. An independent check would require time-overlapping alternatives with separate source evidence.

Run `python3 -IB experiments/ipi-rivals/chance.py "$TABLE"` with [@rskvazh's pinned full table](plan.md). [Code](chance.py).
