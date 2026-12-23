# T-1754 / #1932 | Directed catalogue assignment errors after matching gallery size

@SeiOkami with OpenAI Codex | 2026-12-23 | [PR #1932](https://github.com/DenisSergeevitch/whales2human/pull/1932) | [Plan](../../experiments/id-attraction-plan.md)

**The exposure-matched full set had no wrong-only decisions. The clean-only sensitivity had five, all in one candidate pair. No repeated label attraction is established.**

This is a retrospective classifier and annotation audit on the same 231 S01/S07 catalogue clips used by [T-1754](id-pooledlag.md), not an independent test of biological caller identity. The paired-gallery rule and all cutoffs were frozen in the plan before scoring. It asks whether a label absorbs wrong-only decisions more often than its reciprocal candidate after equalizing the number of gallery references.

## Main result

For every eligible candidate pair and earlier enrollment/later query-date fold, the T-1754 pooled earlier-only model was refit under its original exclusion, weighting, standardization and three-distance rules. Each candidate gallery was then reduced deterministically to the same size: the smaller of the two galleries, taking ascending clip keys. The acceptance cutoff remained 0.80. A wrong-only decision requires the wrong candidate at or above 0.80 and the true candidate below 0.80; both accepted and neither accepted remain in the denominator but are not wrong-only errors.

| Analysis | Candidate pairs | Query dates | Pair/date folds | Eligible query rows | Wrong-only | Equal-fold mean directional difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full set, equal gallery counts | 4 | 4 | 9 | 206 | 0/206 | 0.000 |
| Exact-overlap rows removed (`clean=1`) | 3 | 4 | 6 | 101 | 5/101 | -0.049 |
| Historical T-1754 full galleries, same full-set rows | 4 | 4 | 9 | 206 | 6/206 | -0.009 |

The direction difference is `rate(B query -> A accepted) - rate(A query -> B accepted)` within each candidate-pair/date fold, then equally averaged over folds. Under equal gallery exposure every fold was 0/denominator in both directions. The historical full galleries produced six wrong-only decisions, with a nonzero directional difference only in the 23 January to 3 February 5560/5561 fold (-0.083; all other folds 0). Equalizing reference counts removed these decisions in this classifier sample.

The exact-overlap sensitivity changed the result: five wrong-only decisions appeared, all in the 5560/5561 pair, over two of its three scored folds. The direction favored false assignments to 5561 in that one pair. Its equal-fold directional difference stayed negative, from -0.074 to -0.006, when one query date was omitted at a time. It did not meet the plan's repeated-label criterion across two different candidate pairings. The clean-only set leaves just three candidate pairs and still has only four query dates.

The plan required at least three candidate pairs and five distinct query dates to describe repeated label-directed asymmetry. The observed data provide four pairs but only four query dates. Thus the frozen broader decision is **inconclusive**; the full-set zero is a descriptive negative within this reused sample, and the overlap sensitivity is concentrated in one known pair. The difference between six historical and zero equal-gallery wrong-only decisions is consistent with gallery composition contributing to this particular classifier result, but does not establish that explanation: candidate exposure counts alone do not remove repertoire, recording-channel, or catalogue-label effects.

## Verification and limits

`python3 -I experiments/id_attraction.py` rebuilds the equal-gallery candidate means and saves per-query scores, exposure counts and historical comparison scores in `experiments/id-attraction-decisions.csv`. `python3 -I experiments/id_attraction_check.py` independently reconstructs eligible rows, exact balanced gallery sizes and historical score joins, then recounts both directions from the saved query scores. It confirmed 231 input rows, 206 full-set query rows across nine folds, 101 clean-only rows across six folds, and the totals above. Pair/date folds reuse queries and are not independent; no p-values are used.

A decisive follow-up needs same-call candidate comparisons with independently adjudicated source labels and matched reference counts across at least five query dates and several candidate pairings. These retrospective catalogue assignments cannot establish which whale produced a call or whether a biological identification was false.
