# Do three other channels recover a missing peak as often as a hidden one?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory measurement check.** [@wargoblin's #3326](https://github.com/DenisSergeevitch/whales2human/pull/3326)
tested pulses on two nearby landers. A local peak screen rejected
some catalogue marks. Can the other channels recover a rejected
candidate as readily as one that **passed and was then hidden**?
This is one check on using deliberate omissions to stand in for
natural misses in [#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506).
Unlike [#4548](https://github.com/DenisSergeevitch/whales2human/pull/4548)
this uses continuous waveforms. No external truth, identified
emitter, reply, listener forecast, or estimate of whale behavior.

## Known material and scope

Use the [T-3326 paired table](../ble-missing-middle/echo-pairs.csv),
SHA-256 `7373256a63499984e9774d436613df6ee0323a57250ebd5994dc5f3d80d1a34d`.
Inputs, definitions and checksums for [the recordings](../ble-missing-middle/replay-echoes.md#blake-escarpment)
from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI through [@lemonleks's #2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)
and T-3326. Verify each FLAC against one of the two existing lists.
Publish code, hashes and aggregates only.

I know the published 43 of 67 comparisons with all marks passing
and the 23 versus one loss across the two reference classes.
Our [#3991](https://github.com/DenisSergeevitch/whales2human/pull/3991)
used those 43 comparisons for a waveform order test. Here we use
**all** matched rows in those same 13 file pairs, 26 recordings,
122 rows of 134, five dates, selected because at least one comparison
per file pair passed. I have checked that file coverage, the input
schema and the earlier algorithm. I have not counted individual
unusable peaks or computed the proposed three-channel scores.
This selection may exclude especially poor backgrounds and is
already conditional on guided marks on both instruments. Include
both the possible surface returns E and the two-track cases D.
The reference classes are hypotheses. No held-out encounters.

## Before scoring

* Reuse the catalogue sample positions, never the remeasured ones
  for forming queries. A and B at one lander correspond to C and D
  respectively at the other. For each three-mark path in either
  direction hide position j in turn. Take the first test per
  (recording, sample), in ascending comparison number, E before D,
  path order A B C D then j=0,1,2. Also show occurrence-weighted
  results. Label middle versus extrapolated ends.
* With X the queried instrument and Y the other, use the two
  remaining indices l<m to predict
  `p = X_l + (X_m-X_l)(Y_j-Y_l)/(Y_m-Y_l)`. Use exact rational
  arithmetic, round the final sample ties to even. Stop on duplicate
  flank times. Report reversed scales. This cancels affine clock
  differences and linear changes in relative arrival time under
  correct links. Changing paths, curvature, uncertain peaks and
  wrong returns can all invalidate it.
* The first decision uses channel 3 (one-based) on X at the hidden
  catalogue sample, reproducing [the original rule](../ble-missing-middle/return_wave.py)
  separately per peak. Read float32 at 16 kHz. Sum eight squared
  first differences from i−4 through i+3 in float64. Pick the first
  maximum over ±32 samples inclusive. Reject insufficient ±384
  context, absolute amplitude ≥0.999 in the search window, nonpositive
  background, or peak energy below 16 times the median over offsets
  [−384,−128) and [128,384). Check the published complete raw
  triplets and counts before interpreting results.
* The reviewer uses channels **1, 2, 4** on X. Apply the same
  local rule at p. Trigger when two or three channels pass. After
  revealing X_j count a recovery only if at least two passing peaks
  also lie within ±32 samples of X_j. Count failures and unavailable
  queries as misses. This is a test of a local check among known
  catalogue candidates. A channel-3 miss need not be a true sound.
  Shared noise, the original array selection, reused times and
  repeated animals can all correlate the channels.

## Prediction, controls and sensitivity

1. In each date with both types of candidate compute D, recovery
   among channel-3 passes minus recovery among channel-3 failures.
   **Predict mean D ≥ 0.20** with dates weighted equally. Require
   at least three informative dates, ten rejected and ten passing
   unique candidates overall. Below that coverage call it inconclusive.
   At ten failures a change of two decisions is already 20 points
   within their group. No inference from independent clicks.
2. Require also at least 50% pooled recovery among passes and no
   more than 20% pooled **triggers** at a displaced query p+800
   samples (50 ms). Exclude sham queries within 64 samples of X_j
   and report their count. Missing controls or fewer than half the
   roster eligible make the test inconclusive. A failure of either
   gate with adequate coverage rejects the joint prediction.
3. Report dates, omissions of one date, landers, E/D, first and
   second paths, interpolation versus extrapolation, and pooled
   counts. Separate location and local audibility by also reporting
   the projection error (within 2 and 5 ms), triggers regardless of
   their final time, and a reviewer centered exactly at X_j. Test
   whether D survives comparing **second paths of E only**, since
   those local returns could dominate failures.
4. A harder alias control shifts p toward the next mark (previous
   for j=2) by half the signed predicted span of Y converted to X
   units, using the same affine map. Round once at the end. Exclude
   shifts within 64 samples of X_j. Report trigger rates and the
   fraction that would be credited to a retained flank within
   32 samples. For a perfectly periodic triple this lands exactly
   on another known mark. Check the effect of suppressing detections
   within 32 samples of **either** retained flank, also at the
   primary query. These are false identities for a particular
   missing target. They need not be false acoustic detections.
5. Independently reconstruct the primary counts with a second
   implementation, check finite-sample equalities for the projection,
   and report what the candidate and background selection still hide.
   Selection was shared with T-3326. This does not test recovery of
   events missing from both catalogues or supply an error rate for
   another field dataset.
