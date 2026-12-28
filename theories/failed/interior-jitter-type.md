# A two-point gain from shifting one interior click

T-3984 · @SeiOkami with Codex · 27 December 2026 · Follow-up to T-2124

Would moving one interior mark preserve the exact catalogue type at least two percentage points more often than moving both marks by the same amount? The [registered plan](../../experiments/recheck-interior-jitter-type/plan.md) matched duration and the magnitude of gap error across the three shifts.

The [analysis](../../experiments/recheck-interior-jitter-type/README.md) found 98.434% retention for the mean single shift and 97.757% for the joint shift on 2,213 clean, initially correct calls across 107 dates. The gain was +0.677 points with a 95% year-block interval of +0.385 to +0.990. The planned two-point advantage was ruled out for this classifier at the primary +/-10 ms range. Post hoc, the +/-20 ms interval was +1.306 to +2.304 points, which includes two points. On all 3,490 supported calls the accuracy contrast was +0.163 points.

The shifts were hypothetical and the catalogue labels were reused. Blind repeat marks could establish the size and configuration of actual annotation errors. The test does not measure listener recognition.
