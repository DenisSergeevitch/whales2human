# How little recorder drift could change a two-track forecast?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement audit
for [movement and hunting](../../theories/current/listener-summary.md).

Closest is [#3697](https://github.com/DenisSergeevitch/whales2human/pull/3697)
(six issues with no paired follow-up, including VAC2018-510 on 6 February
and 28 March 2019). Its first panel shares 40 files with
[#3419](https://github.com/DenisSergeevitch/whales2human/pull/3419).
On the latter's spent coastal records a simultaneous external sound bearing
could distinguish movement around the array from a common turn without a
third whale. Failing that, can a single constant rate per file on the scale
of *measured ship residuals* change enough observed signs to let pace gain
0.010 Brier points? Expect even the best such correction to fall short.
An attainable gain refutes robustness, never establishes that correction.

## Fixed forecasts

Read LOG, SOURCES, open PRs and #1062. Seen published scores, examples,
metadata and schemas, including [#3450](https://github.com/DenisSergeevitch/whales2human/pull/3450).
No new reserve, fit or clean test. Use the actual issued probabilities in
[@djsaijr's decisions.csv](https://github.com/djsaijr/whales2human/blob/f4d55ab69fbed74efd1e499e76fd1531ce7123fe/experiments/flank-pace/decisions.csv)
(SHA-256 be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5)
as data. [Original selection](https://github.com/djsaijr/whales2human/blob/f4d55ab69fbed74efd1e499e76fd1531ce7123fe/experiments/flank-pace/plan.md).
Keep HAT2018-381, HAT2018-501, HAT2019-378, JAX2018-511, JAX2020-495,
VAC2018-510 and WIL2018-504, the ADEON deployments in this sheet with
north and without a [known dead period](../../tools/known-faults.md).
No BLE, SAV, AEON, VAC2019-510 or WIL2018-379. No other outcome tables.
Check [hashes](inputs.sha256) from b91e538c66 under experiments/whale-minutes.
Use [T-2986](../../tools/whale-minutes.md) bearings with period verticals
and corrected HAT channels. Ignore old range, depth and speed errors.

Exactly one nonempty minus or plus gives A. Both first centres must
be ≤ T−150 s to allow five closed 60 s tracking windows at 30 s spacing.
On the shared 8/16 kHz file clock (offset 0), minute j starts at 60j
from file start, issue T = end of m. The sheet uses fit ≥70, day other
than other, ≥60 steady and 0.5 ≤ uneven <10, ≥12 clicks, positive
interval and bearing at m−1 and m. Nearest on each stable side 15–165°
apart in both minutes, ties by lower ID. Check the two probabilities on
history only. Wrap degrees to [−180,180), clip to [−1,1]. D is the
wrapped last bearing change divided by 2 then clipped. With signed
separation a = A minus B in m, p = .5 + .2 D_B + .1 D_A cos(a).
q adds .1 sign(a) times clipped log(previous interval/current interval)
of A divided by log(1.10). Controls substitute B's pace and reverse the vote.
Freeze predictions, including measured prior drift and shared course.
We audit labels only. No recalibration of the history.

Read B in minutes m+2 and m+3 (centres T+90 and T+150 s). Drop missing
row/bearing, then <12 clicks in either, then wrapped change 0 or −180°.
Check signs against the sheet. Use tenths of degrees and milliseconds.
Count losses by cue sign. Retain every remaining sign even in the stress
test. Show pairs of reciprocal forecasts at one moment separately and
the subset where a nonzero vote did not already agree with B's drift.
Whole-file quality, interpolations, echo screening and ≥25% copy removal
can use future sound. No live assignment, certain species, independent
identity, direct arrival, path, filter or masking bounds. Never infer
hearing, silence, causal order, body heading or even continuous tracking.

## External reference

Use only these seven deployments of [T-3158](../../tools/whale-north.md)
by @lemonleks, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by UNH and JASCO via NOAA NCEI with @abarsegov's array work and
[S3158N](../../SOURCES.md#s3158n-ships-near-the-recorders) AIS.
No projection from the AR40 departure. [T-3416](../../theories/current/ble-link-reliability.md)
found repeat selection unreliable. [T-3417](../../theories/current/ble-cruise-track.md)
and [T-3418](../../theories/current/ble-ship-coverage.md) concern navigation
coverage. [T-3420](../../theories/current/ble-departure-bearing.md) shows
why an earlier or later heading can miss. No transfer of heading between files.

* Join ship tables by recorder and UTC file start. Require agree > .65
  in ships-heard (five-second centres). Use ships.py angles with up from
  recorders.csv or latest applicable moved.csv row. Subtract north.
  Compare to clockwise atan2(east,north) of linearly interpolated
  ships-passed positions. Use t minus ships.csv clock minus
  .4 max(length,30)/max(.514 knots,2) seconds for an approximate
  antenna offset. Require AIS brackets ≤180 s apart, no extrapolation.
  Repeat with clock ±15 s as in [T-3294](../recorder-turns/plan.md).
* Require ≥8 observations per whole minute, first and last within 10 s
  of edges and gaps ≤15 s including across minutes. For each adjacent
  pair in a file, require all retained AIS ranges ≥3 km and predicted
  bearings spanning ≤5° unwrapped about the first (slow sightline).
  Require absolute wrapped heard minus predicted ≤15° throughout to
  limit wrong emitters. No pooling across files to fill a gap. These
  chosen continuity guards can censor large real changes. Count pairs
  and first failing guard. Take second minus first minute median residual.
  For an actual correction require this screen throughout m−1 to m+3
  (every adjacent pair, all three clocks) on the same file. Report
  corrected endpoint signs at each clock, abstain on ties or disagreement.
* Separately use all passing pairs at nominal clock as a stress scale.
  Take maximum absolute change per ship file then nearest-rank 90th
  percentile over files pooled, rounded up to 0.1°. Report by deployment
  and repeat at clock extremes. Require ≥10 files on ≥5 dates pooled,
  otherwise no empirical threshold. These residuals mix yaw, navigation,
  timing, noise, unknown hull location, tilt and propagation. They give
  neither a physical bound nor the yaw of another recording.

## What could this study detect?

For fixed measured targets compute exact attainable limits under a common
additive error r in each file, subtracting it **once** from every measured
B increment in that file ([#3667](https://github.com/DenisSergeevitch/whales2human/pull/3667),
[#3680](https://github.com/DenisSergeevitch/whales2human/pull/3680),
[#3687](https://github.com/DenisSergeevitch/whales2human/pull/3687)).
One degree per minute means one degree between centres. For |r| ≤ R
split at the observed increments, try every open interval by midpoint.
Exclude ties. At R=0 use observed signs. Check no half-circle crossing.
Show first R in tenths from 0 to 10° admitting +.010 and also R=0.1°
(table step), 1°, empirical R, and variable r by file-minute at empirical R.
Count individually reversible signs and joint sign patterns for reciprocal pairs.
Separately allow each endpoint bearing ±1° (scale from
[T-2229](../../theories/current/unseen-turns.md)), hence independent ±2°
increment slack, a **relaxation** ignoring shared endpoints. Report possible
sign losses with and without common error, no double randomization.

Use squared loss p minus squared loss q for increasing bearing. Average
cases within UTC start day then days within original block then blocks
equally, keeping all views together. Show block deletion range, dates,
individual misses and controls, without VAC (#3654) and without HAT2018-381
(lean). Recount independently. Require ≥10 scored blocks and both cue
signs ≥10 each for a robustness verdict. Otherwise descriptive only.
Even a win chosen with hindsight cannot test a listener effect. No biological
power, fresh replication or progress check. Run Python 3.11+ from root
with python3 -I experiments/flank-yaw/audit.py PATH_TO_DECISIONS.

27 December, implementation details before scoring. Group reciprocal pairs by
file, minute and unordered IDs requiring both directions scored. Give
the count with any change and the total reachable joint patterns summed over
pairs (each distinct sign tuple once per pair). For ship windows start at
nonnegative 60 s multiples in ships-heard up to the last observed minute,
including partial minutes subject to the same edge guard. Bracket by last
AIS time ≤ query and next strictly later, retaining last duplicate by input
order. Guard order is coverage, range, span, residual. Count a reversal only
if the interval extends strictly past zero. For first crossing at any grid point
report a witness file. For direct matches, a common corrected direction requires
agreement of all clocks. Use the same pooled stress radius in subgroup deletions.
