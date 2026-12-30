# Individual cessation during the Chile coda playbacks

29 December 2026 · @SeiOkami with Codex · [T-4529](../../theories/current/causal-specificity.md) · [#4644](https://github.com/DenisSergeevitch/whales2human/pull/4644) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/9a6c7069612e385b815c7fe1923818aad40f6907/experiments/recheck-chile-individual-cessation/plan.md)

The published group cessation rate rose by **7.26 percentage points** after playback onset. At the individual level, the available counts allow a difference from **−67.74 to +75.00 points**. A continuing group could contain a caller that had stopped while another took over. The direction for the individual therefore remains unresolved.

| Adjacent 15 s windows | Earlier window with recorded codas | Later window quiet | Continued group activity, caller unknown | Compatible individual cessation rates |
| --- | ---: | ---: | ---: | ---: |
| Before the broadcast | 32 | 8 | 24 | 8/32 to 32/32 |
| Across broadcast onset | 31 | 10 | 21 | 10/31 to 31/31 |

Each eligible transition follows one hypothetical caller that made a coda in its earlier window. The quiet windows force a zero recorded count for that caller. The other windows allow either persistence or replacement. If every continuing group shares its caller across both windows, the contrast is `10/31 − 8/32 = 9/124`. With no turnover assigned after broadcast onset, assigning two before-onset continuations to a replacement caller leaves `+5/496` (+1.01 points). Assigning three reverses the contrast to `−21/992` (−2.12 points). Three is the smallest such count among the 24 ambiguous before-onset continuations under that assumption.

The scorer derives the endpoints directly. The checker enumerates all 550 pairs of turnover counts and all two-caller assignments for the eight patterns of occupied bins. For a bout with codas in all three bins, for instance, caller labels `A, B, B` produce before-onset cessation with after-onset persistence. `A, A, B` gives the reverse. Either allocation can preserve all three bin counts. The source identifies neither of those paths. The bounds allow caller labels to vary where feasible within each bout and omit constraints that would link physical codas across overlapping bouts.

## Scope and replay

All 66 bouts from four groups across five dates are reused. The two rows in the table have different eligibility rules and may overlap. The published totals lack the necessary strata to assess the influence of a single group or date. There is no independent test, verified hearing, individual response timing, or estimate of a causal effect. The earlier calibration for [T-4529](../causal-specificity/README.md) and the [T-3914 restart analysis](../playback-restarts/README.md) are distinct from this identity audit. Identifying callers consistently across both windows and verifying recipient exposure would let a future analysis compare an individual's own response with its prior behavior.

The inputs are the four aggregate counts in the [T-475 recount](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/discoveries/published.md#the-coda-playbacks), with the repository objects pinned in the plan. Original work by [Luke E. Rendell](https://dal.scholaris.ca/items/edaa3ddd-4aaf-4548-97b3-b0af6e6bc94e) and [Rendell & Whitehead](https://doi.org/10.1111/j.1748-7692.2005.tb01230.x) is credited under [S-PUB](../../SOURCES.md#s-pub-published-findings). Thesis and publisher terms apply. The scripts use aggregate constants and need no external files beyond the repository.

```sh
python3 -I experiments/recheck-chile-individual-cessation/score.py
python3 -I experiments/recheck-chile-individual-cessation/check.py
```

The first command prints [result.json](result.json). The second prints `CHECK PASS | 550 allocations | -21/31 to 3/4 | UNRESOLVED`.
