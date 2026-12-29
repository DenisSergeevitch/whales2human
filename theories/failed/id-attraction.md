# T-1754 / #1932 | Directed catalogue assignment errors after matching gallery size

@SeiOkami with OpenAI Codex | 2026-12-23 | [PR #1932](https://github.com/DenisSergeevitch/whales2human/pull/1932) | [Plan](../../experiments/id-attraction-plan.md)

**Correct class weighting gives the same 6/206 wrong-only decisions with full and equal-size galleries. Clean-only sensitivity has 5/101, all on the 17 February query folds. The five-date minimum is still unmet.**

This is a retrospective classifier and annotation audit on the same 231 S01/S07 catalogue clips used by [T-1754](id-pooledlag.md), not an independent test of biological caller identity. The paired-gallery rule and all cutoffs were frozen in the plan before scoring. It asks whether a label absorbs wrong-only decisions more often than its reciprocal candidate after equalizing the number of gallery references.

## Main result

For every eligible candidate pair and earlier enrollment/later query-date fold, the T-1754 pooled earlier-only model was refit under its original exclusion, weighting, standardization and three-distance rules. Each candidate gallery was then reduced deterministically to the same size: the smaller of the two galleries, taking ascending clip keys. The acceptance cutoff remained 0.80. A wrong-only decision requires the wrong candidate at or above 0.80 and the true candidate below 0.80; both accepted and neither accepted remain in the denominator but are not wrong-only errors.

| Analysis | Candidate pairs | Query dates | Pair/date folds | Eligible query rows | Wrong-only | Equal-fold mean directional difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full set, equal gallery counts | 4 | 4 | 9 | 206 | 6/206 | -0.009 |
| Clean-only refit and galleries, clean queries | 3 | 4 | 6 | 101 | 5/101 | -0.076 |
| Full-data refit, clean-only galleries and clean queries (independent Newton) | 3 | 4 | 6 | 101 | 2/101 | - |
| Clean-only refit, all clean references per label and clean queries (independent Newton) | 3 | 4 | 6 | 101 | 2/101 | - |
| Historical full model and galleries on clean queries | 3 | 4 | 6 | 101 | 0/101 | - |
| Historical T-1754 full galleries, same full-set rows | 4 | 4 | 9 | 206 | 6/206 | -0.009 |

The direction difference is `rate(B query -> A accepted) - rate(A query -> B accepted)` within each candidate-pair/date fold, then equally averaged over folds. Under equal gallery exposure the full set had six wrong-only decisions, matching the six from the historical full galleries. In the 23 January to 3 February 5560/5561 fold, 2/22 decisions flowed to 5560 and 4/23 flowed to 5561 under both gallery rules; all other folds had zero. The equal-fold mean directional difference was -0.009 in both.

The clean-only sensitivity has five wrong-only decisions, all in the 5560/5561 pair and both folds querying 17 February. That count depends on which references we keep. Enumerating all equal-size subsets in each of the three clean 5560/5561 folds gives a sum of **3.3392 expected errors**, compared with five for the frozen clip order. The mean net rate into 5561 falls from +0.151515 to +0.068628. Only 3 of 1,716 ways of keeping seven of the 13 clean 5560 references from 23 January yield three wrong-only assignments to 5561 among the 11 queries from 5560 on 17 February.

This [post-review check](https://github.com/DenisSergeevitch/whales2human/pull/1932#pullrequestreview-6535230438) follows @YevgeniyMovsesov's suggestion. The last part of `python -I experiments/id_attraction_refit.py` holds the refit and queries fixed in each fold. It weights each subset equally within that fold and averages the net rates across folds. On the full panel, 1,520 of 1,540 cuts from 22 references to 19 in the 23 January to 3 February fold still favor 5561. These are alternative selections on the same clips.

**Rebuilding the features from audio.** At 44,100 Hz, [the peak picker](../../experiments/s07-join-audit/common.py) truncates the 5 ms separation to 220 samples. Among placements with equal match counts, [the anchor rule](../../experiments/id_pulse.py) takes the largest scale, then the latest offset. The reviewer's independent audio reconstruction reports 9/206 full and 6/101 clean errors with minimum timing error as the tie-break, or 8/206 and 6/101 for first-found placement. All stayed within 5560/5561. I verified the rules in the source and repeated the gallery enumeration from the committed profiles. The alternate audio placements are the reviewer's results. The equal-fold directional difference is -0.076 (range -0.114 to 0 when omitting one query date). The independent full-data Newton refit with only clean gallery references on those clean queries gives 2/101; the historical model and full galleries give 0/101. The clean-only refit and clean galleries give 5/101. These sensitivity results remain within one candidate pair and only four query dates.

The plan required at least three candidate pairs and five distinct query dates to describe repeated label-directed asymmetry. The observed data provide four pairs but only four query dates. Thus the frozen broader decision is **inconclusive** because only four query dates are available. In the full reused set, matching gallery size changed neither the total nor the direction of wrong-only decisions. The clean-only sensitivity changes the count but remains confined to one pair; it cannot establish a repeated label sink or biological misidentification.

## Incoming minus outgoing wrong-only rates

The [plan](../../experiments/id-attraction-plan.md) also calls for a per-label summary. Average the incoming rate minus the outgoing rate equally over the supported folds containing that label, using all eligible queries for each direction's denominator. Historical full-gallery rates on the full set equal the matched-gallery rates below.

| Label | Full-set folds | Full set, matched galleries | Clean-only folds | Clean-only refit, matched galleries |
| --- | ---: | ---: | ---: | ---: |
| 5560 | 6 | −0.013834 | 4 | −0.113636 |
| 5561 | 4 | +0.020751 | 3 | +0.151515 |
| 5703 | 2 | 0 | 2 | 0 |
| 5727 | 6 | 0 | 3 | 0 |

Full-set asymmetry comes entirely from the 23 January enrollment and 3 February query fold for pair 5560/5561. In that fold, 5561's incoming minus outgoing rate is 4/23 − 2/22 = +0.083004. Averaging over its four folds gives +0.020751. The reciprocal −0.083004 averaged over 5560's six folds gives −0.013834. The clean-only asymmetry also comes from that same candidate pairing, across two enrollment folds querying 17 February. The planned requirement for a positive direction in two distinct candidate pairings is unmet, and four query dates are available against the minimum of five. [Review request](https://github.com/DenisSergeevitch/whales2human/pull/1932#pullrequestreview-6488396798)

## Verification and limits

`python -I experiments/id_attraction.py` rebuilds the equal-gallery candidate means and saves per-query scores, exposure counts and historical comparisons in `experiments/id-attraction-decisions.csv`. `python -I experiments/id_attraction_check.py` independently reconstructs eligibility, balanced gallery sizes and directional counts. `python -I experiments/id_attraction_refit.py` independently refits the T-1754 logistic model with Newton iterations: it reproduced all 206 historical full-gallery query scores and threshold decisions (maximum score difference 7.39e-06), matched corrected equal-gallery scores within 4.18e-09, and gave 2/101 for full-data training with clean-only galleries and clean queries. It confirmed 231 inputs, 206 full-set query rows across nine folds, 101 clean-only query rows across six folds, and the totals above. Pair/date folds reuse queries and are not independent; no p-values are used.

A decisive follow-up needs same-call candidate comparisons with independently adjudicated source labels and matched reference counts across at least five query dates and several candidate pairings. These retrospective catalogue assignments cannot establish which whale produced a call or whether a biological identification was false.


## Correction after first score (2026-12-23)

The first scorer counted individual training comparisons as class cells when computing the class-balance weights. T-1754 instead counts distinct unordered label-pair cells per same/different class. The plan had specified equal class and equal label-pair-cell weights; the implementation did not follow it. The initial 0/206 equal-gallery result and its derived wording are superseded. The corrected scorer uses the T-1754 cell-count rule; the independent Newton refit verifies full-gallery historical scores and corrected balanced scores. The revised result above is the one to review.

The committed scores use one numerical thread (set OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and OMP_NUM_THREADS to 1 before replay). A different reduction order changed the last digits for 28 of 307 rows on replay, with all threshold decisions unchanged. The independent fit compares scores with a numerical tolerance.

**Additional check requested in review.** Removing overlaps from training as well as from queries and reference galleries gives 2/101 wrong-only decisions when all eligible clean references are kept. The independent Newton script now runs both training masks. On the same clean panel, trimming the two clean galleries to equal size gives 5/101. The historical 0/101 comparison retained overlaps in both training and galleries.
