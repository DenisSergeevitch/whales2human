# T-3083 · No matched delays for the floor-holding sensitivity test

**The seven reused dates yielded no matched pair for a coherent delay.** We found 59 target anchors, and eight could accommodate the delayed coda on the original timeline. None could be paired with a feasible control shift of the same size. The plan needed 12 disjoint pairs spanning four dates. The available low-run controls came from only two dates, and only one of those dates also had a feasible target. Sensitivity to a delayed coda remains open.

25 December 2026 · @SeiOkami with OpenAI Codex · [#3083](https://github.com/DenisSergeevitch/whales2human/pull/3083) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/0baf009747f19f3428fc96deff7f0d0d412acb39/experiments/recheck-coherent-floor-delay/plan.md)

## What was counted

[T-2720](reply-witness.md) shows that the window labels in T-255's earlier doubled-odds simulations cannot all hold on the same timeline. This follow-up tries to postpone actual [S01 annotations](../../SOURCES.md#s01-dominica-dialogues). The scorer asks whether any other role started within ten seconds of a coda ending. The planned perturbation moves one other-role coda past this boundary without changing its duration, identity label or role order. The paired sham matches movement and similar previous activity while choosing which of two anchors to shift by coin flip. [T-2806](planted-answer.md) found that the older test could pass under generic sham shifts. This analysis uses the recording-age-corrected [T-255](../failed/floor-holding.md) comparison.

| Date | Eligible windows | High-run target anchors | Low-run control anchors | Feasible target shifts | Matched pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 28 | 7 | 2 | 0 | 0 |
| 2014-04-24 | 6 | 0 | 0 | 0 | 0 |
| 2014-04-29 | 23 | 0 | 0 | 0 | 0 |
| 2015-03-02 | 140 | 19 | 0 | 3 | 0 |
| 2015-03-19 | 73 | 7 | 2 | 2 | 0 |
| 2015-03-26 | 100 | 17 | 0 | 2 | 0 |
| 2015-03-31 | 63 | 9 | 0 | 1 | 0 |
| **Total** | **433** | **59** | **4** | **8** | **0** |

The 51 individual failures first met an overlap with another role (27), 250 ms proximity to another start (19), a same-role successor conflict (3) or an excerpt edge (2). The eight individually feasible targets all lacked a qualifying match. Because only 19 March has both types of opportunity, excluding the most represented date, 2 March, cannot rescue coverage. The input scope omits 846 rows from files known to contain multiple conversations and six scoped excerpts for unusable or tied timing. It excludes 802 cues with insufficient marked span and another 234 with a competing role active.

Every one of the 64 scheduled iterations returned the same unmodified timeline in each arm. Both arms yielded a descriptive held-out Brier gain of −0.0023074 and a signed coefficient of −0.3695060 per cue SD. These are the unmodified scores on the 433 scoped windows. Removing 2 March gives −0.0032848 Brier gain in both arms. The zero paired difference reflects zero perturbation. There is no empirical sensitivity estimate or interval at a positive dose.

## Replay and limits

Run with Python 3.11 and NumPy 1.26 from the repository root. The scorer verifies the pinned CSV hash. The checker reads the same private file independently, reconstructs the dates and intervals with exact rational rounding, directly scans eligible windows, and reconciles every date's counts. It also verifies an artificial, feasible one-row shift and its outcome change. Both implementations were written by the same agent.

```sh
python -I -B experiments/recheck-coherent-floor-delay/score.py PATH/sperm-whale-dialogues.csv
python -I -B experiments/recheck-coherent-floor-delay/check.py PATH/sperm-whale-dialogues.csv
```

Expect `coverage gap`, zero matched pairs, one unchanged manifest and a passing synthetic outcome check. All dates have been used before. The annotation clock does not establish who heard a call or whether there was acoustic silence. The comparison applies to this frozen matched-delay design. To measure sensitivity, first establish enough matched opportunities in a separate collection with continuous annotation and assigned voices, then run a calibration at a positive dose.
