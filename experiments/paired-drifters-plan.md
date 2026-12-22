# Do late clicks on a second path predict a delayed return?

2026-12-20 UTC · @vezmenov · [T02](../theories/current/array-pace.md).
Follow [#285](https://github.com/DenisSergeevitch/whales2human/pull/285)
and [#279](https://github.com/DenisSergeevitch/whales2human/pull/279)
with two simultaneous stereo recorders. Check if another path
clicking just before the expected return of a regular train
forecasts a delay. A whale might space its clicks away from
a companion. A detector could also miss a nearby return, the
two arrivals could be an echo pair, or the paths could represent
unrelated animals too far apart to hear each other in time.
Forecast at the hydrophone. Unknown propagation and clock
offsets preclude interpreting the lag as a reaction time.

## Sample before listening

Use NOAA SWFSC [PASCAL](https://doi.org/10.25921/nbme-wn64),
Keating et al. (2018) and the [Adrift compendium](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9)
from #285. I have seen station separation summaries, names, file
sizes, time and marker counts. I already examined other files on
these dates in #285. I have not examined the new audio or matched
individual clicks across these drifters.

Take all pairs within each group of drifts 23–25 and 26–28,
distinct drifters, nominal 120 s files overlapping ≥30 s with
at least one Pm marker at each station in the intersection.
Exclude files in the #285 manifest. Counted 18 intersections
across 31 new files on 25 and 28 September 2016, 17 intersections
on the first day. Recheck using actual lengths. Keep the nominal
sample even if no marks remain, truncate to common time.
Do not treat neighboring files, views, markers or deployments as
independent replicates. Use 25 September for development and
hold out the 28th (one intersection). No tuning for the last day.

## Forecast

Use the stereo detector and regularity and echo screens in #285
with frozen thresholds. A history needs four clicks, 0.30–1.30 s
gaps with max/min ≤1.5, stable correlation sign and no competing
attachment. Call the path with the latest completed history B.
Let h be the median of B's last three gaps. At .8h after the
last B mark, include cases with no B return observed by then.
Allow 20 ms for processing each detection. Require another regular
history A ending in the preceding h, separate as in #285.
Warn if its last arrival is within the final .25h before the
cutoff. Forecast the first subsequent return in B's lag gate
by 1.5 s after its last arrival. Abstain on no follow-up,
competition or polarity change. Count all such cases.

Predict B's next interval by h, by repeating the latest,
and by halfway from h toward the latest (Own). Shared adds
one quarter of the difference of the penultimate A gap from
its three-gap median, excluding the timing of the latest A
arrival from that trend by using only earlier gaps for its
reference. Add 20 ms to Shared when warned. Compare the opposite
change, a constant addition and an adjustment triggered by
the first quarter instead. Score mean absolute error in ms,
by date then equally across dates. Report warned misses,
per-file support, dropping one file, earlier changes already
visible, and rotations of warnings within file. Count each B
once per file. Never pool viewpoints as independent behavior.

## Guard

First forecast separately in each file within the union of
paired coverage. Then ask which histories can be recovered
on the other recorder without reusing any mark. Compare the
last four arrival times after an unknown common shift, enforce
consistent local lags within each recorder, and require a unique
match. Compare to deliberately time-distorted history and
shared-echo controls. Freeze timing tolerance, multiplicity,
and all details of the score before inspecting audio.
A retrospective filing or second receiver check never enters
a real-time forecast. No species or identity from Pm alone.

A lead requires ten warned and ten unwarned cases per date
with both trains verified on the other recorder, ≥2 ms saved
against Shared, beating Own, median and latest on each date,
and better than 95% of rotations. Retire on adequate support
and no gain. Otherwise inconclusive. Require new independent
encounters for confirmation. Independently reselect the files
from timestamps, recheck lag assignments and count all losses.
Keep all raw data, positions and intermediate detections external.

## Details before audio

Use #285's exact 96 kHz tracking functions, resampling by rational
ratio if required. The forward processing margin remains 20 ms.
The data cutoff is B+.8h rounded to the closest sample. Issue
20 ms later. A ends in (cutoff−h, cutoff], with latest qualifying
A chosen, and is late if its age is strictly less than .25h.
The early control uses age ≥.75h. Baseline clarification:
use the penultimate A gap less the median of the two gaps before
A's last arrival (the two available gaps), times .25 added to
Own. No B-gate arrival up to cutoff. Count a detected return
in the following 20 ms as already in progress, not a forecast.
Condition on a *detected* unambiguous return. Require common
nominal coverage from the earliest click of either history to
B+1.52 s within one paired intersection. Count once for each
local B, choose the longest intersection if more than one,
then smaller second station. The primary evidence is the
subset with both paths matched on that same second device.
Report unverified cases separately.

At the other recorder enumerate all local regular histories.
Require each corresponding pulse's offset relative to the file
clocks to be within ±12 s, and the range of the four offsets
to be ≤12 ms. This allows kilometre-scale travel and clock
error as well as a few ms of drift across a train. The two
paths need not share an offset. They must pass the same
between-path separation screen on each device. If a local
history has more than one candidate reject it. As a control
displace the third arrival of each query by +70 ms only,
leaving the other recorder intact. Also count matches over
all local regular histories in paired time. Show how often
source sharing might survive a looser echo screen. Check for
echoes using controlled copies. Verify stereo lag measurements
by a separate native-rate calculation. For each file rotate
the warning mask by an independently chosen circular shift
including zero, 999 repeats, seed 410, pool cases within date.
Score missing-case limits by ±20 ms. No parameter tuning
on the second date. Keep the two dates separate even if
only a subset of the verification is possible.

## First-day outcome and assignment challenge

On 25 September there were 92 regular histories. Two lacked
coverage, five had returned by cutoff and 85 had no A. None
of 90 got an independent four-click match. No comparison of
forecast errors is possible. No forecast changes for the 28th.

An extreme discrepancy merits checking. The 06:13:28 file at
station 26 has two primary peaks but 242 Pm markers in paired
coverage. At station 27 the 06:13:50 file has zero peaks. Check
whether marked times carry detectable energy at either native
channel without the stereo and 18× gates. As in #285 fit a clock
offset in ±500 ms on the first half, but use median energy
percentile at the reported arrivals (local 0.3 ms peak in ±3 ms,
relative to other nearby peaks) with ±.25 and .5 s controls.
Also check the timing on neighboring devices to see whether
file labels or delay conventions could explain this. Report
weak cases and avoid inferring that a missing pulse means no
whale or that a better match elsewhere proves a label swap.
Use a within-station holdout for clocks with support spanning
both halves. If marks occupy one half only, fit odd and test
even as a separate descriptive check.

For a more generous bound count any simultaneous pair of
regular histories irrespective of echo status and any single
four-click match on either available remote in nominal overlap.
Also search for pulse-pattern agreement on the original Pm
markers alone at the same tolerance. Compare regular sequences
with the deformed third-arrival control. No relaxation can
change the original result. Retain all sparse stations and
verify the two other files before drawing conclusions.

## A marker train worth checking, after the second date

The later day has six regular histories but still no A. The
independent loose screen found three four-mark Pm alignments
in *one* earlier pair at 17:45 on 25 September, stations 24
and 25. The 25 markers trail the 24 markers by 3.141–3.145 s.
The stations are roughly 5.7 km apart according to the first
positions. One shared train is plausible. This is post hoc.
Neither nominal file gives a strong same-station held-out
energy result with the original ±500 ms search. Some instrument
logs have different per-channel lengths and fractional starts.
Do not infer a corrected absolute clock from them. Check for
a larger error before writing these recordings off.

Use the 17:45 pair only for the added waveform challenge.
Fit one shift per channel for the 24 timestamps and separately
the 25 timestamps, testing ±10 s in 1 ms bins with ±2 ms
tolerance, median percentile as before. Use the first half of
the timestamps of each selected set to fit. Compare the second
half (only timestamps ≥11 s from both edges) with nearby decoys,
and check if the two sets imply the same correction after
allowing for the 3.14 s difference. Search separately on the
other drifter. Check timing of all distinct Pm matches in
the overlap under a linear delay from the earliest to latest
of these four-mark alignments. Test deliberate shifts and the
effect of collapsing Pm marks within 20 ms. Give a propagation
bound using 1450 and 1500 m/s, nominal positions only. No
change to paired eligibility. This diagnostic can support
shared detection, never a response on its own.

## Large offset diagnostic

The wider fit on the 17:45 pair found −2460 ms for both channels
of 24 and −4012 and −4152 ms on 25. On 24 the remaining 21
marks had median local percentile .9975 on both channels,
versus .3375 and .4555 at the filename clock. On 25 the second
channel got .9915 versus .4722 on 26 test marks. The first
channel's different peak could be a reflection or unrelated
energy. Do not equate any fit to a true UTC correction.

Independently count transients within 3 ms of these times versus
±250/500 ms controls using a 6–24 kHz zero-phase filter, local
100 microsecond power maxima, at least 8 times the preceding
250 ms median. Check both channels of 25 at both offsets.
Separate calibration and remaining marks. Check whether the wider
fit is consistent across the other files by plotting the offsets
against recorder time. Keep this exploratory. Any clock model
using these results requires new observations. Count all 20
collapsed marker matches again with integer arithmetic. Show
how a single shared source can transfer rhythm without a second
whale.
