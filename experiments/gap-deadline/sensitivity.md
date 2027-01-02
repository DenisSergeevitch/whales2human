# 28 December 2026 · after the first score

The [planned](plan.md) swap changed exactly one pair, 3514 → 3518.
The original G was 6.95 s, on line 3514. The conflicting extra gap is
already known from [T-98](https://github.com/DenisSergeevitch/whales2human/pull/98),
[the matched triple](../../theories/current/within-rhythm.md) and
[the duration check](../../theories/failed/hidden-turns.md#post-hoc-attempts-to-break-the-result).
The first four gaps sum to the Duration column. The sixth click falls
outside it. No acoustic resolution is assumed.

Before computing its influence on T-138's full contrast, add a post hoc
sensitivity. Remove only the final 6.95 s gap on line 3514. Rerun the
pooled [v2 analysis](../reply_gap_anchor.py) including the median and
eligibility. As in that script use binary floats and the 200 circular
shifts of each B stream by 5 + k(L−10)/200, k=0,…,199, L the padded
REC span starting 1 s before its first mark and ending 1 s after its last.
Report the difference of observed/expected ratios S only minus E only,
2,000 whole-date bootstrap draws with seed 20261220, sorted draws 50
and 1949 (zero-based when all valid). Compare with the original. Check
the changed counts directly on that REC. Repeat the timer bounds on
the repaired rows, with and without the planned exclusions. Preserve
the original results and show any remaining within-call counterexample.
No new prediction, no new recordings and no change of the scientific test.
