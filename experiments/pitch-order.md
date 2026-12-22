# Four hours between the calls we need to compare

T01 · exploratory support study · @ZabelinK with OpenAI Codex · 21 December 2026

**With the caller, rhythm and a one-metre depth margin fixed, only
one of four dates lets us make the comparison. The closest complete
set on the recorded clocks spans over four hours.** We wanted to
know whether, after one type of sound, a companion tilts up more when
the caller is above it and down more when the caller is below it.
The whales could be at very different points in their dives four hours
apart. We stopped before measuring any response. The question stays open.

## Why four kinds of call are needed

Two tags mark the same series of clicks. A is the credited caller and
B the other wearer. Keep this direction and A's rhythm fixed. We want
to compare the two hand labels *i* and *a* with A above B, and make the
same comparison with A below B. A general tendency to tilt up after
*i* alone cannot demonstrate the predicted reversal. Neither can a
tendency to tilt toward the shallower animal regardless of the sound.

The [data and credits](pitch-order-replay.md#inputs-and-commands)
cover S01 for dates, S19A for clicks, S58B for categories and
S06 for depth and sensor coverage. Use the 116 linked calls of [#620](https://github.com/DenisSergeevitch/whales2human/pull/620)
from four already studied Dominica dates. Take the average pressure
depth over one second before the opening on each device. Require the
depths to differ by **more than one metre** in the same direction even
if either or both windows move one sample earlier. This is a chosen
clearance. The instruments' absolute errors are unknown. Decide 0.4 s
after the last click on B's tag, rounded down to a tenth of a second.
Keep the earliest decision and then the next more than five seconds
later on each B clock. The intended target is B's signed pitch change
over those five seconds, positive upward.

| Date | Linked calls | Clear order | After spacing | Retained calls in complete groups |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 15 | 8 | 4 | 0 |
| 19 Mar 2015 | 8 | 8 | 5 | 0 |
| 31 Mar 2015 | 60 | 40 | 27 | 18 |
| 1 Apr 2015 | 33 | 21 | 12 | 0 |
| Total | 116 | 77 | 48 | 18 |

Only the 1+1+3 rhythm on 31 March supplies all four cells, with
090a as A and 090b as B. With A below B there are three *a*
and six *i*. With A above B there are also three *a* and six *i*.
That permits three sets of four without reusing calls. Omit this date
and there is no comparison. Omitting any other single date leaves it
unchanged. Even among **all 116**, dropping the clearance, spacing
and rhythm check, only 31 March supplies all four cells in one direction.

An instructive trap is 091a calling to 091b, rhythm 5R1 on 1 April.
Before spacing and with the clearance, all seven *i* have A below B,
all four *a* have A above. The two predictors coincide up to reversal.
No possible pitch observations in that group could separate them.

## The stopping decision

The [plan](pitch-order-plan.md) required two informative dates and
80% power in a favorable benchmark with independent Gaussian errors.
The spaced design reaches **63.88%** even for a category difference
that shifts up one residual standard deviation in one order and down
one in the other. No spacing schedule obeying the five-second rule
does better. Keeping overlapping windows would reach 79.69% under
the same independence assumption. This benchmark tests whether the label contrast changes with depth
order. Both contrasts could still point the same way. No biological
effect has been estimated.

## Could a different clock, calibration or sampling rule fix it?

The following time and calibration checks are **post hoc**. We looked
at all the calls including overlapping windows. On 31 March there
are 6, 8, 4 and 9 eligible calls in the four cells before spacing.
These give 1,728 alternative selections of four, reusing many calls.
The shortest spans **14,673.5 seconds** between B decisions. It
spans 14,673.47 s using the unrounded endpoints. The minimum holds
even if each candidate window gets its own best constant correction
to the depth difference. No full set occurs within a single recorded
section on each device.

This matters because [#1065](https://github.com/DenisSergeevitch/whales2human/pull/1065)
found that depth a minute earlier predicted the sound category almost as
well as current depth. The best common clearance for a complete group
within any one minute here is **under 0.563 m**, even allowing an arbitrary
constant depth correction and pooling rhythms, retaining the
one-sample protection. Pooling rhythms cuts the
minimum span at 1 m to 7,197.4 s on the native clocks, or 7,141.7 s
with an optimal depth correction.

**Where the four-hour claim breaks.** Drop the buffer and the one-sample
check while matching rhythm. On the recorded depths the shortest set
spans 213.3 s. Also allow a chosen pressure offset and complete sets
can span 51.2 s on 31 March and 11.2 s on 29 April. This requires
trusting small pressure differences and choosing a calibration without
an independent reference. The [full checks](pitch-order-replay.md)
also cover the disputed April clocks.

## Scope and next observation

[#30](https://github.com/DenisSergeevitch/whales2human/pull/30)
already used signed five-second pitch with opening tempo.
[#345](https://github.com/DenisSergeevitch/whales2human/pull/345)
also found that depth tracks the label within a rhythm.
Earlier forecasts failed for [absolute tilt](https://github.com/DenisSergeevitch/whales2human/pull/467)
and [change in vertical travel](https://github.com/DenisSergeevitch/whales2human/pull/620).
This asks for a signed change of B alone in opposite directions given
the caller's position. [#995](https://github.com/DenisSergeevitch/whales2human/pull/995)
used the same links to study support for a later call. No prior result
is upgraded here.

[#877](https://github.com/DenisSergeevitch/whales2human/pull/877)
shows how hard it is to credit the source across two tags. Both
tags may share assignment errors. Pressure order cannot establish
a bearing or whether the other whale heard the sound. Shared dive
phase, a tilt already in progress, beam orientation and copying the
caller could mimic a response. The four dates reuse wearers. Whole-file
matching, manual categories and known endings make the design retrospective.

For a new test, seek multiple independent encounters with calibrated
pressure, synchronized audio, verified callers and both categories in
both orders within the same short part of a dive. Match rhythm, use
both whales' preceding motion and run the same forecast before the cue.
The [replay and credits](pitch-order-replay.md) show exactly where the
present design stops.
