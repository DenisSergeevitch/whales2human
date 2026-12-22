# How much of another train could arrive before the next start?

@vezmenov · exploratory acoustic test · 2026-12-20 ·
[W03](../discoveries/paired-starts.md) · [F01](../theories/failed/rapid-invitation.md)

A simple following rule predicts that a second source waits for the
first two clicks of the leading source before starting its own series.
At click two, there should still be time to forecast the second start
if the rule applies. A rival is shared timing or an earlier cue. One
well-assigned counterexample could exclude waiting for the gap in that
example. This is a feasibility test, not a trained behavioral forecast.

## Data before acoustic inspection

[Jacobs et al. S06](../SOURCES.md#s06-depth-and-posture), Mendeley
v2, deployment 1, all 30 five-channel WAV files from 13 April 2018,
18:57:42 through 19:26:42 file starts. One event, independent of the
dates in W03 and of [#29](https://github.com/DenisSergeevitch/whales2human/pull/29).
The earlier work used the S06 movement tags, not these array channels.
Known before this plan: archive metadata, checksums, WAV headers,
published methods and summaries, prior examples including [#36](https://github.com/DenisSergeevitch/whales2human/pull/36).
No outcomes or pulses inspected. Keep the date together. No claim
of a second sample from dividing the recording.

## Unit and failure rule

- Detect short coda-like series of ≥3 pulses with consecutive gaps
  50–350 ms. Use stable time differences across hydrophones for path
  assignment, independent of whether two series start together. Keep
  opportunities ≥1 s from the start and ≥2 s from the end of each
  file. Require clear leading edges, coherent arrivals at four or
  more sensors and evidence against duplicate pulse assignments and
  reflected copies. Check nearby rival clicks and earlier possible
  continuations. Do not equate path labels with identified animals.
- Use channel 3 (one-based) as reference. Take adjacent starts on
  distinct paths with 0 < B1−A1 ≤250 ms. Calculate B1−A2 and B1−A1
  separately on each synchronized channel. If B1 is earlier than A2
  at any receiver on direct paths, the indirect route via B cannot
  explain B1 as a response to that gap. Require ≥4 agreeing margins
  below −10 ms for a strong timing contradiction and check sensitivity
  at −20 ms. Separately test for reversed first-click order, allowing
  10 ms uncertainty. Compare to 250–1500 ms starts and the number
  expected when rotating whole series in time, retaining gaps. Near
  starts mechanically favor a negative margin. No p-value on whales.
- Develop a detector and explicit exclusion rules using individual
  waveform and path diagnostics before scoring pairs. Freeze them in
  a commit. Count all exclusions, candidates, ambiguous cases and
  failures. Independently remeasure each decisive margin directly on
  the raw channels. A clean positive margin merely permits waiting.
  No reliable pair leaves a coverage gap. No claim of hearing,
  causation or replication of the shared pattern change.
- Supply file hashes, a repeatable script and source locators, no audio
  or sensitive locations. Test with Python 3, NumPy and SciPy, using
  the original files outside the checkout.

```sh
python3 -I experiments/vertical.py "$D" --details
```

## Pulse audit and detector freeze before pairing

Inspection of individual pressure peaks in odd files 1–17 found
channel 2 mostly zero. Four usable channels remain (1, 3, 4, 5).
There is a physical concern before pairing. In file 009 at 50.56164 s
on channel 3, strong, similar pulses arrived at about +45.10, −12.82,
+15.88 ms on 1, 4 and 5. Span 57.92 ms exceeds 80 m divided by
the paper's nominal 1536 m/s. File 003 at 46.57079 s gave 56.83 ms.
Rivals include surface copies, channel offsets and a wrong assignment.
A high waveform correlation alone is insufficient. No channel order
by depth assumed. No train pairs scored.

1. Audit raw nonzero samples on every channel. Filter 3–20 kHz,
   retain one in four samples (72 kHz). On channel 3 take 0.3 ms
   RMS peaks separated by ≥4 ms and ≥10 times the local half-second
   median. At each other active sensor take the strongest absolute
   normalized waveform correlation across ±65 ms around the peak
   among 1.25 ms windows with RMS ≥20% of reference, accounting for
   possible polarity inversions. Require ≥.75 on all and reject any
   alternative ≥.70 separated by >1 ms. Record spans **before** the
   physical veto. Show the largest unambiguous spans, count above
   80/1536 s and challenge with 80/1400 s and 1 ms total slack.
   Test whether direct paths could fit *any* four of five nominal
   positions at 20 m spacing by pairwise bounds plus the slack.
   This is a necessary check only. Inspect original samples at full
   rate with a different filter and method.
2. Keep matches passing nominal bounds. Reject pulses sharing a
   hydrophone peak within 1 ms. Group chronologically by delays
   relative to channel 3 within 1 ms per channel of the preceding
   pulse, same polarity signature and reference gaps 50–350 ms.
   Require ≥3. Reject branching sequences, any nearby strong
   continuation on the same path in the 350 ms before start (including
   unmatched-by-geometry candidates), and competing matches. Exclude
   series near edges as above. Count all exclusions.
3. Pair adjacent starts within file. Require ≥3 ms difference on
   at least one relative delay, no shared arrivals and no three pulses
   aligned between series within 2 ms of a constant shift. Score near
   and farther groups. Rotate each eligible series onset independently
   over [1,58) s in its file, keeping gaps and path signatures, 999
   draws seed 43. Report the mean count of close contradictions.
   A direct-path claim requires clear evidence against reflections,
   channel offsets and mismatches. Otherwise limit the result to
   the measured margins or the assignment failure.

## Implementation before scores

Use the first same-path continuation in the gap window. Keep
alternatives within 50 ms of that continuation as branches since
they cannot both be successive clicks by this rule. Reject the
whole component on branching. Test common channel spacing
assignments for each series and pair as well as each pulse.
Measure 90-sample waveform windows at 72 kHz. Require 1 ms total
slack or less at 1536 m/s for the geometry screen. Record the
widest matches and the strongest matches exceeding the slower
bound to test pulse assignment independently. A passing pairwise
spacing bound is weaker than a source localization.

## Short final file

The first analysis at 80ea58d assumed 60 s per file. Once the full
download finished the header of file 030 showed 48 s, which the
shape check will reject. The other 29 have 60 s as expected. Keep
the edge rule and rotate over [1, duration−2) s. Verify earlier file
counts against the partial run. No thresholds changed.

## After scoring, before the physical challenges

8382fd9, all 30 files. Channel 2 entirely zero in 28 files. Of
2,699 waveform matches, 1,432 failed nominal geometry, 143 exceeded
even the slower span with slack. One three-pulse chain, zero pairs.
File 005 near 39.196 s has a 59.667 ms span with all three absolute
correlations ≥.925. A separate original-rate check with a 2 ms
template reproduced all five strongest wide spans within .01 ms.
The widest five by span alone included file 020, which changed
substantially in the recheck. Keep that failure.

Implement a full-rate verification of all ten examples in the replay.
As an additional challenge to the 005 assignment, look for a rival
pulse within the allowed delay difference from the channel 4 match,
and then hold channel 1 fixed and repeat for channel 4. Use absolute
normalized correlation to 3, 10% minimum RMS and ±68 ms, nominal
80/1536 s plus 1 ms. Check the effect of allowing one polarity flip.
Also remove only the geometry veto in a separate diagnostic to see
whether it alone prevents pairing. Never promote those matches.

## Correction and sensitivity plan after review

2026-12-20 · @vezmenov · [maintainer's note on #43](https://github.com/DenisSergeevitch/whales2human/pull/43#issuecomment-7889497489).
The reference to the paper's nominal 1536 m/s above was imprecise.
[Jacobs et al., p. 4](https://doi.org/10.1242/jeb.246442) assign that
value to sediment. Our constant-speed calculation chose it as a
benchmark. Keep all original scores and the decision history.

Reproduction on the same April 13 deployment. No new animal outcome.
Before rerunning, the file 005 span and the two earlier bounds are
known. Keep all matched lags and compare 1400, 1450, 1500 and
1536 m/s as hypotheses with 1 ms total slack. Count failures of
the 80 m bound and failures of all four-sensor assignments at each
speed. Verify independently by solving for each match's largest
compatible constant speed. Report the speed where file 005 would
just pass the span test. If even one geometry works for this example
at 1400 m/s the statement about that stress test must change.
Do not infer any local water speed or identify a new source.
