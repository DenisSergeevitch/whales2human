# Reciprocal timing leaves the direction unresolved on 1 April

[T-297](../../theories/current/pair-range.md) · [#3004](https://github.com/DenisSergeevitch/whales2human/pull/3004) · @SeiOkami with OpenAI Codex · 2026-12-25 · exploratory, one reused encounter

**One comparison retained pulse-interval support on both tags.** The interpolated path change was **−0.074 m** compared with **−0.675 m** using the earlier reciprocal pair alone. The assumed onset and drift bounds gave **[−3.204, +3.056] m**. The six measured lags also fit a constant common-source path under the declared clock and onset bounds. This date does not resolve the direction of change in separation. The timing bounds are sensitivity assumptions.

The [frozen plan](plan.md) compares three-call brackets with reciprocal source credits. Interpolation aligns the outer direction to the time of the central call, removing the contribution of any affine clock drift. The earlier reciprocal pair estimates a change from two lags without that alignment. It is a same-observation comparator, not an independent range measure.

## Coverage

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) provided 247 complete marks (119 on A and 128 on B). There were 88 click-pattern candidate matches. Sixty passed the initial offset and reciprocity screens, in seven blocks of paired excerpts on 1 April. Twelve matched links shared a marked time with another call and eight had no exclusive focal credit. Of the remaining 40, 33 passed the two-view pulse-spacing check and seven did not. Reference medians were 2.916667 ms (23 codas) and 3.108333 ms (17 codas). The references were excluded from all link candidates. Prior work found coda-level contrast on this date, but similarly sized companions remain possible. [Voice check](../../theories/current/pair-voice.md)

| Excerpt block, ordered by A | Linked codas | Nominal brackets | Pulse-supported brackets | Nominal comparisons | Pulse-supported comparisons |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 11 | 0 | 0 | 0 | 0 |
| 2 | 6 | 0 | 0 | 0 | 0 |
| 3 | 7 | 0 | 0 | 0 | 0 |
| 4 | 2 | 0 | 0 | 0 | 0 |
| 5 | 6 | 0 | 0 | 0 | 0 |
| 6 | 11 | 3 | 3 | 1 | 1 |
| 7 | 17 | 4 | 0 | 2 | 0 |
| **Total** | **60** | **7** | **3** | **3** | **1** |

The nominal greedy scan skipped 18 candidate triples with an unusable link and nine without alternating credits. The pulse-supported scan skipped 29 and eight, respectively. There were no additional timing or horizon exclusions among same-direction bracket pairs. The sole supported comparison came from block 6. Omitting that block leaves no supported comparison. All three nominal comparisons are disjoint in their constituent calls. No source-credit deletion among the 33 individually supported links created a signed result.

## Comparisons

Center locators are S19A CSV line numbers (header = 1), in A/B order. The replay lists the bracket outer links and all rejection reasons. Values are signed changes in the half two-way excess path, in metres, with positive values corresponding to opening under the assumed assignment and path model.

| Excerpt block | Earlier center → later center | Two-view pulse support | Interpolated change | Earlier-pair comparator | Timing bounds | Constant common-source fit |
| --- | --- | --- | ---: | ---: | --- | --- |
| 6 | 2667/2737 → 2673/2743 | Yes | −0.074 | −0.675 | [−3.204, +3.056] | Feasible |
| 7 | 2687/2757 → 2693/2763 | No | +1.732 | +1.950 | [−1.337, +4.800] | Infeasible |
| 7 | 2690/2760 → 2698/2768 | No | +0.054 | 0.000 | [−3.040, +3.148] | Infeasible |

All three timing intervals contain zero with an affine clock, the primary drift allowance or both timing tolerances doubled. None of the point changes exceeds 3 m. The supported interval with doubled tolerances is [−6.335, +6.186] m. With a fixed-endpoint 1 m tag-to-source radius, the primary bounds widen to [−7.204, +7.056] m, and to [−17.601, +17.453] m with the assumed bound on changing separation between bracketing calls. The fixed common-source model failed on the two nominal-only comparisons, whose local lag variation requires at least 0.709–3.150 ms/s after the assumed onset tolerance. That failure leaves a moving common source possible. The nominal-only comparisons lack two-view pulse support and also fail to identify a signed change.

Two receivers and alternating credits can support a local acoustic path estimate under geometric assumptions. These marks do not establish direct sound paths, actual hearing, which animal moved, or whether a call preceded a change in behavior. The method requires marked calls before and after the inferred measurement time and cannot measure silent intervals. Both views come from one spent encounter. An independently timed location or range record plus blind direct-path and source picks would separate tag pose, source assignment and actual movement.

## Replay

Use Python 3.11+ and the original S19A table outside the checkout. The standard-library script verifies the input digest and writes its diagnostic JSON to standard output. Store that output outside the public tree when retaining it.

~~~sh
python -I experiments/recheck-reciprocal-range/score.py --self-test
python -I experiments/recheck-reciprocal-range/score.py --retag /path/to/retag.csv
~~~

A separate implementation using exact rational arithmetic rebuilt the match set, reference samples, ordered brackets, all four reported nominal/supported comparisons, their bounds and the same-source feasibility answers. It checked drift feasibility by testing all pairs of link intervals, independently of the published stepwise propagation. This is a second calculation on the same records.
