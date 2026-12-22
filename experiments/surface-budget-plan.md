# After the ascent, how many readings will still be shallow?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory plan before scoring

A feeding buzz is a rapid series of clicks. If nearby feeding predicts
a quicker return to depth, more minutes with buzz starts on tag A
just before B surfaces should predict **fewer shallow observations**
on B. Recovery after B's dive, A's movement and shared dive phase
could explain such a pattern. We cannot establish acoustic reception.

[One-minute departures](https://github.com/DenisSergeevitch/whales2human/pull/191),
[cycle length](https://github.com/DenisSergeevitch/whales2human/pull/373),
[surface calls](https://github.com/DenisSergeevitch/whales2human/pull/514)
and [buzz timing within a dive](https://github.com/DenisSergeevitch/whales2human/pull/547)
ask different questions. Here each ascent gets one forecast and B may
return to the upper layer during follow-up. Before scoring we know the
recordings, prior findings, coverage, cue counts and donor ambiguity.
These dates have been used. Nothing here can provide fresh replication.

## Unit and clock

Use the [S148M](../SOURCES.md#s148m-norwegian-minute-records) training
and [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) test groups of
[the reversal study](../theories/failed/repeated-buzz.md). Use the
published UTC minute starts, first depth in m, stroke count and whether
a buzz starts that minute (nBUZZ > 0 or BUZZ_pres). Keep Baseline in
S148M. For 182 and 186 also require the minute to finish by July 1
22:18 and July 6 04:12 UTC respectively in 2017. Use fitBool_baseline
in 2019. These are retrospective analysis masks.

- Within contiguous valid depth and mask segments, after reaching
  ≥100 m take the **first** B reading ≤10 m. Reset even if excluded.
  Forecast at that reading, using only its depth and earlier data.
  Score the number of B depths ≤10 m at +1 through +15 minutes.
  All 21 depths from −5 to +15 must be covered. Require strokes
  and buzz labels at −5 through −1. Missing data never mean silence.
- A supplies the latest five consecutive complete minutes ending
  30 to <90 s before this reading. Require all masks, depths, strokes
  and buzz flags. Pick the latest eligible endpoint, breaking ties
  by ascending tag ID. No moving back over invalid minutes. A is
  another tagged animal, with no use of B's recording to label A.
- Expect 46, 17, 8 training ascents in groups 199, 182, 186. Score
  once on 2019 groups 241, 244/245, 255, 259 (35, 9, 15, 8 expected).
  Keep entire deployment groups including midnight together.
  [Proximity audit](https://github.com/DenisSergeevitch/whales2human/pull/401)
  motivates the **primary 241a/b pair**. Treat the other three as
  transport checks. No contact, intent or hearing claim.

## Frozen forecasts

Use the five previous complete B minutes and five A minutes above.
For B, walk back from −1 through consecutive depths >10 m until
another shallow reading or the segment boundary. Include the number
of those readings, their maximum depth and an indicator that the
earlier shallow boundary is missing. Also use current depth, depth
change from −5 to 0, mean strokes and number of buzz-positive minutes
at −5…−1. Compare this B-only model with a joint baseline adding
A's last start depth, last minus first depth and mean strokes.
Use the training mean as a constant check.

Fit once per model by ridge regression minimizing weighted mean
squared error plus 0.2 times the sum of squared slopes, with a free
intercept. Equal weight per training group then per case, weights
sum to one. Standardize each feature by weighted training mean and
population SD, dropping constants. Use the same joint features
to predict X, A's count of buzz-positive minutes from zero to five.
Clip predicted X to [0,5]. Let R = observed X minus predicted X.
Subtract **0.5 × R** from the joint baseline, so an extra unexpected
buzz minute costs half a shallow reading. Also add instead of
subtracting. Apply [0,15] clipping after each outcome forecast.
No tuning of the step, lag or horizon. No 2019 outcomes in fitting.

## How it can lose

Score squared error in readings², mean per group. Gain is joint
baseline loss minus adjusted loss. Need ≥20 primary ascents, each
direction ≥5 with both zero and positive X. The update must beat
joint, B-only, constant and reversed predictions on 241, have positive
gain for both B tags and after deleting any one primary ascent.
Rotate R in order within each primary B tag independently, including
identity. At most 5% of combinations may give at least the observed
gain (ties within 1e−12). This is a descriptive alignment test.
Failure retires this update. Insufficient coverage is inconclusive.
Report the other groups individually and an equal-group average.
No pooling can rescue a primary failure.

Challenge the result without changing that verdict. Refit after
switching to the other eligible donor in 199, and after dropping
each training group in turn. Check a one-ascent rotation on each
test tag and remove later same-tag overlaps greedily by start if
15-reading outcome windows intersect. Check a stricter guard by
taking A one minute earlier (90 to <150 s), refitting both models.
Report when the 15 readings include a return after a deeper reading,
errors by tag, extremes, missingness and an independent reconstruction.
