# Does sharing a movement trace help distinguish opposite responses?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method test

Closest is [#4034](https://github.com/DenisSergeevitch/whales2human/pull/4034)
after [#3973](https://github.com/DenisSergeevitch/whales2human/pull/3973)
on the **same six dates** below. With perfectly repeating curves a bounded
error can hide opposite ±.012 contrasts at about .0162 on their real
schedules versus .006 in isolation. If summation also helps on measured
backgrounds, the real schedules should recover both signs more often
than isolated calls drawn independently. Separating the injections but
retaining exactly the same background samples distinguishes summation
from sharing a moving baseline.

I knew the published results including [#2997](../recheck-belly-projection/README.md)
(+.116 roll after and +.117 before), [#3625](../roll-context/README.md)
(no isolated comparisons) and [#3721](../roll-return/README.md) (one
history match after recent own calls). See the [movement guide](../../theories/current/listener-summary.md),
[failed transfer](../../theories/failed/same-call.md), [weighted lead](../../theories/current/date-weights.md)
and [injection precedent](../../theories/current/injected-response.md).
Checked [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Only file structure, versions and published studies examined here before
this plan. No fresh encounters, training, reserve, claim about absence or
progress check. This estimates recovery under one specified law, neither
the minimax bound nor a live prediction of a whale.

## Data and clocks

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
Paradise and Diamant via DSWP, aab40e2 as retag.csv (link only), and
Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2 CC BY 4.0,
[pins](../same-call/inputs.sha256). Verify CSV and MAT hashes or pinned
byte ranges for fs, pitch and roll only. Sample zero at file start,
require fs = 10. Use the published angles together as **instrument
background** X = cos(pitch) cos(roll). Restrict to [attachment](../behaviour-labels/deployments.csv)
seconds [on,off). Group [all views](../../tools/encounters.csv), S01,
S28V excerpts and reannotations by physical date. No additional tags,
inferred dates, clock alignment or smoothing.

| Date | MAT stem before prh10.mat | Seconds | Other tag views bound to date |
| --- | --- | --- | --- |
| 2014-04-16 | sw14_106a | 9925–30598 | 106b |
| 2015-03-02 | sw15_061b | 0–26738 | 061a,c |
| 2015-03-19 | sw15_078a | 0–35538 | 078b,c |
| 2015-03-26 | sw15_085a | 0–34153 | none in register |
| 2015-03-31 | sw15_090b | 0–32423 | 090a,c |
| 2015-04-10 | sw15_100b | 0–33917 | 100a |

[Known faults](../../tools/known-faults.csv) include frame drift on
061b and 090b. Drop both together as a check. No pressure, mirrored
axes, known clock gaps or variable-rate tags needed. Missing surface
marks do not mean silence. Focal may reflect loudness, overlapping
rows may share clicks or echoes, local roles may mix sources. We grant
the final label at the last mark and shift it with the schedule. A is
only a putative other role at comparison anchors, B the recorded wearer.
No independent direct path, ear arrival, drift bounds, processing delay,
source or attachment verification. The shifts are designed displacements,
not estimates of propagation. Nearby actual calls and movement already
under way stay in the backgrounds, including any genuine response.

## Schedule

Copy [#4034's design](https://github.com/weals-theater/whales2human/blob/84002684f497bb4fa7635294eec87ff186fb56db/experiments/response-range/plan.md).
Select Tag sw plus the last four stem characters. Use exact decimals.
Start s = finite nonnegative TsTo. End e = s plus strictly positive
finite ICI1 through ICI(nClicks−1) summed for integer nClicks 2…41,
otherwise use positive finite Duration or zero for length. Typed means
trimmed guy_coda_type outside empty, unknown, na, nan, unclassified
(case insensitive). Assign every row to T for exact 1+1+3, C for any
remaining typed five-click, N otherwise, in that order. r = ceil(10e)+2,
b = ceil(10s)−52.

Recount comparison anchors in order. Require valid intervals and typed
five clicks, Focal 0, integer Whale ≥2 and integer Bout ≥0. Reject any
other same-tag span touching [s−.01,e+.01], then require samples 2b−r
through r+49 inside attachment. Keep only Tag × Bout × Whale cells with
both T and C. Require 2452 initial marks, 84 T and 34 C in 20 cells and
17 bouts. The common type contrast is identical in each cell so their
original smaller-arm weights normalized within date give it exactly.
**Estimate using all marks**, including unscored and own calls, assuming
transfer to them. To allow identical shifted coverage for all comparisons
retain only r−391 through r+441 inclusive within attachment with finite
angles throughout. Show lost rows and anchors. Report pairs of marks
with response windows sharing a sample and distinct occupied samples.

## Recovery

For k = 0…49 let h(k) = 1−cos(2π(k+.5)/50), zero outside. This smooth
pulse of mean one avoids a sharp step. For each date form three columns
by adding h at every retained r in its class (start .2 s after last
mark on the 10 Hz grid). Plant contrast a with coefficients (a/2,−a/2,0)
in units of gravity. Fit all three amplitudes without intercept by least
squares on **first differences** of the trace and the columns. Thus the
baseline for each sample is its previous value, including any earlier
injection. Include rising and falling edges, indices r through r+50,
once per time. Subtract fitted C from T. Report rank and stop inconclusive
on deficient rank or nonfinite estimates. No future samples enter that
baseline. Fitting the entire trace and granting labels is retrospective.

1. Shared. Keep the whole schedule fixed and read X at t+d for every
   sample t with a common d per date, all 60 offsets −39…−10 and
   10…39 seconds in integer steps. This breaks alignment while keeping
   movement intact and local. Use one shift per date per draw.
2. Isolated, same background. Give each mark a separate trace from
   r−1 through r+50 with only its own pulse but the exact same X samples
   as above. Stack differenced rows before fitting. This drops cross
   terms between pulses while keeping background correlations.
3. Isolated, independent. Same separate traces, draw d independently
   per mark from the same 60 options with replacement. This breaks
   background correlations in the draws without changing any marginal.

Compute the unplanted error for each design. Linearity adds a to that
error under an exact template. Check by actually adding both signs and
refitting directly. Report exact mean squared errors over offsets per
date, adding independent variances and squaring summed means for design
3. Show white independent increment noise gain (squared norm of contrast
weights) for comparison. Give dates equal weight, also report each
single deletion, omit FORK (078a,085a,090b) and omit suspect frames.
Report unshifted background errors separately. Never subtract them
from the shifted draws.

## What could this study detect?

Pair both signs on each background. A hit requires strictly positive
and strictly negative estimates respectively, equivalently |error| < |a|.
Ties fail. Primary |a| = .012 from #4034, also .006 and .024. Report
the fraction of no-injection estimates reaching ±.012 as false alarms
for that amplitude screen. This is the complement of paired recovery
under the linear model, not a significance test. Also clip X plus each
summed injection to [−1,1] before differences for the primary amplitude,
and separately move all injections one sample earlier or later without
moving the fit. Compare how often both intended signs return. Clipping
may change the actual amplitude.

Use NumPy PCG64(4034), 10000 draws. In table order draw 10000 uniform
integer indices [0,60) per date for designs 1 and 2, then a 10000 by
retained mark count array in CSV order for 3, offsets ascending. Reuse
indices for all contrasts and challenges. Report counts over all draws,
95% Wilson Monte Carlo intervals and paired differences with ±1.96
sample standard errors. These quantify simulation error only. Report
exact 60-shift counts where applicable, including a failure example.
No unreported resampling of failed draws.

Expect shared recovery ≥80% and higher than independent with the lower
paired interval above zero on six dates pooled, higher point estimates
on ≥4 dates and every deletion, and positive pooled differences for
clipping and both latency shifts. Otherwise reject that advantage for
this design. Call a date usable here if ≥48/60 shared offsets recover
both signs. Explain gains or losses via design 2 and the error variances.
No extrapolation to new animals. Rebuild the primary estimates separately
from source and test on noiseless series. Replay with Python 3.12 and
NumPy via python -I experiments/overlap-background/score.py INPUTS.

[Byte pins](ranges.txt) list file, suffix, zero-based offset, length
and SHA-256 from the official v2 archive. The catalogue hashes matched
the full-file pins. I downloaded only these fields for analysis.
