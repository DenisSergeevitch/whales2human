# Does faster feeding on another tag predict a quicker return to regular clicks?

Exploratory, @Shalimov04 with Codex. [#590](https://github.com/DenisSergeevitch/whales2human/pull/590)
reports a shorter wait after faster clicks on the **same** whale elsewhere.
Could the other animal's tempo add information once we know the recipient's
own tempo? Shared prey or dive stage could set both. I read prior scores
including [#153](https://github.com/DenisSergeevitch/whales2human/pull/153)
and [#312](https://github.com/DenisSergeevitch/whales2human/pull/312) on
these Norwegian tags, source definitions, headers and inventory counts.
No new pair selections or pause scores seen. This tests continuous waits
and typical rates, unlike #312's two-second test of peak changes.

## Freeze before scoring

- Use [S101B](../SOURCES.md#s101b-buzz-tables) btab and ltab, and
  [MaskingIndicators](https://github.com/Saana-I/MaskingIndicators/tree/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a)
  Supplement_data.csv (SHA-256 starts 6727f0d7). Use #119 recording origins
  on sw17_182a/b and sw17_186a/b, #312 joint windows [62236,108052)
  and [83333,128792) seconds from July 1 and 5 UTC midnight, respectively.
  Keep both directions and the overnight continuation together.
- Issue one forecast at B's audited buzz end. Take the immediately previous
  B buzz P ending >0 to 600 s before B starts, and A's latest buzz ending
  60 to 600 s before B starts on the other wearer. This allows propagation
  before B even starts. Require all three inside the window, reject ties,
  missing fields and potential copies (both boundaries within 1 s across
  tags). Do not substitute older marks after exclusions. Tempo is the
  median detected rate in full 500 ms bins within a buzz. Require at
  least two such bins and finite rates. Work in rounded milliseconds.
- Predict seconds until B next begins a regular click train, capped at 60.
  Score only a unique exact B match by tag and boundaries in the second
  table. Following #312 ignore empty intervals, block overlaps or tied
  starts, require the very next nonempty record to be a complete RC
  train within the window with at least five detections and at most
  five per second. Do not skip failed trains. Unknown follow-up stays
  unknown. This retrospective test is conditional on the audited boundaries
  and a verified next mark. Never infer silence from a missing mark.
- Fit [#127 ridge](search_time.py) with penalty 10 and training-only
  standardization on one deployment, score on the other, then swap.
  Regress log(1 + capped wait), clip to [0, log(61)]. Compare
  (1) B's log duration, mean depth, depth squared, vertical speed,
  log(1 + time since P at onset), P tempo,
  (2) add B tempo, (3) add A log duration, mean depth, depth squared,
  vertical speed, absolute A-B depth difference and log seconds from
  A end to B start, (4) add A tempo. Expect a negative last coefficient.
  Compare (2) with (1) as the own-tempo check. No tuning.
- Primary metric is mean squared log error on identical scored returns,
  equal weights by recipient within each date. Need both recipients,
  at least 20 scored returns and ten distinct A cues per date. Otherwise
  inconclusive. Retire if (4) ties or loses against (2) or (3) on either
  adequate date, or the fitted A slope has the wrong sign. A candidate
  needs at least 1% saved against both on both dates, stable gains omitting
  each distinct A and each UTC hour of B decisions, and at most 5% of
  within-sender rotations doing as well per date. Other cases inconclusive.
  Rotate distinct A rates in time order, all reuses together, enumerate
  every combination including zero, keep other inputs fixed.
- Challenge even a failure. Holding (3) fixed, can any nonnegative
  shortening per extra Hz above the A tempo expected from (3)'s inputs
  save 1% per date? Use training ridge for expected tempo and #119's
  exact clipped loss minimum in hindsight. Inspect sensitivities without
  empty returns at the boundary, outside experiment runs and with A's
  clock moved 10 s either way. Keep all failures. Check key results by
  separate calculation. Stop if the planned rule fails.
- Run from root with Python and NumPy:
  `python -I experiments/tempo_return.py ../feed.zip ../Supplement_data.csv --rows`.
  Print all case keys, guesses, losses, missing outcomes, exclusion counts,
  date and recipient summaries. No animal identities inferred from timing.

## After scoring, 21 December 2026

The rule is retired. Frozen scorer 37fcde35 gave 31 and 74 returns.
Own / context / full log losses were 1.72469 / 1.75559 / 2.11317 and
3.03698 / 3.27881 / 3.26968. Rotations matched or beat the last scores
94/108 and 260/384 times. Hindsight shortening could help, but all
54 predictions on 186b tied across models. Scored B depths do not
overlap between dates (88-542 vs 705-1836 m).

Keep the decision and all earlier scores. Diagnose the ties on these
same rows. Count forecasts fixed at a clipping limit even if A could
take any rate in its scored range on that tag. Give the smallest
possible error for that entire range allowing a separate ideal rate
per target. Compare with simply repeating the training mean log wait.
As a sensitivity, limit A and B depths separately to the corresponding
training ranges before calculating squares and the depth gap. Change
no coefficients. This is a check of extrapolation, never a new forecast
claim. In the independent recount also check timing against approximate
track distances where uniquely linked, and report any missing matches.
