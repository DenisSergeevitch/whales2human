# Can a call predict a departure from a pitch cycle already under way?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory, before scoring. [T-1793](../../theories/current/click-stroke.md)
found hunting gaps depended on pitch phase. [T-429](../../theories/current/stillness.md)
found a dip in turning before as well as after a social call.
[T-2033](../../theories/current/paired-evenness.md) tested smoothness.
[#3595](https://github.com/DenisSergeevitch/whales2human/pull/3595)
found posture correction changed the first-gap forecasts. All share
spent Dominica dates here. I have read those outcomes, tag metadata
and coverage. No new scores. See the [listener guide](../../theories/current/listener-summary.md)
and [clock question](../../theories/current/start-detection-guide.md).

A rhythm can predict which way the nose moves even if the last signed
movement and general vigour match. Does a rhythm fitted *before*
the first click predict the next signed swing better than history
summaries or the same cycle without phase? Does the order of the first
two gaps or how it interacts with that phase buy anything more?
Changing phase is distinguishable from changing amplitude in this test.
A single oscillation fit need not identify a tail stroke.

## Views, grouping and clock

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2,
digest and 22-tag list in [heard-call.sha256](../heard-call.sha256),
and all 14 S06 files with [time series and URLs](../coda-in-progress/inputs.tsv)
from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2.
Use the single tag listed for each date, no cross-view label transfer.
Drop 115b entirely (poor posture). Dates by tag, year + ordinal day:
14_106a, 114b, 119a, 15_061b, 078a, 085a, 090a, 091a, 097a, 100b,
16_103a, 115b out, 133a, 134a. Group dates linked through all 22 tags
in the digest list (including other views). For each use the most common
S19A Name among Focal 1.0 rows, tie by first row, tag itself if none.
Join matching names transitively as in [T-429](../stillness.py).
Do not use names as truth. S01, S04 where applicable, S429C, retaggings
and unused views cannot supply replication. No new independent sample.

Use [the shared reader](../../tools/s06.md) in 1e6b6164 with faults, end,
compass (blame acc) and posture, original sampling rates fs from file,
sample 0 at time 0. For attachment use [T-1632](../behaviour-labels/deployments.csv)
on_whale_s through off_whale_s with 30 s removed at both ends. Drop
any window crossing these limits, the file, any instant in s06.jumps,
a listed depth fault expanded by 1 s both ways, or 6432 s on 091a.
S19A and S06 share that clock skip. No offsets. Use only pitch and
depth, no magnetic headings. Read [faults](../../tools/known-faults.md),
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and current PRs. Full-file calibration is retrospective.

## One decision per eligible mark

Use S19A Focal 0.0 (putative other). Require at least three clicks
and each of the first two gaps in [0.015,1] s inclusive and finite.
Sort by TsTo then line. Do not deduplicate different marks in the
primary score. Time t is listed start. At click three, known offset
d = ICI1+ICI2, predict signed pitch change from t+d+2 to t+d+4 s,
degrees, positive for rising nose. Do not condition on any later
click or reply. Interpolate linearly in sample time. Use 120 pitch
samples in degrees at t−12.0 through t−0.1 by 0.1 s for the past.
For inputs use the same rule at 12.5 Hz. The last pair of bracketing
samples must both precede t. Take depth at t−0.1 and t−5.1.
Require finite values throughout the measured variables at query
points. Use [t−12,t+d+4] for the coverage guard, inclusive.
Individual callers, direct paths and the animal hearing a coda are
unverified. Echoes and tag motion could supply timing cues.

## Models and decision

For every call fit pitch by least squares to intercept, linear time,
cosine and sine at each frequency 0.08, 0.09, …, 0.30 Hz (T-1793 band).
Time is relative to t. Minimum residual sum of squares, lower frequency
on exact tie. Define C and S as pitch contributions in degrees from
the harmonic fit at t and one quarter cycle later (cosine and sine
coefficients). Let P be the harmonic change alone from d+2 to d+4
and Q the same after advancing that harmonic by a quarter cycle.
Use no movement after t in any predictor.

* H uses d, depth, signed depth difference over 5 s, mean pitch,
  last pitch minus that mean, last pitch minus pitch 1, 2 and 5 s
  earlier, pitch standard deviation and RMS first difference (both
  population measures on the 120 samples). Add count of all prior
  S19A starts in [t−10,t) on that tag and count of Focal 1.0 among them.
* A adds chosen frequency, amplitude hypot(C,S), fitted linear slope
  and RMS residual. F adds P and Q to A. No acoustic gap order yet.
* G adds log(ICI2/ICI1) to F and its products with P and Q, allowing
  pace change to alter continuation and phase. G competes with F.
  As a decoy rotate that log ratio forward by one call within each
  tag (most recent eligible ratio, last wraps to first), then recompute
  its two products with the original P,Q. This decoy alone may use a
  future ratio, solely as a retrospective control.

Fit each by ridge least squares leaving out the entire linked group.
Training weight per row gives each training group total one, then
equal weight per represented date within it and per row on each date.
Divide weights by group count. Center predictors and response by the
weighted training mean. Divide predictors by weighted training SD,
use divisor 1 below 1e−10. Minimize weighted mean squared error plus
0.05 times sum of squared slopes. Restore response mean. Pool squared
errors in the same hierarchy, including all held-out groups.

Primary claim: F saves ≥5% of MSE versus **both** H and A and has
positive saving against each on a strict majority of groups and after
deleting any one group and refitting. With fewer than five groups of
≥5 decisions each, undecided. Secondary, separately labelled: G saves
≥2% over F, beats the decoy and meets the same sign and deletion rules
against both. These practical margins are choices here, not perception
thresholds. A miss retires that prediction on this panel only. No
absence, independent confirmation, live-use or progress claim.

Check each date, group and deletion, one worst error, a second
calculation, and prefix isolation by changing every pitch sample at
or after t. Report separately (1) keep only the earliest passing
case then the next ≥18 s later per tag and so on, (2) drop all marks
with another listed start within 1 s inclusive on either side on the
same tag, (3) Focal 1.0 instead, (4) shift movement reads and
coverage tests ±0.5 s, and (5) swap P,Q for their values from a
fixed 0.19 Hz fit throughout, including fit statistics. No picking
the best version. Report coverage before scoring. Replay with
`python3 -I experiments/pitch-clock/score.py D`, where D holds s.csv
and S06/. Use independent matrix computations on the same inputs.

### Implementation note before any pitch scores, 27 December

Pitch differences take t−0.1 minus t−1.1, −2.1 and −5.1. Q advances
the phase by π/2. Bracketing samples are floor and ceiling, skipping
windows without a valid past. Convert pitch angles to degrees
before any fit. The shifted-read controls change only sensor times.
Use the natural log. Rebuild the decoy after any filtering. A zero
denominator makes a relative gain undefined. With 115b removed six
linked groups are possible. Refit after each deletion with the
remaining groups even when a sensitivity misses the coverage gate.
