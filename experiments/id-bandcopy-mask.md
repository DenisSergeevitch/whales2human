# Removing the matching direction leaves no eligible assignment

The [planned inventory](id-bandcopy-mask-plan.md) stopped before ranking. From the 101 unambiguous stays and switches in the [prior-only panel](id-bandcopy-history.md), removing every run within 0.300 ms of the query left 54 without a pair. In 35 cases at least one remaining direction was intermediate. Twelve queries across four fields retained two outside directions, using nine distinct ordered reference pairs. Only two of those queries had originally received an offer under either rule, both in 1705-264.

Both end rules produced the same exclusions. No skipping or replacement was allowed after freezing the two references.

| Panel | Outside queries | Distinct pairs | Missing | Quality below 1.2 | End disagreement | Eligible |
|---|---:|---:|---:|---:|---:|---:|
| Artificial removal | 12 | 9 | 0 | 10 | 2 | 0 |
| [Natural outside](id-bandcopy-recover.md) | 12 | 12 | 1 | 11 | 0 | 0 |

All artificial outside triples already had archived measurements. The two that reached end agreement failed even the common-centre criterion. No readable case remained for false assignment testing. Artificial removal uses the query label. Neither panel establishes rejection reliability or supplies independent animals or encounters.

[Counts by field](id-bandcopy-mask-counts.csv) · [Query exclusions](id-bandcopy-mask-queries.csv) · [Code](id_bandcopy_mask.py). Run `python3 -IB experiments/id_bandcopy_mask.py`. The script rechecks the previous gallery and verifies the masked selection by a reverse chronological scan.
