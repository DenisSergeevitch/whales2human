# Could a ship-noise class tell us when to borrow another opening?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory before scoring

[Shared rhythm](../theories/current/shared-rhythm.md) and
[repeating the last gap](../theories/failed/latest-gap.md).
[#477](https://github.com/DenisSergeevitch/whales2human/pull/477)
compared timing by bout, [#345](https://github.com/DenisSergeevitch/whales2human/pull/345)
identified depth as a confound, and in
[#556](https://github.com/DenisSergeevitch/whales2human/pull/556)
we already examined these tags and label runs. Those are reused
data. Here use **only the recipient's prior** ship-noise class, never
transfer a class across tags or read a future one for prediction.

## Prediction

At the second click from a nonfocal source A, predict the opening gap
of B's next marked focal coda if B starts in the next 5 seconds.
B is the candidate wearer on this recorder. Predict B's previous
gap plus a fraction of the difference from it to A's gap. If masking
impedes following A, the weight should be higher after URN 0 than
after URN 1. The prior class could be stale and a proxy for a shared
dive or recording context. Neither exposure nor identity is known.

- Use [S82R](../SOURCES.md#s82r-recording-identifiers) allcodas tagged
  marks, local TsTo only. Use the alphabetically first tag per date.
  Before discarding other tags exclude disputed focal credits (equal
  count, all gaps within 2 ms on another focal tag that date).
  Use complete positive gap vectors of at least two clicks.
- At the first nonfocal start immediately following a focal start,
  require the latter completed before A started, at most 15 seconds
  between starts, with binary URN. Take the next focal start with
  no skipping. Abstain on tied starts, missing intervals or disputed
  focal marks in this triple. Exclude returns already started at A2.
  No inference from absence. One attempt per prior B. A may be any
  nonfocal source. Report same-REC triples with B starting at least
  100 ms after A2 separately.
- Fit weights in [0,1] by minimum date-balanced mean absolute error
  in milliseconds. Use exact piecewise linear breakpoints, choosing
  the lowest minimizer. Fit one common weight, then a weight per class
  constrained to w0 ≥ w1 (pool if violated). Compare against both
  the common weight and zero (B's own last gap). A sham rotates
  only the prior class by half the eligible cases on each tag, in
  time order, refitting with these labels. This retrospective control
  preserves tag composition but can leave long runs intact.
- Train once on dates through 2015-03-31. Evaluate unchanged on
  later dates. Treat all as spent. Report class support, date losses,
  wins and misses. A useful gate needs both classes in training and
  at least three later dates with both classes, w0 > w1, ≥1 ms gain
  over each real comparison and positive gain over the sham. Gains
  must persist omitting any later date. Otherwise retire this rule
  for a score failure, flag insufficient support separately and
  leave the masking hypothesis unresolved.
- How much is even possible? On later cases also let an oracle choose
  two **unrestricted within [0,1]** weights separately per date using
  the outcomes themselves. This gives a lower bound on error for any
  fixed weights indexed by date and prior class on this sample. Show
  the best single weight per date too. Report any date where even
  this oracle cannot beat repeating B, with a row-level check.
  Also give the date-only and class-specific optima pooled across
  dates with equal date weight. No oracle is a deployable forecast.
- Independently verify counts and optimized losses. Replay from the
  checkout with `python3 -I experiments/noise_weight.py "$D/S82R/Results.xlsx" --details`.
