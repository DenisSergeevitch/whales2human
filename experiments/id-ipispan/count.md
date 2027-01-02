# Three fixed components exceed the pairwise span

The [independent disjoint-set replay](count-plan.md) verifies all 22 input hashes. Each graph has 150 components containing edges. No span equals either cutoff exactly.

| Graph | Edges | Components / edges at ≥0.100 ms | Components / edges at ≥0.200 ms |
|---|---:|---:|---:|
| Fixed | 365 | 3 / 8 | 0 / 0 |
| Original | 407 | 6 / 42 | 1 / 10 |
| Closest | 386 | 3 / 14 | 0 / 0 |
| Consistent under #3603 | 386 | 3 / 14 | 0 / 0 |

Two fixed violations occur in group 2023 and one in jordan2022. Omitting any single group leaves one to three violating components with two to eight edges. Adding edges cannot separate their endpoints. Edge counts include every link inside those components and do not estimate required deletions or biological errors.

Run `python -IB experiments/id-ipispan/count.py` from the repository root with the [#3603 inputs and credits](../recheck-company-identity-conflicts/results.md). [The script](count.py) preserves floating-point matching and uses printed decimal peaks for spans. [Group counts](count.txt) include columnwise omission extrema.
