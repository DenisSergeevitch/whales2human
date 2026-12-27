# Replaying the surface echo bound

[Plan before scoring](https://github.com/ormeilu/whales2human/blob/1582d0175122e6250016103fbd5942b360689df6/experiments/w03-surface/plan.md) ·
[Result and interpretation](../../discoveries/paired-starts.md#could-surface-echoes-hide-the-first-gap)

Copy the two inputs outside the worktree, preserving these relative paths.
The [plan](plan.md#fixed-sample) gives the checked SHA-256 values.

- `S01/sperm-whale-dialogues.csv` from [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues),
  [pinned table](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv).
  Shane Gero and the Dominica Sperm Whale Project collected and annotated the calls.
  The [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0.
- `S06/sw15_085aprh10.mat` from [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture),
  [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0,
  [pressure file](https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/20d25476-9dbb-46b5-bffc-28552848707f/file_downloaded).

Tested with Python 3.14.6, SciPy 1.18.1 and z3-solver 5.5.0.0.
Run from the repository root with those packages installed.

```sh
python -I experiments/w03-surface/score.py /path/to/inputs --check
```

Expect 2/2 pairs and exact checks passed. The fixed and free minima in ms
are 44.651600 and 0 for 1784/1785, 111.491600 and 57 for 1917/1918.
The same minima hold when retaining only the long first interval of A
and the 1 ms ordering floor. Each witness lists the ranks of the five
marks assigned to A then the five assigned to B, and fitted direct times
relative to the earliest nominal mark. Optimal witnesses need not be unique.

## Verification

The linear program reuses the [#1355 reader and shape inequalities](../w03_delayed_pick.py).
For any D the assignment windows for successive marks have increasing lower
and upper bounds. If the assigned direct times cross, exchanging their
marks keeps both within bounds. Repeat until sorted. This justifies trying
252 partitions instead of all permutations. For fixed labels sort only
within each label. Each partition fits at some sufficiently large D because
both admissible series can move arbitrarily early.

A second implementation reads the source fields with decimal arithmetic,
uses absolute times and tests the split rules with exact rational constraints.
It asks whether at least k direct times are at or below upper endpoint k
and at least 11−k are at or above lower endpoint k (6−k for one series).
This tests all ranks without selecting a partition. Z3 agreed at zero,
both pressure limits and a millionth of a millisecond to either side of
each positive minimum. At zero the lower check follows from D ≥ 0.

A separate manual check after scoring rebuilt the windows by taking each
10 Hz sample less than 0.1 s outside either padded endpoint or inside.
This selects the same samples as rounding the edges outward. The table
gives inclusive zero-based indices, maximum raw p and the ceiling after
adding the planned depth and motion allowances.

| Rows | Primary samples | Max m | Limit ms | Wider samples | Max m | Limit ms |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| 1784/1785 | 94072–94103 | 6.688565 | 13.456340 | 94032–94143 | 6.981656 | 24.974523 |
| 1917/1918 | 206205–206235 | 9.369039 | 17.179221 | 206165–206275 | 10.607431 | 30.010321 |

All samples lie inside the [attachment interval](../behaviour-labels/deployments.csv)
and clear the [known pressure faults](../pressure-faults/README.md).
The receiver depth constrains the path even if neither caller wore the
tag. Pressure is retrospective here. There is no decision made with
future clicks or depths and then scored as a live forecast.
