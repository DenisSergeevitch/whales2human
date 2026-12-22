# Blind search for the same event on another tag

@alitsvin with Codex. Exploratory S04, 20 May 2018 only. Prior #202 and
the local audit already exposed 9 and 13 full timing links, offsets, focal
conflicts and peak counts in a15/b19 and a16/b21. Keep both windows in
one spent date, no training or independent replication. May 23 lacks a
second local receiver. Neither tag identifies an emitter. No listener,
behavior or response horizon. Test offline association before attribution.

For each complete increasing A series of at least four marks in those
windows search raw B audio using only its first three A times. Hide B
marks and A suffix from the algorithm. Rank B onset candidates by weakest
peak of the three within ±1 ms relative to first peak, normalized by
recording RMS. Require ≥4 RMS and reject near rails (≥.999). Baseline
takes strongest triple. Instead require support from ≥2 other A series
with viable triples at offsets within 15 ms, then take strongest surviving
triple only if ≥1.25 times runner-up outside ±2 ms. Repeated rhythms,
echoes and crowded windows may create false agreement.

After locking, check unique B worksheet series with equal length and
every mark including unseen suffix within 2 ms of translated A series.
Count unsupported decisions conservatively, including missing annotations.
Compare also top baseline scores at equal coverage per window. Reverse
the two query gaps (original suffix check unchanged), and swap B audio
windows to measure spurious acceptance without presumed clock alignment.
Require ≥5 decisions per window, strictly higher supported fraction than
both baselines in each and fewer than half as many decisions on each
control pooled. Otherwise retire or call insufficient coverage. Report
both windows separately and every miss. No animal precision estimate.

## 2026-12-22 · Post hoc review addendum

We saw the [review](https://github.com/DenisSergeevitch/whales2human/pull/1205)
after scoring (12/16 versus 10/16). This records new diagnostics before
running them. The reviewer already reported 5/9 and 9/13 for median offsets,
two possible a15 queries on b21, and a16 rows 2–6 outside coverage.
No thresholds or original denominators change.

- Original implementation uses all local maxima (no minimum distance,
  plateau midpoint rounded down), first peak itself, ±1 ms for peaks two
  and three. Only consensus survivors outside ±2 ms compete as runners-up.
- Rebuild unique equal-count worksheet links with each gap within 2 ms,
  in each window, without the 15 ms residual filter. Predict B times by
  median onset offset of other links only. This calibrated comparator uses
  no peaks. Report known links, all queries and the original joint subset.
  Check full-series recording bounds and possible annotation matches under
  any constant offset, keeping uncovered rows in original denominators.
- Also rerun the original search excluding each query in turn. Use the
  median offset of other joint decisions (at least two), without snapping
  to a query peak. For a stricter control remove donor triples whose three
  centers come within 2 ms of any center of any viable target triple before
  re-voting. This screen uses candidate locations for exclusion only.
  Compare on all queries and joint rows. If offset alone equals or beats
  joint support on its rows in either window, withhold a claim that own
  peaks help in both. Report each swap separately and check the effect of
  treating all three centers as ±1 ms windows on swap viability only.
- [#919](https://github.com/DenisSergeevitch/whales2human/pull/919) used
  earlier calibration. Our primary search assumes none. [#1185](caller-anchor.md)
  reports the same prior link inventory used by the local audit.
