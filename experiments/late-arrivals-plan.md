# Does a late click on another path delay a return?

@vezmenov · [T02](../theories/current/array-pace.md) · 20 December 2026 UTC.

[#410](https://github.com/DenisSergeevitch/whales2human/pull/410)
found no two eligible paths on drifters 23–28 even before
checking another recorder. It also showed how a changing echo
can defeat the two-device check. Try a single stereo array
on drifts 18, 21 and 22 with a new guard against that failure.
A might cause B to delay its next click. An echo or a detector
missing B in a crowded scene can create the same pattern.
Test only what is predictable at the receiver. Hearing and
individuals are unknown. Unlike [#205](https://github.com/DenisSergeevitch/whales2human/pull/205)
and [#411](https://github.com/DenisSergeevitch/whales2human/pull/411)
the trigger is an actual late arrival relative to B's expected
beat, without requiring alternation.

## Sample and timing

Use the NOAA [PASCAL archive](https://doi.org/10.25921/nbme-wn64),
Keating et al. 2018 and [Adrift](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9).
These stations supplied paired paths in [#285](https://github.com/DenisSergeevitch/whales2human/pull/285),
a direction test. This selection favors active conditions. I
have seen names, size, marker counts and results on other files
including the September 4, 5, 9 and 23 files there. Set aside
those four dates as development. Reserve all other dates in this
selection. They may also overlap earlier work at other stations.
Do not count neighboring files or separate channels as independent
encounters. No new audio inspected yet.

Take all stereo FLAC files at those stations with ≥25 Pm markers
in nominal seconds [0,60), excluding all prior #285 and #410
recordings. Expect 39. Score only for B's last click ≥60 s into
the file and complete coverage through B+1.52 s. This avoids
selecting the test outcomes with the activity screen. Keep quiet,
ambiguous and unsupported dates visible. No substitutions.

Use #410's local stereo detection, tracking and timing. Require
four regular arrivals per path. Reject lag proximity, shared
marks and echo copies as there. In addition, reject paths where
any ordered triple on A matches any ordered triple on B up to
a constant delay and a linear stretch from .98 to 1.02, with
≤3 ms residual range. This is a conservative stress test for
a moving echo, not a physical limit. Compare also without
this additional veto. Keep the latest qualified A in the h
before cutoff for each B, where h is B's median of three gaps.
Cutoff B+.8h rounded to a sample. Require no B return by then.
Issue 20 ms later, count returns in that processing interval
as already in progress. Predict the first unambiguous same
polarity B return by B+1.5 s. Count missing, ambiguous and
already started outcomes separately.

## Frozen comparison

Own averages h and B's last gap. Shared adds one eighth of
A's second minus first gap. Add 20 ms if A is less than .25h
old at cutoff. Compare to Shared, Own, repeating B's latest
gap, h, subtracting 20 ms instead, always adding it and
adding it when A is at least .75h old. Primary score mean
absolute error in milliseconds, pooled within each date then
equal weight across scored dates. Give each date, file and
missing-case bounds ±20 ms for warned cases. Rotate the warning
mask independently within file (999 rotations including possible
identity, seed 415), preserve the forecasts and outcomes.
Report omission of each date and station.

Require ≥10 warned and ≥10 other cases on each of ≥3 reserved
dates spanning ≥2 drifters. Require ≥2 ms saved over Shared,
lower error than every other comparison, positive on omitting
any date and station, and rotation tail ≤.05. Retire on adequate
support and nonpositive gain, otherwise inconclusive on any miss.
Do not tune on reserved dates. Independently reconstruct the
trials and errors. Test the changing echo and two-source controls
from #410, verify assigned lags at native rate and check Pm
support using a shift fitted on the first minute only. Inspect
timing around damaging cases for competing arrivals. A clock fit
cannot identify an animal. No raw material or positions in Git.

## Details before scoring

The 13 dates include four development and nine reserved. Compare
triples mapping A into B time. Require the interval of possible
slopes to satisfy all three pairwise differences with error
≤288 samples at 96 kHz. A common time translation is unrestricted.
If a later candidate fails this gate an earlier valid A may still
qualify. Report such changes. A return already arriving during
processing is excluded from missing-case bounds. For all other
failures after a cue, include them in the denominator of the bound.
Use the local synthetic view in #410, with time origin moved by
60 s after detection. Check the first-minute marker clock as in
#285, ±500 ms in .5 ms steps using peaks within 3 ms, retaining
literal and ±.25 and .50 s decoys. This does not select trials.

## Development results before the remaining nine dates

The additional veto took the moving copy from 53 scored cases
to zero, leaving 33/34 and 48/49 in two-source controls.
In 19 new files there were 1,112 scored cases on four dates.
Date mean error in ms was 66.529407 → 66.605426 versus
64.354370 repeating B. Savings were positive on the 4th and
5th and negative on the 9th and 23rd. Without the additional
veto there were 1,119 scored, 66.401976 → 66.468307. A separate
implementation confirmed the histories and every trial.
No change to the forecast or the support requirement.

For assignment diagnostics require all nine native lags to
agree within 25 µs, as for #285. Also report when all nine
correlations have the same sign, the lags have the same sign
and magnitude of correlations ≥.85. Check the A trigger and
B return for Pm timing support separately and together. Use
the 1–59 s first channel clock fit from #285. Check a stricter
challenge to attribution among warned cases. Look for an
earlier unassigned first-channel peak in B's lag gate between
issue and the chosen hit, with waveform agreement ≥.60 and
second-channel power ≥5 times background, ignoring secondary
correlation peaks. Treat any such earlier candidate as an
alternative return for a sensitivity bound. Do not select
parameters on the outcome.

## Empty reserved sample, then a different survey

The 20 new files across nine reserved dates contained 260 regular
histories. 142 outside the scoring window, 29 early returns,
89 without A, zero scores even without the moving-copy guard.
Retain that result. The sample cannot settle the forecast.

Test the unchanged timing rule separately on [CCES 2018](https://doi.org/10.25921/dyh7-sb91)
using [Simonis et al.](https://doi.org/10.25923/w5xx-jz73)
Tables 1–2 and section 2.2.1, and the same Adrift compendium.
I have read [#279](https://github.com/DenisSergeevitch/whales2human/pull/279)
and seen listing and count summaries. That PR measured pace
changes and found two-path returns on drifts 4 and 17. Take all
other files at those drifts with ≥50 Pm markers in nominal
[0,60) s. Higher first-minute activity requirement than PASCAL
to enrich for joint coverage. Exclude every file in #279.
117 additional files, 15 dates, same SM3M #3 recorder on two
deployments. The new survey is independent of 2016, not of
other studies on the same 2018 dates. No audio inspected yet.

Resample 256 to 96 kHz by 3/8. Keep the lag search and impose
an additional bound of 9.1 m / 1450 m/s on accepted stereo
candidates before assigning any history. Give all scores, plus
the subset where every lag is negative and at least the 20°
declination delay for a vertical 9.1 m array at 1500 m/s.
This mimics a field screen under assumed channel order. The
instrument may tilt. It cannot certify whale identity. Keep
the three-date and two-drift support requirement and use only
this new survey in its own score. Do not mix it with the
development or empty reserved sample. Report each drift's
contribution and the effect of removing dates used by #279.
No further tuning for this transfer.
