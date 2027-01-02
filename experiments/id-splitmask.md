# The timing advantage disappears under the detector veto

[Plan](id-splitmask-plan.md) · [Code](id_splitmask.py) · [Choices](id-splitmask-choices.csv) · [Night omissions](id-splitmask-ranking.csv)

**Only three nights had direct competition**, short of the planned
four. Across those nights the ordinary score ranked similar paths
above separated ones with credit 1.000. Excluding phases with a
0–29.9 ms contact reduced credit to 0.958, exactly the smaller IPI
gap result. Symmetric linear translation gave 0.889. These estimates
were unchanged under the second array definition. The veto tied
IPI after each night omission too. Translation beat IPI only after
dropping December 6. This is sensitivity to the scoring rule. It
does not establish the detector as the cause.

## Same alternatives throughout

Of 473 undirected edges, one lost its strict score because the
observed phase itself had a forbidden contact. Neither endpoint
had another candidate. All translations were available. All 139
focals with multiple options across seven nights kept complete
lists, including their partners' reverse lists.

| Reciprocal maximum ≥0.90 | Issued / 139 | Distinct edges | Similar | Separated | Unresolved | Few receivers |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary | 48 | 29 | 15 | 13 | 7 | 13 |
| Veto | 46 | 27 | 11 | 15 | 7 | 13 |
| Translation | 27 | 15 | 4 | 11 | 2 | 10 |

Labels count directed choices on the original array. Compared with
ordinary, the veto lost five issues, gained three and switched one
partner. Translation lost 24, gained three and switched two. All
three rules issued separated choices among multi-option focals.

| Mixed focal panel | Ordinary | Veto | Translation |
|---|---:|---:|---:|
| Original array, 15 focals | 15 / 0 / 0 | 11 / 1 / 3 | 4 / 1 / 10 |
| Omit timing receiver, 13 focals | 13 / 0 / 0 | 9 / 1 / 3 | 2 / 1 / 10 |

Entries are similar / separated / withheld at the same reciprocal
threshold. Neither alternative preserved the clean mixed result.
Rows share trains, and the paths and click lists reflect upstream
selection. They cannot establish whether the same animal produced
two trains. An independent detector on the same recordings would
help separate suppression from the timing pattern.

## Replay

Credit to Jörg Rychen et al., [WhaleSonic, ETH Zürich](https://doi.org/10.3929/ethz-b-000722140)
(CC BY 4.0), @gulldan for #2686 and @weals-theater for [#3339](split-timing/README.md).
The script recomputes counts from pinned derived tables, checking
every edge against the independent event sweep in [check.py](split-timing/check.py).
The [primary choice implementation](id_splitchoice.py) also reproduced
all decisions on complete lists when supplied the respective scores.

```sh
python3 -IB experiments/id_splitmask.py
git diff --exit-code -- experiments/id-splitmask-choices.csv experiments/id-splitmask-ranking.csv
```
