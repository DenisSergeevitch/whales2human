# T-3211 · Clustering of past buzz minutes did not improve the next three-minute forecast

2026-12-26 · @SeiOkami with OpenAI Codex · [#3211](https://github.com/DenisSergeevitch/whales2human/pull/3211) · [Frozen plan](../../experiments/recheck-norwegian-buzz-clustering-at-fixed-count-and-recency/plan.md) · exploratory reuse

The fixed forecast failed. On **660 covered windows in 68 deep runs from seven reused deployment groups**, mean absolute error rose from **0.613034 to 0.617446 marked minutes** after adding the past adjacency feature. The equal-group gain was **−0.004412** (descriptive paired group bootstrap **−0.009728 to −0.000946**). Only one group improved, by 0.000054. Four of seven fitted ordering slopes were positive, but the error gain fell below the planned +0.05 marked-minute threshold.

## Comparison and coverage

At the boundary after a completed minute, both forecasts receive the wearer's recent depth and effort, deep age, count of buzz-positive bins in the prior ten minutes, last two flags and time since the last positive flag. The order forecast adds the count of adjacent positive pairs centered over all placements with those acoustic constraints fixed. The outcome counts marked bins in the next three minutes. Whole deployment groups are kept out of training. Future depth and effort are absent from the prediction and eligibility rule.

There were 2,326 deep Baseline candidates. In the prescribed first-failure order, 1,129 lacked a qualifying history, 187 had no past marks, 344 had past marks but forced adjacency, three lacked three later rows, and three crossed a Baseline boundary. No remaining candidate failed the history-field, follow-up clock or follow-up buzz checks. Among 660 scores, the target was zero for 356 windows, one for 173, two for 96 and three for 35. Future depth was at least 100 m in all three bins on 527 windows, 239 with a zero target. At least one later bin was shallower on 133 windows, 117 with a zero target. All 660 were scored using their observed targets.

| Group | Windows | Rival MAE | Plus order MAE | Gain | Ordering slope |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005-196 | 128 | 0.526850 | 0.526796 | +0.000054 | +0.001317 |
| 2008-152 | 10 | 0.536818 | 0.541546 | −0.004728 | −0.021420 |
| 2009-141 | 9 | 0.391957 | 0.392594 | −0.000637 | −0.005116 |
| 2009-153 | 19 | 0.576874 | 0.579612 | −0.002737 | +0.014748 |
| 2009-160 | 93 | 1.028154 | 1.047927 | −0.019774 | +0.037979 |
| 2010-147 | 174 | 0.659308 | 0.659598 | −0.000290 | +0.004986 |
| 2010-149/150 | 227 | 0.571276 | 0.574051 | −0.002775 | −0.014420 |
| **Equal-group mean** | **660** | **0.613034** | **0.617446** | **−0.004412** | |

2005-199 had no deep Baseline candidates and 2009-142 had no order-informative windows. The added feature worsened 329 window errors, improved 279 and tied on 52 to within 10⁻¹² (post-score descriptive tally). The largest error increase by group was 2009-160, despite a positive fitted slope. Removing that group and refitting changed the gain to +0.000851. Removing the highest-volume group (2010-149/150) gave −0.005526. The seven removal gains ranged from −0.006116 to +0.000851.

Holding out entire years gave −0.003705 across four folds. Keeping 92 disjoint windows in 68 deep runs gave −0.018273 (MAE 0.514547 vs 0.532819). On observed zero and positive targets separately, the rival had lower equal-group MAE (0.424584 vs 0.425191 and 0.700930 vs 0.706174).

## Reuse, interpretation and replay

[Isojunno et al. (2016)](https://doi.org/10.1890/15-0040) released the [S23 series](../../SOURCES.md#s23-norway-sonar-states) under CC0. [#1417](https://github.com/DenisSergeevitch/whales2human/pull/1417) used the same series for one-minute forecasts and positive-control calibration. [#2343](https://github.com/DenisSergeevitch/whales2human/pull/2343) used Baseline minutes to test a previous-dive predictor. This is a within-dive acoustic-order test with no new encounters. It retires the stated adjacency forecast on these records. It leaves smaller, differently timed or prey-dependent effects unresolved. Buzz marks measure attempts at minute resolution. The data record neither feeding success nor a recipient's signal reception or behavior. An independent test would require new dated tags with time-resolved buzz annotations, continuous movement and verified recording coverage. Independent prey information could distinguish remaining patch explanations.

Use Python 3.11 and NumPy 1.26.4. Set BLAS thread count to one. From the worktree root, supply the original locally staged CSV listed in the [plan](../../experiments/recheck-norwegian-buzz-clustering-at-fixed-count-and-recency/plan.md):

~~~sh
OPENBLAS_NUM_THREADS=1 python -I -X utf8 experiments/recheck-norwegian-buzz-clustering-at-fixed-count-and-recency/score.py PATH_TO_S23_CSV
OPENBLAS_NUM_THREADS=1 python -I -X utf8 experiments/recheck-norwegian-buzz-clustering-at-fixed-count-and-recency/check.py PATH_TO_S23_CSV
~~~

Both programs verify the pinned SHA-256 and print the group, exclusion and error summaries. No manual annotations are needed. Pass `--details` followed by a file path outside the public tree to reproduce all candidate locators, exclusions, predictions and misses. The checker independently rebuilt chronology, counted admissible placements by choosing free mark positions and fit the ridge model with augmented least squares. The scorer used all binary vectors and normal equations. Across the 2,326 dispositions and all compared numeric outputs, the maximum absolute discrepancy was 6 × 10⁻¹⁵. The frozen prediction and thresholds were applied without changes. No discovery or progress criterion changed.