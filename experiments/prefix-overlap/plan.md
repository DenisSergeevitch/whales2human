# Does a third-click forecast survive questionable marks on every date?

22 December 2026 · @astandrik with OpenAI Codex · exploratory audit of
[#1383](../../theories/failed/shape-risk.md) as amended by
[#1436](https://github.com/DenisSergeevitch/whales2human/pull/1436).

**What was known.** The original scores, individual omissions (including rows
2824 and 2889), and all the recordings below were already public or inspected.
Before this first public commit we also saw the local six-row result, the
bound, clock, depth, offset and coverage checks. We chose the screen after
seeing the outcomes. This is a record of the analysis, not a preregistration.
No new encounters are reserved. We will also check what happens if we keep
the original denominator and fall back to the baseline on flagged cases,
and test the code with later marks changed.

## Test

- One row per returning local role B, already two clicks into a coda. A is
  the immediately preceding start by another local role, P the last earlier
  start of B's role in the same REC. Forecast at B2 whether the interval
  to B3 differs from the 15-neighbour median by more than 30 ms. Retain
  the [eligibility rules](../shape-risk/method.md), including a marked
  B3 in 15–600 ms for scoring. Tally missing follow-up separately.
- Keep the published probabilities. Compare the baseline risk p, the
  additional warning based on P's opening ratio and the same warning
  with the update from A. Score squared loss saved against p within each
  date, then weight dates equally. Count changed probabilities. A stable
  result needs at least .005 on **each** of six dates. One lower date
  refutes robustness under that screen. A lost date is inconclusive.
- Rebuild every printed click at or before B2. Omit a score if any
  P–A or A–B marks are at most 2 ms apart. Do not refit. Group flags
  sharing the same two codas. Check the two edges separately, bound
  rounding, use shorter prefixes, require two matches, try fixed nearby
  offsets and change recorder. Report all episode omissions and
  leave-one-date-out means. Can even the best row-specific convex
  combination of the three published probabilities meet the floor?
- Rival explanations include the returning role's own pace, a shared
  rhythm and selection of the recorded returns. A real overlap can
  also generate close marks. There is no independent source assignment,
  path correction or detector delay here. Make no claim about who heard
  what or initiated a response.

## Recordings and independent checks

Use [S01](../../SOURCES.md#s01-dominica-dialogues) only for prediction.
Seven earlier dates, 2014-04-16/24/29 and 2015-03-02/19/26/31, supply
509 examples. Use 106a, 114b, 119a, 061b, 078a, 085a and 090a in order.
The six later dates are 2015-04-01/07/10 and 2016-04-24, 05-12, 05-13.
Use 091b, 097a, 100b, 115b, 133b, 134a. Substitute 091a, 100a or 133a
only in separate views. Keep all records of a day together, including
overlapping [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations
and [S06](../../SOURCES.md#s06-depth-and-posture) pressure. Repeated
animals and partial coverage preclude independence claims.

Reconcile a new SQL reconstruction against the original probability
program. Check the bound in exact arithmetic and Lean. As an optional
measurement audit, use the clock and depth ideas from
[#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)
to ask whether another recorder actually covers the decisive episode.
Separate support around a call from support outside a whole exchange.
Relate this to [the paired minutes in #2](../../theories/current/annotation-coverage.md).
Keep missing audio unresolved. No waveform, new identity or held-out
biological claim follows from a second annotation table.

## Replay details added 22 December 2026

This note follows the [first public plan](https://github.com/astandrik/whales2human/blob/98c0967c6197b886f6acc1b92fd1b6e81347113d/experiments/prefix-overlap/plan.md)
and [review](https://github.com/DenisSergeevitch/whales2human/pull/1626#pullrequestreview-6467060365).
It makes the scoring rules explicit after seeing the results. The closest
study is [T-1383](../../theories/failed/shape-risk.md) on the same 13
S01 dates. To distinguish sensitivity to one miss from a general loss
on close marks, remove each of the 37 sw091b returns in turn and
compare the two-match and sw091a results on 1 April. No new fit.

### Rebuild the forecast

1. Apply [#88's opportunity definition](../third-click-plan.md).
   Within exact REC sort by TsTo, then source row (header 1). Round
   starts and individual gaps separately to nearest µs, ties to even.
   A is the immediately preceding start, with a different local Whale
   label. P is the latest preceding start with B's label. Reject a tie
   at any of these three starts. P and A must start at most 20 s and
   5 s before B respectively. P3 must precede A1 by at least 100 ms
   and A3 must precede B1 by at least 100 ms. Each of the first two
   gaps of P and A and the first gap of B must be 15–600 ms inclusive.
   Reject possible copies if B starts within 1 s of A **and** the first
   gaps differ by at most 2 ms. Require no end mark. Score an annotated third
   click B3 only when B2 to B3 is 15–600 ms inclusive.
2. Use only scorable earlier dates for neighbours. For an earlier query,
   exclude its own date. Sum absolute differences divided by the following
   scales. B first gap has scale 20 ms, P's first two gaps and A's first
   gap each 50 ms, B1 minus A1 and B1 minus P1 respectively 2 and 5 s,
   and the count of other starts in [B1 − 5 s, B1) in that REC has scale
   3 starts. Take the closest 15, breaking ties by B row. Abstain with
   fewer. Let *m* be the median of their B second gaps and *p* the
   fraction more than 30 ms from *m*. The query's miss Y is 1 if its B
   second gap is more than 30 ms from *m*, otherwise 0.
3. Follow [#1383's two rules](../shape-risk/method.md#a-fixed-event-and-a-new-predictor).
   Keep printed precision for the ratios. With B and A first gaps
   *b* and *a*, and P gaps *u* and *v*, let C be 1 if *bv/u* differs
   from *m* by more than 30 ms and 0 otherwise. The P forecast is
   (5p + C)/6. Compute *x* as A's absolute second-gap deviation from
   the neighbour A median minus their median absolute deviation.
   For P+A replace *p* in that formula by max(0, p − 740277/4162040)
   only when *x* ≤ −25.017 ms **and** 4 max(a,b) < 5 min(a,b).
   All other rows keep P. These constants are fixed. As a cross-check,
   on the 509 earlier examples only, recover the step by maximizing
   equal-date Brier saving over a signed single threshold on *x*.
   For each negative observed threshold lower risks on and below it,
   for each positive threshold raise risks on and above it. Clip at
   0 and 1. Try step magnitudes from 0 to 1 using the endpoints and
   the quadratic optimum in each interval of width 1/15. Keep the first
   strict improvement over the running best, sweeping negative then
   positive, largest absolute threshold first, magnitude intervals
   ascending. The ratio and mismatch checks are applied after this fit.

### Challenge the result

- Build a separate clock from TsTo plus the cumulative printed ICIs in
  units of 100 ns. Include a mark exactly at B2. Compare every P–A and
  A–B pair of marks within the same triple, including starts. A match
  is an absolute difference ≤2 ms. Score once per B even if multiple
  contacts occur. Keep every triple's original Y, p, P and P+A.
  Saving is (p − Y)² minus the candidate's squared loss. With baseline
  fallback, both rules save zero on a flagged return. With omission,
  divide by the number remaining on that date. Compare exact gains
  against 1/200 before rounding.
- Report omission separately on each edge and on their union. The two-match
  variant needs two distinct clicks on each side of one edge by B2.
  Short variants stop each side after 3 or 5 clicks, always capped at
  B2. Recheck at .1, .5, 1, 2 and 5 ms. For the local control shift
  the left side of the observed, truncated pair by ±5 to ±50 ms in
  5 ms steps and count unique source-row pairs. Do not add new clicks.
  For timing uncertainty add 50 µs per onset and .05 µs per elapsed
  gap in each difference, including differences to B2 except when
  B's own click index fixes the order. Do not vary the eligibility
  roster or Y. In the tail-only alternative remove only click six
  of 2822 while holding all other times and groupings fixed.
- Remove all linked returns for each subset of flagged coda pairs.
  Separately omit one date or one REC at a time. For the eight views
  vary 091, 100 and 133 independently, a or b. Do not pool views.
  A day with zero rows supplies no score. For the ceiling, choose
  the smallest absolute error out of p, P and P+A separately per
  retained row on 1 April. Average savings on that date alone.

### Optional measurements

These are checks of observability. They never change the probabilities.
The [recorder appendix](coverage.md) reports the alternative readings.

- Use S06 sample zero as time zero. Retain the last available pressure
  sample at P1 and all through B2 using the native file rate, with two
  comparisons, all ≥2 m or all ≥2 and <200 m. Use [#1487's clock](../moved-first/deaf.py)
  for S19A. Skip 133b with absent focal labels. Sort by onset on each
  tag, retaining input order on ties. Use ordered same-date pairs. Require equal
  counts and differences <2 ms for all 40 stored gap fields. Take the median within <.5 s of the best
  supported difference (first in encounter order on ties), requiring
  five matches. Pair within the same three-digit day code and ignore
  the tag suffix when finding candidate partners. For 091b to 091a use +2000.202 s and separately the
  written +2010 s for the pressure comparison across rows 2820–2824
  padded by 120 s. For matching S01 returns use aligned starts <1 s
  apart, equal counts and all gap differences <2 ms on each matched
  coda. Do not equate role labels across tags.
- [#1487's bouts](../moved-first/bouts.py) use whole seconds sampled at
  the nearest native index, ties to even. Use seconds 0 through
  floor(sample count / rate) − 1. Limit to first through last whole
  second deeper than 20 m. Map the source call by adding the offset
  to its start, keeping its duration. Require start >0 and end before
  the last second, with floor(start) and ceil(end) inside the receiving
  tag's interval. Score an equal-count start <1 s away. Use four
  evenly spaced times from floor(start) to ceil(end), rounding down.
  Split at a new tag pair, >120 s between starts, or a class change
  (any <2 m, all 2–200 m, otherwise deep). Require receiving starts
  1–60 s before and after a mapped start, or outside the first and
  last starts of its whole bout. The depth-bin diagnostic uses the
  minimum over **all** integer seconds in the interval, splitting
  [−9, .5) at zero.
- For [the depth comparison](../moved-first/score.py), keep non-focal
  onsets strictly between 20 and the last whole second minus 20.
  At the floored start *t* require at least 10 s since the most recent
  listed ending, excluding unknown ages. Take the mean of eight
  absolute one-second depth changes from t−9 to t−1. Require finite
  pitch and heading at whole seconds and finite acceleration at 5 Hz
  across that window. Compare to complete windows on that tag more than
  15 s and at most 300 s away, within 100 m and with elapsed
  age ≥10 s and between half and twice the start's age. Require 30
  controls. Score the percentage below the observation plus half the
  tied percentage minus 50, then average across starts. For the shorter
  list require every depth sample at integer seconds t−10 through t
  to be ≥2 m, also requiring 15 controls passing this condition at
  their own times. Keep these same starts with the original controls
  for the intermediate calculation.
- Use [#2's original side labels](../recipient/README.md) as supplied
  in the pinned derived table. Each selected second begins at the cut
  start + 5 s + its retained index and excludes its right endpoint.
  Require both attachment proxies to cover a second for paired time.
  For fully covered other-tag codas count the aligned start plus all four initial
  gaps as a fifth arrival if at least five clicks are listed and each
  of those gaps is positive. Separately count any
  annotated start 1–300 s before or after the outer limits of the
  covered seconds on that side. If only some seconds have another
  recorder, count just those seconds. Do not infer silence.
