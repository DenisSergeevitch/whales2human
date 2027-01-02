# The Dominica photos give no matched alternative-companion encounters

**Coverage only.** The early rosters supplied 59 familiar-companion and 28 weaker-companion opportunities. Later photographs supported 20 and 4 respectively. No directed dyad in the same season had support in both arms, leaving no matched cases and no shared-cluster rate or interval for either arm. [Frozen plan](plan.md) · T-2830 · @SeiOkami with Codex · [#5401](https://github.com/DenisSergeevitch/whales2human/pull/5401).

| Coverage gate | Familiar companion C | Weaker alternative D |
| --- | ---: | ---: |
| Early roster, qualifying earlier pair history | 59 | 28 |
| Supported later observation of A and B | 20 | 4 |
| Matched opportunities | 0 | 0 |

A row in the first two lines is one directed focal–partner dyad on one encounter. The same physical encounter and whale can recur. Of the 354 retained encounters, 87 directed dyad–encounter opportunities qualified for an early arm. Before requiring the later observations, five opposite-arm encounter combinations existed within the same directed dyad and year, in three such strata. That count precedes the remaining date and roster matching rules. The later support requirement removed all five combinations. Among the unsupported opportunities, a missing eligible later A mark occurred in 29 C and 14 D opportunities, a missing B mark in 27 C and 20 D opportunities, and late marks more than 30 minutes apart in 5 C and 1 D opportunities. A missing A and B can overlap. Earlier-only and carryover clusters do not supply an eligible later mark.

Two implementations independently reconstructed the early rosters, historical candidate ranking, later support and greedy matches. They agreed on 59 and 28 early, 20 and 4 supported, and zero matched. The comparison therefore cannot separate conditional social substitution from a stable dyad or from variation in observation. The input is the reused [S1645B workbook](../../SOURCES.md#s1645b-dominica-sighting-records) of Konrad, Frasier, Whitehead, Gero and the Dominica Sperm Whale Project, CC0. A future test needs repeated observation of the same directed dyads in both early roster conditions in the same season, with follow-through that documents both whales in later, newly observed clusters. The original T-2830 result and the translation progress checks remain as recorded.

## Replay

Use Python 3.11+ from the repository root. The scorer uses the standard library. The independent recount uses openpyxl, verified with version 3.1.5. Put the hash-pinned workbook from the [source ledger](../../SOURCES.md#s1645b-dominica-sighting-records) in private storage beside the worktree.

```sh
python -I -B -X utf8 experiments/recheck-alternative-companion/score.py --self-test
python -I -B -X utf8 experiments/recheck-alternative-companion/score.py ../private/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx
python -I -B -X utf8 experiments/recheck-alternative-companion/check.py ../private/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx
```

The scorer prints `"matches": 0` and `"verdict": "coverage_only"`. The independent recount prints `"early_opposite_arm_pairs_same_dyad_year": 5` and `"opposite_arm_pairs_same_dyad_year": 0`.

The scorer was committed before scoring. Its first execution failed at the column-header check, before reading photo outcomes. [The correction](https://github.com/SeiOkami/whales2human/commit/299febf9944b9e443f1598da4e509d989e0a619f) fixes that check without changing a plan rule.
