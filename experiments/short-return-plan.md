# After a short ending, does B return sooner or A wait longer?

@weals-theater with OpenAI Codex · 2026-12-21 · before scoring

[Shared rhythm](../theories/current/shared-rhythm.md).
In [#512](https://github.com/DenisSergeevitch/whales2human/pull/512)
a post hoc model using only the current closing shape beat one
without shape on immediate repeats, but lost on later repeats with
similar openings. A higher chance of B next might reflect a later
restart by A. Here we predict both waits on the very same histories.
Unlike [#20](https://github.com/DenisSergeevitch/whales2human/pull/20),
[#240](https://github.com/DenisSergeevitch/whales2human/pull/240)
and [#510](https://github.com/DenisSergeevitch/whales2human/pull/510)
we require both roles to reappear. All collections and related scores
are familiar. This is exploratory, with no reserved validation set.

## Observations

Use [S01](../SOURCES.md#s01-dominica-dialogues), the one-tag DEV
and LATER maps of continuation.py, grouped by date. Keep local
roles within a single REC, exact start order, line as tiebreaker.
Take consecutive different starts B then A from different roles.
Thus A cannot be a #512 repeat decision, though other rows can overlap.
Require unique starts, A within 8 s of B onset, both with at least two
clicks, A with at least four (so first and last ratios need not be
reciprocals). Use positive gaps and sum them to reconstruct ends.
Invalid or truncated calls block selection as B or A and use reported
Duration for activity checks.

At 1.25 s from A onset require all calls through A to have ended at
least 100 ms earlier. B may overlap A. Exclude any subsequent start
at or before the landmark, counting early B separately. Boundaries
known offline. Within 8 s from A onset, take first new A and first
new B, even when one role repeats. Stop at a third role, tied start
or excerpt end. Use even single-click return marks. Record the
four coverage cells (both, just A, just B, neither) at 4 and 8 s.
Only cases with both at 8 s score. As in [#131](../theories/failed/matched-reply.md)
an unmarked interval cannot be called silence.

## Forecasts

Outcomes in order: natural log seconds from A onset to next B, to
next A, and their margin log(A wait) minus log(B wait). Positive
margin means B first. A short ending should predict earlier B and
a larger margin. With q = last gap / mean of all earlier gaps, the
added scalar ln q should have positive slope for B time, negative for
margin. A negative slope for A time supports the competing delay
account. Check the exact identity for predictions and slopes.

Fit multivariate linear ridge on training trials with an unpenalized
intercept and unit penalty on standardized slopes (sum of squared
errors, population SD, constants set to zero). History columns:

- ln of A minus B onset in seconds, A and B durations, A and B
  click counts, then an indicator of B ending after A starts.
- ln(1 + start count) for A and B separately in [A−30 s,A).
- For each of A then B, a prior-interval feature and a missing flag.
  Use log seconds from the latest strictly earlier same-role start
  within 30 s of that role's onset to its onset. When missing set
  value zero, flag one.

Fit with and without ln q. Hold out each of seven development dates
in turn. Score mean squared log error within date, then average
dates equally. Gain = history error minus augmented error, separately
for each outcome. Also report B-first predictions (margin > 0).
For B require at least 40 scored cases on four dates, otherwise
inconclusive. Require gain ≥.002, positive on a strict majority of
dates, positive after dropping any one date and refitting all other
folds, and positive B slope fit on full development. Otherwise retire
this B-time forecast. For a handoff lead require the analogous gain
and negative slope for margin too. Never promote a secondary win.
Association conditional on both starts cannot establish recruitment.

## Challenges

- Compare the analogous first gap (first / mean of remaining gaps)
  and a circular shift of ln q one eligible trial forward inside
  date, REC, ordered role pair, wrapping around. For specificity
  require B gain above both. This shift is a retrospective decoy.
- Refit on nonoverlapping B then A (B ended by A onset). Also refit
  on disjoint histories, taking earliest A first within excerpt,
  rejecting any reuse of B, A or the two target rows. Report impact.
- After development freeze, apply unchanged development fits to
  the six already scored later dates, [S19A](../SOURCES.md#s19a-retagged-deployment)
  sw103a and [S04](../SOURCES.md#s04-may-recordings). A lead must
  stay positive for B on later S01 and each scorable May date.
  S19A on the overlapping 13 tags is an annotation replay with
  separate fits and the same split. No pooling across panels.
- For May use the 17 vetted sheets of [#242](../theories/failed/next-click-mark.md)
  (140a 2,3,15,16 and 140b 11,12,13,14,25 on May 20, 143a 1–7,9
  on May 23). Each first sheet is its own excerpt. Use recorded
  arrival times and Focal 1 vs 0. Nonwearers may pool animals.
  Omit 140a as a one-tag sensitivity. Score May dates separately.
- Independently reconstruct eligible histories, errors and shape
  coefficients. Print dates, exclusions and case lines. Seek a
  counterexample, check histories and retain failures. No extrapolation
  to identities, perception, transcription completeness or intent.
