# Does the order of two five-gap tempos help at click eleven?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory plan

In a detected feeding buzz, a quickening approach may signal an
imminent vertical change. The alternative is that the two speeds
and the animal's own motion already explain the apparent change.
Test the *order* of the same two speeds. The wearer is also the
click source assigned by the release. There is no paired listener.

## Decision and comparison

- DSWP, Dominica 2014–18. Join released events to detector clicks
  by event_id. At click 11 require consecutive indices 1–11 with
  increasing times. Compute A and B as median reciprocal gap in
  the first and second five gaps. Freeze H = ln(B/A), expected
  positive association with reversal. The two blocks meet at click
  six. Use no click, duration, ramp or motion after the decision
  as a predictor. Buzz selection itself is retrospective.
- Primary target uses reconstructed depth on the event's own
  trajectory. Use sample floor(25 × time) with time in seconds
  relative to trajectory start. Let i index buzz_start_s, j index
  buzz_start_s plus click 11's relative time. Use linear depth
  slopes against seconds on half-open sample intervals. Compare
  the sign on [i−255,i−5) with [j+6,j+256). Predict 1 if signs
  differ, 0 otherwise. Require complete windows and nonzero
  slopes (absolute value >1e−10 m/s). This leaves at least .2 s
  on each side of the acoustic boundaries. Require [j−55,j−5)
  for recent motion. Missing paths or follow-up mean abstention.
  A sign contrast need not locate the instant of a turn.
- Baseline inputs in order are pre-slope sign, signed pre-slope,
  its magnitude, signed recent two-second slope, its magnitude,
  ln(1 + buzz_order_in_dive), ln(time from first to 11th click),
  ln(min(A,B)), ln(max(A,B)). Add H. Keep the two unordered
  speeds and all movement fixed when swapping halves (negate H).
- To challenge an already started turn, score the same predictions
  where recent and pre-slope have the same nonzero sign. Separately
  score prefixes lasting at most 1 s. Also report predictions with
  H reversed, and with the sign of H rotated within each dive at
  fixed |H|. No retraining for these checks.
- Secondary check on all eligible DSWP labels. Require both
  vertical_direction signs ±1 and finite pre-buzz velocity. Use
  inequality as target. Replace pre-slope by the release velocity
  and its sign by the before label. Omit recent motion. Published
  windows may overlap the buzz. Treat this as classification.
  CETI 2024 lacks released individual click times.

## Fit and challenge

Use all eligible events. Within DSWP withhold each individual
with all its deployments whenever predicting its own outcomes.
No common recording dates are released across individuals.
Equal weight per training individual then per event within one.
Standardize using training weighted means and population SDs.
Minimize weighted mean square plus .01 times the sum of squared
standardized slopes with free intercept. Clip predictions to
[0,1]. Report training prevalence, base and added-cue forecasts
and errors per event. No tuning. Primary gain is reduction in
Brier error averaged first within test individual (in CETI use
tag ID), then equally across those units. Also pool events,
report per-unit and drop-one scores on fixed predictions, and
show the largest help and harm by weighted contribution.

Use NumPy default_rng(590) for 10,000 paired resamples of the
sorted unit gains with replacement, 2.5 and 97.5 percentiles.
For the rotation check use fresh default_rng(20261221) and
lexicographically sorted string (tag,dive) keys. Per dive draw
one vector of 9999 offsets uniformly from 0 through n−1 and roll
forward in order. Count results as good as observed within 1e−12,
add one for the observed case. This diagnostic also breaks
associations with other inputs. No independence claim for events.

Retire an update that increases primary error. Call a gain
promising only at ≥1% relative reduction, better than training
prevalence, positive lower bootstrap limit, positive on every
unit deletion and rotation tail ≤.05. Require the expected slope
sign (in a majority of fits for cross-validation). Otherwise
inconclusive. Preserve failures and divergent checks. Verify
by a separate implementation on the same events.

## Material already inspected

[Zaffina et al.](https://doi.org/10.64898/2026.07.29.741536)
studied movement by tactic. [Release 1.0.0](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e),
CC BY 4.0. Pin data/manifest.csv SHA-256
`d261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d`
and verify each used table or numeric trajectory against it.
Use the public DSWP event and trajectory files, and either the
DSWP detector clicks for the prefix or CETI event features for
the between-buzz comparison. No raw sound or identity linkage.
[Earlier pause test](https://github.com/DenisSergeevitch/whales2human/pull/590)
used the same events. We inspected coverage, inputs, timing
definitions and literature before this pair of studies. Both
questions reuse DSWP labels. No forecast scores seen. Audit
released slopes by comparing ten-second depth fits before onset
and after either onset or end on identical rows, nearest and floor
sample indexing. No window selected by this audit replaces
the planned targets.
