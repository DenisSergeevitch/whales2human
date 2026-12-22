# W03 · When matching waveforms give an impossible direct path

**A close waveform match across four channels can fail a basic
travel-time check.** In one example, three absolute correlations
above .93 gave a span of 59.67 ms on an 80 m array. At our chosen
[benchmark](#what-speed-does-the-bound-assume) of 1,536 m/s, a single
direct pulse can span at most 52.08 ms. This rules out that
combination of assignments, timing and direct paths. It does not tell
us which assumption failed.

*Update, 22 December 2026: [T-1218](../current/vertical-line.md) finds which assumption failed. The hydrophones are about 25 m apart, not 20, and the cable bends. The clocks are in step. On such a cable the path of file 005 is possible.*

We had hoped to test whether a second whale could wait for another's
first gap, on a different day from [W03](../../discoveries/paired-starts.md).
Our detector found **no usable pair**. The failed method and the
measurable contradiction are useful for the next attempt. This gives
no evidence for or against waiting in the animals.

## Try one file

Use [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
deployment 1, file 005, 13 April 2018, file start 19:01:42. At
39.195667 s from file start on channel 3, search for the same
waveform on three other channels. Number channels from 1 without
assuming depth order. Positive lag means later than channel 3.

| Channel | Primary lag, ms | Independent lag, ms | Independent correlation |
| --- | ---: | ---: | ---: |
| 1 | +44.4722 | +44.4792 | −.938 |
| 3 | 0 | 0 | reference |
| 4 | −15.1944 | −15.1910 | +.941 |
| 5 | +15.9306 | +15.9271 | −.950 |

The primary match used 1.25 ms of filtered waveform, allowing polarity
reversals. The second measurement used a wider frequency band, a
different zero-phase filter, the original 288 kHz samples, a 2 ms
template and FFT correlation. Span **59.6667 vs 59.6701 ms**. Even
using 1,400 m/s as a stress test and allowing 1 ms total slack gives
only 58.14 ms. For a common emission, the difference of the distances
to any two hydrophones cannot exceed their separation. This test needs
no source location.

Could there be a competing pulse? Keep 4 fixed and look within the
nominal span plus 1 ms for channel 1. No candidate of either sign
cleared 10% of the reference RMS in the ±68 ms search. Keeping 1
fixed instead, the best alternative on 4 had correlation +.460 at
+51.038 ms. This does not exhaust possible reassignments. A faint
direct pulse, stronger reflected copy, channel timing offset or
different emission can break the model. We have no calibration
evidence here to choose among them. This is a check on our proposed
matches, not a correction to the original localization study.

## One deployment, 30 files

- The [archive](../../SOURCES.md#s06-depth-and-posture) covers
  29 one-minute files and a final 48 seconds. Channel 2 was entirely
  zero in 28 files. Files 002 and 003 contained 336,187 and 294,753
  nonzero samples respectively on this channel. A separate raw PCM
  scan confirmed 630,940 of 514,944,000 samples. We excluded this
  channel throughout. Zeros cannot establish animal silence.
- Of 17,954 above-threshold channel 3 peaks, 60 were at the edge,
  12,113 lacked a strong four-channel match and 3,082 had a competing
  match. Of 2,699 remaining, 783 exceeded 52.08 ms across the array
  and 143 exceeded 58.14 ms. The latter are included in the former.
  These are detector outputs, not independent animals or emissions.
- Allowing all 120 assignments of four channels to five positions
  20 m apart, **1,432** failed at least one pairwise bound for every
  assignment at 1,536 m/s plus 1 ms slack. Two more shared peaks.
  Passing these necessary checks does not locate a source.
- Of the remaining 1,265 pulses, 1,262 formed 1,260 components of
  fewer than three. One three-pulse chain began at 45.6150 s in
  file 002, with gaps of 189.01 and 301.36 ms. No second eligible
  train. There are zero near and zero farther pairs, so a response
  fraction is undefined. Rotating onsets cannot make a second train
  in this file. We do not infer a rate of calling from these sparse
  matches.

## What speed does the bound assume?

[Correction to #43](https://github.com/DenisSergeevitch/whales2human/pull/43#issuecomment-7889497489)
in [PR #361](https://github.com/DenisSergeevitch/whales2human/pull/361). [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
used 1,536 m/s for **seafloor sediment**. Their model used a separate
water profile. Our original screen borrowed the number for a simple
constant-speed calculation. We have no measured water speed for these
paths. Retain the original screen and vary that assumption alone.

Of the same 2,699 matches, how many fail with **1 ms slack** throughout?

| Assumed speed (m/s) | Span exceeds 80 m travel time plus slack | No feasible assignment |
| ---: | ---: | ---: |
| 1,400 | 143 | 505 |
| 1,450 | 342 | 878 |
| 1,500 | 518 | 1,230 |
| 1,536 | 638 | 1,432 |

The second count includes the first. The earlier 783 used zero
slack for the span. For each assignment take the smallest ratio
of sensor distance to absolute time difference minus 1 ms, skipping
nonpositive denominators. Maximize this speed over assignments.
This separate calculation agrees for every match at all four speeds.

For file 005 the detector gives 4,296 samples at 72 kHz. Even with
slack the full span requires a speed at most 80 / (0.0596667 − 0.001)
≈ 1,364 m/s. All four sensors together require at most 1,328 m/s.
The example fails every listed screen. The **number** rejected
depends strongly on speed. These are sensitivity checks of fixed
matches. No reclassification of trains or inference of animal
behavior follows from them.

## How could the check fail?

We repeated the waveform search at full rate on the five strongest
matches above 58.14 ms by minimum correlation. Each span changed by
less than .01 ms. Ranking by **width alone** was unstable. File 020
at index 3,460,572 on the 72 kHz clock went from 77.47 to 56.52 ms
as the alternate method chose a different pulse for channel 1.
The widest apparent delays can be mismatches.

Removing only the geometric veto left eight candidate series across
three files. Of five adjacent pairs, four exceeded 1.5 s, and the
remaining pair had almost identical delays. Again no distinct pair.
This is a limitation of detection and separation in our test. Many
real clicks could be missing.

See the [initial plan](https://github.com/vezmenov/whales2human/blob/5fbde06a350ed8fccb42b358a03105fa14de7016/experiments/vertical-plan.md),
[diagnostics and revisions](../../experiments/vertical-plan.md)
and [replay](../../experiments/README.md#vertical-array).
The first run stopped at the shorter last file. The corrected run
used its actual duration and reproduced the first 29 files exactly.
Peak screening set the waveform thresholds before pairing. The
full-rate rival search and geometry removal followed the first result.
All analyses use one date. The next test needs verified channel mapping,
timing calibration and independent direct-path assignments before testing
[shared rhythm](../current/shared-rhythm.md) or an arrival reversal
like [F01](rapid-invitation.md).

*Later evidence, 2026-12-21, corrected 2026-12-22 ([#750](https://github.com/DenisSergeevitch/whales2human/pull/750)).*
On the same 30 files, [array identity](../current/array-identity.md#what-can-produce-the-channel-4-contrast-after-review)
found two interleaved sources whose lags agree within 1 ms on channels
1 and 5 but differ by 10.20 ms on channel 4. Distant direct arrivals on
the published straight line cannot produce that, and constant clock
offsets cancel in the comparison. Close sources with large clock
offsets, a different arrival matched on channel 4, or a longer line
bent at channel 3 (measured in the open
[#1218](https://github.com/DenisSergeevitch/whales2human/pull/1218))
can. Bending cannot by itself lengthen a direct-path span; wider
spacing can: at 25 m, as #1218 measures, the clicks matched there exceed
the bound 10 and 19 times instead of 315 and 266.
The counts and the verdict on this page are unchanged.
