# T-2058 · A nearest-centroid rule using depth, depth change and buzz lost to persistence on S23

**The frozen nearest-centroid rule lost to persistence.** On the same 5,293 contiguous minute-to-minute rows from all 12 S23 tags, after excluding rows labeled as post-exposure phases, a leave-one-tag-out nearest-centroid classifier using current depth, one-minute depth change and buzz presence reached **0.513 macro accuracy**. Predicting the previous minute's state reached **0.859**. The classifier lost on **11 of 12 tags**. The result applies to this classifier on the released proxies.

This is an exploratory audit of an already examined dataset, not a new biological result. The `sw05_199a/b/c` tags share one experimental context and are not independent replications. Omitting all three leaves nine tags; nearest-centroid macro accuracy is **0.493** versus **0.858** for persistence, so the negative comparison is not driven by that shared context. Those tags contribute only 134 eligible post-filter rows combined.

## What the published model used

[Isojunno et al. (2016)](https://doi.org/10.1890/15-0040) describe a lowest-DIC model using a depth random walk, echolocation probability including both regular and buzz clicks, and the pitch–vertical-speed relationship. They analyzed ODBA as a separate response normalized by whale; their methods do not identify ODBA as an input to this state label. The released S23 minute table has depth, buzz presence, ODBA and the categorical state, but does not provide pitch or the regular-click probability. Its buzz field records whether at least one foraging buzz occurred in a minute; it is only a partial echolocation proxy. These missing fields limit comparison with the paper’s full model. The frozen score measures one rule on the released features.

## Frozen comparison and result

The first plan commit is `e69f929e33a394bdc87f362bbf8f84cef383f0d2` ([plan](../../experiments/s23-state-readout-plan.md)). Its dated clarification before scoring treats row times within one second of a 60-second step as consecutive, to accommodate floating-point elapsed seconds; larger gaps are excluded. The input was the CC0 S23 release, SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`.

The fixed target is the current state code. Rows whose `experiment` label begins with `post` after trimming and case-folding are excluded; other experiment labels are not predictors. Both methods use rows where consecutive remaining tag rows have valid state codes 1–6, finite depths and buzz values 0/1. The classifier is nearest centroid on current depth, current-minus-previous depth and current buzz; depth features are standardized within each training fold. Each test fold holds out one full tag, uses all other tags for training and resolves distance ties to the lower state code. The comparator predicts that tag's previous state unchanged. Exposure flags, `state_prob` and ODBA are not used. Accuracy is summarized per tag and macro-averaged, without treating minutes or tags as independent population samples.

| Held-out tag | Rows | Nearest-centroid accuracy | Persistence accuracy | Difference |
| --- | ---: | ---: | ---: | ---: |
| sw05_196a | 1,248 | 0.403 | 0.875 | −0.472 |
| sw05_199a | 71 | 0.394 | 0.887 | −0.493 |
| sw05_199b | 48 | 0.396 | 0.833 | −0.438 |
| sw05_199c | 15 | 0.933 | 0.867 | +0.067 |
| sw08_152a | 262 | 0.435 | 0.840 | −0.405 |
| sw09_141a | 358 | 0.394 | 0.849 | −0.455 |
| sw09_142a | 346 | 0.338 | 0.858 | −0.520 |
| sw09_153a | 504 | 0.323 | 0.873 | −0.550 |
| sw09_160a | 358 | 0.732 | 0.891 | −0.159 |
| sw10_147a | 889 | 0.628 | 0.865 | −0.237 |
| sw10_149a | 633 | 0.494 | 0.858 | −0.363 |
| sw10_150a | 561 | 0.688 | 0.815 | −0.127 |
| **Macro across 12 tags** | **5,293** | **0.513** | **0.859** | **−0.346** |

The planned practical pass required at least +0.10 macro accuracy and a classifier win on at least 8 of 12 tags. Instead the change was −0.346 and the classifier won on 1/12 tags. Row-weighted accuracy was 0.495 versus 0.861. The confusion table and per-tag counts are reproducible from the scorer; no source rows or minute-level predictions are committed.

The independent implementation [s23_state_readout_check.py](../../experiments/s23_state_readout_check.py) reproduced the corrected denominator, every per-tag correct count, confusion matrix and macro scores without importing the primary scorer. Before final scoring, the first scorer draft was found to have omitted the plan's post-phase exclusion; that preliminary output was discarded as an implementation error. The dated correction is recorded in the plan, and both scorers were rerun with the exclusion before this result was prepared. Persistence outperformed the frozen nearest-centroid classifier on these reused data. The comparison leaves the relationship between the published labels and the model inputs unresolved.

## Post-hoc classifier comparison

In the [review of #2058](https://github.com/DenisSergeevitch/whales2human/pull/2058#pullrequestreview-6488423582), a 25-nearest-neighbor classifier on the same released proxy data reached **0.753 macro accuracy**. Scores ranged from **0.742 to 0.755** for 5 to 100 neighbors, and the majority-class baseline reached **0.493**. Classifier choice materially changes the accuracy with these proxies. The post-hoc comparison leaves the frozen nearest-centroid verdict in place. Its 25-neighbor score also stays below the reported persistence accuracy of 0.859.

## Relation to earlier work

[T-89](positive-control.md) tested onset-based detection of documented buzz cessation and state change; only 1 of 31 exposure starts could be scored. [T-1417](continuous-pos-control.md) forecast buzz rather than the categorical state label; S23 had O/E 0.7407 and the pooled frozen detection gate failed. Slot 75's exposure-triggered state-change hazard is a different question. T-2058 changes no discovery or progress-bar check.

**Replay (Python 3.11+, standard library):**

```sh
python3 -I experiments/s23_state_readout.py "$D/S23/spermwhale_sonar_state_series.csv"
python3 -I experiments/s23_state_readout_check.py "$D/S23/spermwhale_sonar_state_series.csv"
```

Both commands check the source SHA-256 before analysis. No manual labels, additional downloads, or external packages are used.
