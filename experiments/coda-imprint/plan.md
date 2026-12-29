# How strong would a tag trace have to be to read the order inside one coda?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Question before fitting

[@gulldan's T-2648](../../discoveries/click-imprint.md) picked real over
reversed gaps in 65.26% of 48-click **search** trains, but found little
help for [paired coda attribution](../click-imprint/illustration.md).
[#3809](https://github.com/DenisSergeevitch/whales2human/pull/3809)
examines gaps between coda starts. Here fix even the two outer clicks
of a **single coda**. Can an additive pattern learned on ordinary clicks
read the order inside? And could this test even detect a planted copy of
that pattern at its original strength on those short schedules?

Exploratory, retrospective sensor comparison. I have seen prior results,
source layouts, tag counts and annotation counts. No fitting or new scores.
Use every sample in a defined window after observing the entire recording.
The endpoint is a recorder measurement, no forecast, recipient, behaviour,
new independent sample, or progress claim. Motion around the whole call
could mimic a pulse. Different click mechanics, clock errors or ambiguous
marks could hide one.

## Fixed inputs

Verify [S19A](../../SOURCES.md#s19a-retagged-deployment), retagged by
Assayag, Gero, Paradise and Diamant, aab40e2, and
[S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. v2,
against [these pins](../same-call/inputs.sha256).
Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt at the ledger digest (Marques supplement f35af43).
Credit DSWP and the annotation teams. Keep all inputs local.

One tag per date, 10 Hz. Use S06 and S429C sw14_106a, 114b, 119a,
sw15_061b, 078a, 085a, 090b, 091b, 097a, 100b, sw16_103a, 133a.
Drop year and underscore for S19A, e.g. sw106a. These avoid the
[skips and name collision](../../tools/known-faults.md) and 115b's
suspect attachment. All dates spent including other views, S01 and
reannotations. No pooling across sensors or tags to fit a pattern.
Follow [#3797](https://github.com/weals-theater/whales2human/blob/7612aa3d9bade4786d85058f0c8af927a7f01a84/experiments/pitch-clock/plan.md)
for dependence. On **all** S19A tags join dates transitively if tags
share their most frequent Focal 1 Name (skip blank or missing, ties by
first occurrence, no name gives no link). Treat equivalent date spellings
as one day by tag digits. A name is a warning about dependence.

Use [estimated wear](../behaviour-labels/deployments.csv) from on inclusive
through off exclusive, stop 106a at 30,000 s at latest as an extra margin.
Intersect with the file. Read only native A and M and fs, sample zero at
zero, with [s06.py](../../tools/s06.md), end repair. A constant axis
reflection on 114b cancels since we fit and score all three axes of a
sensor on the very same tag by Euclidean distance. No body angles,
pressure, absolute heading, TagOnTime, IPI or clock adjustment.
Drop a comparison if any required A or M window crosses those limits,
lacks a sample or is nonfinite. Stop on a missing file, changed hash
or rate other than 10. Use seconds. Intervals below are half open.

## Select marks

- S19A starts s are all finite nonnegative TsTo. End e at the sum
  of the first nClicks−1 intervals after s for integer counts 2–41
  and positive finite gaps. Otherwise use finite positive Duration
  or zero for a neighbour only. An anchor needs 4–12 clicks, each
  gap ≥.015 s, total ≤2 s, Focal 1 (target) or 0 (comparison).
  Drop if **any** other timed span on the tag touches [s−.01,e+.01].
  Exclude anchors marked Focal 1 on both sides of a
  [T-3074 pair](../../tools/coda-pairs.md), header line one. As a
  conservative screen for disputed assignments also exclude codaNUM2018
  in 7284–7288, 7452–7454, 7564–7569, 8533–8544, 8566–8573,
  8610–8626 inclusive ([#3809](https://github.com/DenisSergeevitch/whales2human/pull/3809)).
  Both roles are labels. No assurance of a direct path, sender, hearing
  or complete coverage, even with these screens.
- S429C sorted unique finite sss on that tag, both immediate gaps
  in [.5,1.5] inclusive in the uncut list. Require ≥1 s inside wear
  at both ends, >60 s from **every** timed S19A start on that tag.
  We use these as ordinary click candidates regardless of depth.
  Other animals and shared marks may occur. Split by floor(sss/120).
  Even blocks fit. In odd blocks use seconds [18,102) within block.
  Within each maximal uninterrupted eligible run (consecutive in the
  uncut list, same odd block), take disjoint groups of 24 from its
  start. Also score the first five of each retained group. Positive
  controls only. Within-tag calibration is intentional. No bound on
  clock error is known.

## Fit and test a signed trace

Linear interpolation on the grid −.25 through .25 s step .05, fixed
zero at the edges and beyond. For each training click use sample times
in [−.35,.35) from that click. Least squares of observed A on the nine
free triangular basis functions with a separate intercept and linear
slope per click and axis. Thus project **both** design and observations
off those two nuisance vectors per window, stack and solve for one
signed pulse per axis. Same for M. Require full rank and ≥500 complete
training marks. No adjustment to coda scores using fitted coda labels.

For each anchor or search group take samples in [s−.5,e+.5), from
half a second before the first click to half a second after the last.
Sum fitted pulses at listed times to obtain p. Do the same with the
gaps reversed to obtain q. Keep first and last exactly fixed. Remove
the within-window intercept and slope from p, q and the observed
vectors y, separately per axis. Let m=(p+q)/2 and u=(p−q)/2.
Prefer listed if the dot product (y−m)·u over samples and axes is
positive, equivalent to smaller squared residual. Count zero as half.
Treat norm(u) ≤ 1e−12 as an exact tie. Repeat on the same samples
shifted by −170 and +170 rows, without changing templates, average
the two scores. Require both shifts. On codas also move y by −1 and
+1 row separately. Offsets do not establish which order was produced.

**Known-amplitude control.** Use each ±17 s shifted A trace as the
same background b twice. Add αp or αq after projection, truth balanced.
Use αm at decision, fixed α in {0,1,2,4,8}. Derive and check the
exact threshold |b·u|/||u||² for resolving both placements, infinite
for an exact template tie. Report the infimum α to reach 60% mean
correct on Focal 1, using all thresholds and the actual date weights.
This is a best-case calibration for the specified shape and scale.
Nearby traces may include other calls or differ from motion at a coda.

## Decision

Give each eligible date equal weight, equal rows within role within
date. Require ≥5 rows in each role and ≥10 complete search groups on
that date. Require ≥6 such dates and ≥150 Focal 1 rows total or report
inconclusive. A useful transfer needs ≥60% actual Focal 1 A order
correct, ≥5 points above both shifted and Focal 0 scores and a positive
advantage over each after deleting any one linked group. Also require
the 24-click A control ≥55% and ≥5 points over shifts. If this control
fails the transfer test lacks calibration. Otherwise missing any margin
fails this level of transfer. Independently ask if α=1 reaches 60%
on the planted control. If it fails, a weak field result cannot separate
low sensitivity from a changed or absent trace.

Show magnetic results, five-click controls, date counts, date and
linked-group omission ranges, omission of 106a, 061b and 090b together
(attachment, click or posture concerns), and examples by source locator.
No click-level significance test. Check a direct residual calculation,
axis reflection, amplitude thresholds and planted orders. Replay with
`python3 -I experiments/coda-imprint/score.py DATA` where DATA has
S06/, S19A/ and S429C/. A stronger test would need separate source
labels, calibrated timing and a new deployment.
