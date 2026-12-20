# Can raw audio distinguish a shared change from a recording effect?

[T-85](https://github.com/DenisSergeevitch/whales2human/pull/85), @khakhulin with OpenAI Codex.
The [turn forecast](../theories/failed/pulse-turn-5s.md) is retired.
The [two-tag discrepancy](../discoveries/pulse-views.md) is known. I have seen
archive inventories, sizes and formats, the role cautions in #71 and #77,
and #83's overlap counts. I have not looked at waveforms or measured
their pulse lags. This is a measurement test. It cannot rescue the forecast.

## Can we locate the original audio?

Search [S07](../SOURCES.md#s07-wham-clips) version
`a2e5d6dd02fc60343e1288c33314e14e8b7aa5be` for the two selected openings
(S19A 3554/3555 and 3648/3649). Search stereo 120 kHz clips at least 1 s
long, a possible tag format. Use metadata to include all files large
enough for that PCM format. Look for all five prominent clicks fitting
the first view's cumulative times, each within 1 ms after alignment on the
first. Check reversed gaps and a conservative 2 ms search too. Require
both distinct calls and corroborating deployment information to assign a
pair. Unknown dates and overlapping clips preclude counting independent
observations. A miss says only that this search cannot identify the audio.

## Can two microphones disagree in a different recording?

[Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture) also supplies
the five-channel, synchronized 80 m array from 13 April 2018. Independent
of the 2014 and 2015 measurements, it offers a direct signal check.
Use minutes 001–010 for method development. Freeze inclusion, estimator,
decoys, sensitivity and decision rules before measuring minutes 011–030.
These are adjacent parts of one deployment, never independent encounters.

Test the strong assumption that a stable apparent pulse lag within an
opening means a change between openings should be visible across receivers.
Use synchronized waveforms and repeated click spacing to establish matches
independently of the lag. Require multiple clean pulses, a separate nearby
receiver control and a time-displaced decoy. Look for the same buffered
contradiction as before (≤0.15 vs ≥0.25 ms). Compare waveform support at
both candidate lags. Show all misses, support and coverage. A single
well-resolved example can contradict receiver invariance for the estimator.
Insufficient matched or unambiguous signals are inconclusive. A new lag
estimator cannot establish how earlier human annotations were made.

Keep files outside the checkout. Report only original analyses, locators,
checksums and summaries. Do not assign identity, hearing or intent.

## Pilot decisions, before scoring any six-click blocks

S07 search yielded no complete fit at 1 or 2 ms. In the first ten S06
minutes channel 2 was mostly zero, channel 1 sometimes noisy. The strong
clicks around 0.321 s of minute 006 showed multiple autocorrelation peaks
around 2.6–3.0 ms. Apparent changes could reflect which peak wins.
Clicks in this deployment include approximately half-second trains. Do not
call them social codas. Use two successive groups of three on a continuous
track as a controlled way to test the measurement, regardless of behavior.

Start with channels 3 (reference), 4 (comparison) and 5 (corroboration),
3–20 kHz third-order Butterworth filtering, peaks at least 8 times median
quarter-ms RMS separated by 10 ms. Independently match the leading sound
within 55 ms to both other channels (absolute normalized correlation ≥0.7).
Require coherent delays within 0.5 ms through six successive detections,
30–750 ms apart, with no reuse in another block. In each −1 to +8 ms
window take the strongest absolute autocorrelation in 1–7 ms, normalized
by total window energy. Require peaks ≥0.10 and within-triple range ≤0.30 ms.
Count a buffered disagreement between channels 3 and 4 if one absolute
median change is ≤0.15 ms and the other ≥0.25 ms. Check the third channel
separately. Score a time-displaced control, then freeze final details.

## Lock before files 011–030

Pilot 001–010 gave 240 blocks, zero blocks with channel 4 shifted by
one second, 20 blocks stable on both primary channels and **zero** changes
≥0.20 ms on either in those 20. Retain this exact rule. The absence of
large changes in this subset would leave invariance untested.

- Within each file, a causal third-order Butterworth bandpass on each
  channel, local maxima of 0.25 ms RMS at ≥8 times its median, 10 ms peak
  separation, first and last 10 ms guarded. Anchor at the absolute sample
  maximum in the frame. Match channel 3 to 4 and 5 separately by absolute
  dot product of unit-length 200-sample snippets centered on each anchor,
  allowing ±64 samples lag with zero padding. Choose the strongest within
  ±55 ms and require ≥0.70. If a receiver event is claimed twice keep the
  stronger claim. The shifted control seeks channel 4 one second late.
- In time order, start at each unused match. Append the next unused match
  30–750 ms from the previous, keeping both receiver delays within 0.5 ms
  of the first. Consume all six only on completing the block. No bridging
  file edges. For each click take the largest absolute linear autocorrelation
  divided by lag-zero energy from 1 to 7 ms in the −1 to +8 ms window.
  Use the pilot quality and change rules above. As sensitivity, keep the
  matches fixed and extend the right edge to +10 ms. Report all buffered
  discrepancies and whether the third receiver corroborates either change.
- Additional measurement test motivated by pilot waveforms, **before**
  counting individual peak reversals. Within the same six-click blocks,
  take clicks with peaks ≥0.10 on channels 3 and 4. Compare agreement within
  0.10 ms to rotating channel 4 by one click within block on identical
  support (require rotated peak ≥0.10 too). If peak lags differ by ≥0.30 ms,
  does each recording contain a local peak within 0.05 ms of the other's
  winner reaching ≥80% of its own maximum? Compare with 0.50 ms displaced
  locations, averaging the two shift directions, excluding positions within
  0.10 ms of the winning lag or outside the search. Count both directions
  and eligible pairs. Also count rank reversals persisting at +10 ms on the
  same clicks, with both winning lags within 0.05 ms of the originals.
  Require ≥3 such persistent examples across ≥2 minutes and a higher
  fraction than the displaced control to call peak competition a plausible
  explanation **for this estimator**. Print locators. Test sensitivity to
  deleting each minute. These times are clustered within one encounter.
  No inference about which features a whale uses or true physiological IPI.

## Release length correction

The first pass at `cbd18a3` reported files 011–029, then stopped on a
shape check before processing 030. Its checksum matches the release.
The final file contains 48 seconds, all complete frames. Check that exact
length and use the whole file. Compare the first 19 outputs byte for byte.
No change to any measurement or comparison. Treat the entire set as used.

## After scoring, challenge the control

The first 19 files reproduced byte for byte. The 20-file set gave 300
blocks but just 12 stable on both primary channels. None had a large
change in the primary window. In the longer window one block in 013
split. At click level 31/278 showed competing peaks, 25 persisting,
against 0/107 and 0/226 displaced targets. These recordings are spent.

The 0.50 ms displacement might move peaks to implausible positions. As
an exploratory challenge, keep the entire lag distribution of each block
on each channel. For every nonzero cyclic shift of channel 4 within six,
count mutual competing peaks on pairs passing the same quality and
separation rules. For each shift also compare the two counts on the
intersection of eligible reference clicks before and after shifting.
No pooling as independent events. A similar rate with neighboring clicks
would weaken the interpretation that the recording of a specific click
matters. Show heights for the first persistent example in file order
and report why the longer-window split did or did not qualify originally.
