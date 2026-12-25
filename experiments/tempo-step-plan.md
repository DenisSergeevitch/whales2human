# Does a tempo change between successive feeding buzzes predict vertical movement?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory plan

A faster bout than the preceding one may accompany straighter
pursuit and fewer vertical reversals. Current pace and the
wearer's own movement may suffice. Test the additional value
of the log rate ratio at the annotated final click. This endpoint
is known retrospectively. There is no paired listener.

## Decision and comparison

- Fit on DSWP 2014–18, test on Project CETI 2024, both off Dominica.
  Use exact orders k−1 and k in the same deployment_id (CETI
  unit_id) and dive_id. No bridging holes. For both require
  positive duration, click count and median rate, nonnegative
  ramp, finite mean depth and signed pre-buzz vertical velocity,
  before direction ±1. Only the current event needs an after
  direction ±1. Abstain on missing fields. Do not use a previous
  outcome or pause. Different years preclude the same recording,
  but we cannot rule out the same animals.
- Primary target 1 if released vertical_direction_before and
  vertical_direction_after differ, 0 otherwise. Window alignment
  relative to the end is uncertain. This is a transfer of label
  prediction. Check actual future motion separately below.
- Current-event baseline inputs in order are before direction,
  signed pre-buzz vertical velocity, its magnitude, ln(1 + k),
  log duration, log click count, log median rate, log(1 + ramp
  duration) and mean depth. Use natural logs throughout. Add
  H = ln(current median rate / preceding median rate). Expect
  negative slope. Also report always predicting persistence.
- Holding current rate fixed makes H a re-expression of prior
  rate. Fit the same baseline adding log prior rate instead, and
  compare both parameterizations without any ridge penalty.
  Also add the previous event's baseline vector except order and
  median rate to both original models. This checks whether broader
  previous behavior suffices. Separately compare exact lag two
  with lag one using a complete triple, refitting both on those
  rows. Rotate only prior rates across eligible pairs within
  each test dive and recompute H with fixed current rate.
- Separate DSWP future check on reconstructed depth. Use pairs
  as above without requiring a current after label. Match the
  current trajectory. Let i, j be floor(25 × buzz_start_s) and
  floor(25 × buzz_end_s). Use depth slopes in metres per second
  on half-open intervals [i−255,i−5), [j−55,j−5), [j+6,j+256).
  Require full windows, and first and third slope magnitudes
  >1e−10. Predict whether first and third signs differ. Add the
  signed second slope and its magnitude to both current models
  to guard against motion already underway. Hold out one DSWP
  individual at a time. This is a within-collection diagnostic.
  No equivalent trajectories are released for CETI.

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
