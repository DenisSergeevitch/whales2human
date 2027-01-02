# Can an image and a second submerged source time the same train?

29 December 2026 UTC · @wargoblin with OpenAI Codex · exploratory replay

This is a publication copy. It condenses the local plans for the
same-receiver and gain tests after the results were known. The local
order was a depth screen, a tilt challenge, four fixed cable examples
on 412/413, an extension to nearby fronts, a second root on **those
same receivers**, then a relative level test. At the last step the
signed waveform checks and missing-path searches were already known.
There is no prospective test here.

[Shared rhythm](../../theories/current/shared-rhythm.md) needs sources
that can be distinguished before timing is read as an interaction.
[Array identity](../../theories/current/array-identity.md),
[#960](https://github.com/DenisSergeevitch/whales2human/pull/960)
and [cable shape](../../theories/current/vertical-line.md) share the
deployment. [#5008](https://github.com/DenisSergeevitch/whales2human/pull/5008)
used a straight line. [#4923](https://github.com/DenisSergeevitch/whales2human/pull/4923)
also checks two roots on four receivers. Here the rival to an image
must be submerged and must keep the entire selected sequence on
one fixed, noncoplanar four-phone geometry. A direction measurement
could distinguish the rays even when their times agree.

## Unit and choices

One known minute, [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture),
Dominica, 13 April 2018, deployment 1 file 005, v2, CC BY 4.0,
[line 5 of the manifest](../vertical.sha256). Check its SHA-256.
The original search had access to the whole deployment. Replay only
one deliberately selected neighborhood. No split, held date, caller,
recipient, behavior, forecast horizon or biological count. Accept
the released sample alignment without correcting possible clock faults.

- Order-four Butterworth 2–20 kHz, forward and reverse over the minute
  at 288 kHz. Take every fourth sample starting at zero. RMS over 18
  decimated samples. Use SciPy peaks at least eight times the median
  RMS, spaced at least 144 ticks, strictly over 7,200 ticks from either
  edge. Recenter at the largest absolute voltage within ±11 ticks.
  Normalize 73-tick excerpts. Mark unsafe within 216 ticks of an
  integer second or on absolute PCM ≥32767 within ±144 native samples.
- Score the maximum absolute zero-padded cross-correlation at ±14 ticks.
  Match 3 to 4, 5 and 1 separately, within 18, 18 and 55 ms. Take mutual
  best scores ≥0.75, breaking exact ties toward larger peak indices.
  Index 3/4/5 matches from zero by peak order on 3, requiring safe
  picks and a 4/5 score ≥0.65. Joining 1 requires its safe pick and
  scores ≥0.65 against both 4 and 5. Safety follows mutual matching.
- Fix IDs 412 (A) and 413 (B) after inspecting the earlier screen.
  Include each seed and its neighbors 30–3000 ms away on 3 whose
  delays to 4 and 5 are within 1 ms of that seed's respective delays
  and to 1 within 1.5 ms. On native filtered 289-sample blocks require
  all six absolute correlations ≥0.75 at best lags within ±58 samples,
  positive triangle sign products and lag closure within three samples.
  Withdraw the example if that test fails. Within track, cluster
  adjacent marks ≤5 ms apart on 3. Use earliest and all choices of
  one per cluster. No inference that a cluster equals an emission.

## Time comparison

Use [the four frozen geometries](cases.json), coordinates in metres
with depth positive, phones 1,5,3,4, speed in m/s. Constant positions
and speed, straight rays, flat surface, unselected paths may be missing.
Each kept front has its own emission. Use the image of the underwater
point for A and the point itself for B. Times in ms relative to B/413
on 1. Keep the two specified emission times for 412/413 and for each
other front subtract travel times from measured times, then take the
midrange minus 1.5 ms. Every predicted minus picked time must lie in
[−4,+1] ms. No second fit for the competing world.

Solve the difference of squared ranges for another position with
one common range shift. On the straight line use a half-turn about
the chord. Reject negative ranges, nonpositive depth and a duplicate
of B. Check the original unsquared distances and all predicted times
after shifting every A emission by minus the range shift / sound speed.
Require agreement within 1 ns. Report the failed case, conditioning,
emission order, receiver tilt and close alternatives. A result on
assumed coordinates cannot establish the true cable shape.

## Test of gain after timing

For fixed scalar gains and isolated isotropic pulses decaying as 1/r,
compare the median per-pulse 20 log10(RMS_i/RMS_1) for A minus the
same median for B against 20 log10[(rA1/rAi)/(rB1/rBi)] on 5,3,4.
Use a 289-sample native window at each pick. Repeat with 577 samples
and with bands 2–5, 5–10 and 10–20 kHz separately. Test all cluster
choices and all single deletions of the earliest selection. Bound
ratios with all independent shifts of ±29 native samples, extremizing
the two channels separately. Keep every level and compare to the median
RMS of ten 288-sample blocks centered approximately 5–14 ms earlier.

Require the same closest model on 4 across all choices and deletions,
all three contrasts within 1 dB for that model and at least one rival
miss >1 dB even with shifts. This tolerance is an engineering choice.
A stronger claim needs agreement across bands. Inspect channel 2 over
[42,49) s. Failure of both predictions leaves the origin unresolved.
