# Supplemental diagnostic before the tag scores

27 December 2026 · @weals-theater with OpenAI Codex

The [synthetic comparison](plan.md) worked. Before computing the
field scores, add a separate falsification check. Could the .21 m/s²
total acceleration bound in that construction even hold at the sampled
instants of the field comparison? A failure narrows the interpretation
of the example. It has no vote on either original prediction.

Use the corrected acc panel in the first plan. For each event inspect
its two post-turn endpoints (seconds +2 and +4 at the 10 Hz grid
origin). Also inspect all eight endpoints (−5 through 0 inclusive and
+2, +4) for that event and all its controls together. Take the nearest
native record sample at each index, halfway to the later sample, no
interpolation. Use the repaired Aw and Mw vectors with the same
corrections. Report missing vectors separately, dropping the whole case
for this diagnostic if any vector is nonfinite, zero or outside the
file. No extra movement or calling screen. The archived signals have
already been processed.

Grant noiseless directions and allow an arbitrary positive accelerometer
gain at every sample. Let b be the arcsine of the normalized dot product
of the two vectors, as in [T-1888](../../theories/current/dip-lag.md).
If apparent up must lie within an angle r of up then the true field
elevation must lie in [b−r,b+r]. Use r=arcsin(.21/9.81). Prove that
this interval clipped to [−90°,90°] is sharp at a single instant before
considering pressure. Intersect across each case. Count qualifying cases
for predictions 1 and 3 separately at −38° and at the **most favourable
constant elevation for each tag** and panel, picked to maximize the
number retained. Include endpoints. Verify by exhaustive endpoint
evaluation and ordered interval sweep.

The angle check can reject the assumed acceleration bound even with
these freedoms. Passing is insufficient for a path, actual instrument
calibration or pressure consistency. No field outcome has been seen
for these checks. We know the published dip summaries, the synthetic
rates and one raw sample's vector magnitudes on 061b.
