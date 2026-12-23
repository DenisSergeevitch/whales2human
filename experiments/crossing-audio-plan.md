# T-628 follow-up · Can stereo audio separate the two explanations?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory
· [Earlier result](../theories/failed/marker-crossing.md)

One recorded pulse interval inside a click (IPI) was almost exactly
the gap to a competing mark. Did a measurement pick up the other
arrival? Or does a genuine sequence of pulses have that spacing
anyway? We will check for two distinct transients at the annotated
separation and for independent evidence of a repeated interval.
This retrospective audit has no response target or forecast split.

## Known beforehand

We saw the 70 timing pairs, 17 matches at .10 ms tolerance and
the selection and file-availability counts. The organizer knows
the case, its annotated timing and one source locator. Other work
has used the same excerpts. We have not scored these windows for
this question. Preserve all 70 including missing coverage.
Only 1/17 matches and 12/53 controls have candidate stereo excerpts
under the fixed rule. One tag, one day. No independent second tag
was verified for the match. Replaying an excerpt cannot verify
speaker labels or recover an absolute clock.

Use the unshifted [T-628 table](marker-crossing-plan.md) at
e3c816ce and all 219 [pinned stereo WAVs](lead-runs/clips.sha256)
from [S07](../SOURCES.md#s07-wham-clips). Retain the existing
mapping from the availability audit. Require unique lengths within
two frames of marked span plus 1 s for each overlapping call, both
targets inside each file, and two identical 50 ms blocks away from
marks at a unique relative offset within ±12 frames of the predicted
offset. Assume .5 s of padding on each side as in
[#133](https://github.com/DenisSergeevitch/whales2human/pull/133).
Check the actual analysis windows against the aligned second crop.
Never count a copy as another observation. Show any exclusions.
Neither whole continuous tag records nor calibrated source tracks
are available from those files.

## Lock the measurements before joining the answers

Use one crop per episode, both recorded channels, 120 kHz PCM.
Make 26 equal 80 ms excerpts, one at each selected close and
isolated mark. Jitter centres independently within ±4.5 ms and
shuffle names with a concealed seed. Publish the seed after scoring.
Keep pair identities, class, timing, expected IPI and the key out
of both acoustic passes. Freeze their output digests before joining.
These are two automated methods. Human annotation on independently
synchronized recordings would still be needed for attribution.

- A uses [stereo RMS peaks and consistent triplets](crossing-rms-plan.md).
  An analyst gets only the anonymous WAVs. Keep abstentions.
- B uses channel-wise waveform repetition. Fourth-order Butterworth,
  forward and backward, 3–30 kHz. Compute the absolute normalized
  autocorrelation of each 24 ms centre segment (demean, use the
  overlapping portions at each lag). Search 1.5–10 ms inclusive
  without looking up either expected interval. Require both channel
  maxima ≥.25, at least .05 above any alternative more than .10 ms
  away, and agreement within .10 ms. Retain the mean lag only if
  the same rule passes at 2–20 kHz and both means agree within
  .10 ms. Show raw winners even when abstaining. Correlation can
  lock to unrelated transients, repeats or reflections.

## Comparison after unmasking

First check timing directly, with no change to the masked scores.
On each channel take the strongest 13-sample centred RMS peak
in ±.75 ms of each annotated onset, using the 3–30 kHz filter.
Use the same flank baseline as A and require ≥6 times baseline,
a local maximum inside the search and no rail sample at the arrival.
Use sample positions, earliest tie. Compare the two arrivals' signed
separation with the predicted signed gap. Require distinct peaks
in the annotated order and absolute error ≤.10 ms on both channels.
Repeat at ±.40 and ±1.20 ms and in the 2–20 kHz band. Count a
robust pair only if all four versions agree and the measured
separation range across channels and versions is ≤.10 ms.
Describe the timing on each channel and the closest misses.
As a timing control, move the competing mark 15 ms farther away
in the same direction and repeat the main comparison.

Show matches and abstentions against both the close and isolated
IPI fields within .10 ms. Only for two accepted readings report
paired errors. Compare the gap with the isolated estimate as a
within-call control. Analyze the singled-out case separately from
all twelve controls, without a population claim or significance
test. A repeated period requires A and B to agree within .10 ms
and both to match the field. A robust pair alone supports the
timing coincidence, not contamination. A stable repeated period
would support a spacing rival, without ruling out another source.
If timing is unstable, abstain on the precise match. If either
method abstains, leave that remeasurement unresolved. Without
independent source separation we cannot declare an IPI wrong.
Report any post hoc checks separately. Verify key counts with
another implementation. Do not redistribute audio or raw tables.
