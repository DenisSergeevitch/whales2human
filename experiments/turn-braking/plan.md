# Does braking before the first mark predict the later dip?

2026-12-28 · @ormeilu with Codex · exploratory method audit for
[T-429](../../theories/current/stillness.md) · [movement guide](../../theories/current/listener-summary.md)
and [limits](../../theories/current/listener-map.md)

The closest study, T-429, found a dip both before and after the call on
recordings including all four dates below. If slowing is already predictable,
the derivative of rotation rate ending **before** the first mark should
reduce error in the next change beyond prior speed and activity, even when
the same derivative at earlier sham times helps less. Improvement only with
a centred derivative could come from the first second *after* the mark.
T-429 used trailing rates. The centred variant is my stress test.

[Turn continuity](../../theories/current/turn-continuity.md) tested direction
alerts and [T-3189](../../theories/current/ongoing-turn-innovation.md) found
no matched ongoing sweeps. [T-688](../../theories/failed/incoming-rotation.md)
tested source labels one second in. [#3953](https://github.com/DenisSergeevitch/whales2human/pull/3953)
tests path concentration. Here the contrast is incremental braking
information at the mark, without a sweep threshold. Published results,
the [beat comparison](../../theories/failed/return-clock-profile.md),
prior plans, the S01 schema and role counts were seen. No new scores or
movement samples inspected. No stages or fresh encounters at stake.

## Four reused views

Use [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues at 7228c8e
(CC BY 4.0 Zenodo copy), [S06](../../SOURCES.md#s06-depth-and-posture)
v2 prh10.mat (CC BY 4.0), SHA-256 per [manifest](../inputs.sha256),
and [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings)
[wear bounds](../behaviour-labels/deployments.csv) a0b49706…a4ee.
One 10 Hz view per date from the [T-3189 panel](../recheck-ongoing-turn-innovation/plan.md)
without a listed posture, mirror, compass or skip fault. These four avoid
the repeated FORK deployments. Keep all S19A reannotations, excerpts
and other tags on each date out. No independence by animal assumed.

| Date | S01 REC first six | S06 stem | on/off s |
| --- | --- | --- | --- |
| 2014-04-16 | sw106a | sw14_106a | 9925 / 30598 |
| 2015-03-26 | sw085a | sw15_085a | 0 / 34153 |
| 2015-04-07 | sw097a | sw15_097a | 0 / 23060 |
| 2015-04-10 | sw100b | sw15_100b | 0 / 33917 |

A is a local outside label (Whale > 1), B the recorder on the putative
wearer. No selected tag appears in the [duplicate list](../../tools/coda-pairs.md)
or disputed double-wearer pairs. Use no other table, calendar spelling,
later gaps, reply or silence screen. Use all finite starts on a tag across
RECs for history. Reconstruct marked clicks from TsTo plus successive
positive finite ICIs through min(nClicks−1,28), stopping at the first
invalid gap. Process by decimal TsTo then CSV line (header 1). Reject in
order other roles, another row's click in [t−0.10,t], then t less than
5 s after the last scheduled t. Schedule before sensor checks. An overlap
later can still be an echo or another call. No direct arrival, identity,
hearing or real-time detection claim. The first marked click is an
archive reference. Retrospective labels define the sample.

## Paired observations

Use t and t−12 s (earlier on the same tag, far enough for disjoint
windows within pair, no claim of silence). Index k = ceil(10x)−1 for each
origin x, time zero at sample 0, no drift or offset assumed. At each
origin require all samples k−50 through k of p, pitch, roll, head finite,
p[k] ≥ 2 m (annotation thins at surface), within [max(120,on+30),off−30)
seconds, avoiding false initial depth. Require finite angles through k+40
within the same bounds as a separate follow-up screen. Reject pair at
first failure in order real history, sham history, real follow-up, sham
follow-up. Do not select for later activity. Repeat all sensor operations
at k−5 and k+5 ticks with the same scheduled marks and call history as
timing stresses. Unknown propagation and instrument filtering prevent
these shifts from bounding biological order.

Write R(a,b) for log(1 + net degrees per second) from k+10a to k+10b.
Use shortest 3D rotation between poses (intrinsic ZYX with head, negative
pitch, roll in radians, as in [heard_call](../heard_call.py)), divided
by b−a before log. Predict Y = R(2,4) − R(−2,0), a change in net rotation,
not path length. Histories use only ticks strictly before x.

* Base columns are R(−2,0), mean of five nonoverlapping one-second R
  from −5 to 0, log(1+p[k]), (p[k]−p[k−50])/5 and counts of starts
  with Whale=1 and >1 separately in [x−5,x).
* Add signed backward derivative C = R(−1,0) − R(−2,−1), per second.
  Negative means braking. Separately add Z = R(0,1) − R(−1,0) instead,
  the same filter centred at k using future posture. Also fit base+C
  plus an indicator for the real origin. This oracle label asks whether
  knowing which moment is marked helps beyond the motion. It is not
  available from the sensors alone.
* Freeze later pose at k for every sample after k, leaving the true target
  and membership fixed. Recompute features and count changes (>1e−10)
  in C, Z and base. A change to C or base invalidates the audit. This
  checks our processing, not the upstream creation of S06.

## Decision and replay

Leave each date out in turn. Fit ordinary least squares with intercept
(minimum norm, no scaling) on all real and sham rows of the other dates
pooled, no test-day adjustment. Require full rank, all four dates with
at least five complete pairs each, otherwise inconclusive. Score mean
squared error within date and origin then average dates equally. Report
base minus augmented loss, percentage of base loss, dates gaining,
negative-C counts and loss there, real-case misses (absolute error at
least base), worst deterioration per date by CSV line (first on ties).
Give range omitting each test date from the average and refit without
the largest date (earliest on ties). No event-level inference.

Expect positive C coefficient in every fold, lower loss on marked origins
on at least three dates, positive mean gain there exceeding sham gain,
and positive real gain after dropping the largest date. Failure of any
retires this directional forecast here. Report Z separately even if it
wins. For the indicator expect negative coefficients throughout and lower
equal-date loss over both origins and separately real and sham. Otherwise
retire the additive cue rule. Check stability under both shifts without
changing the nominal verdict. Four reused dates cannot establish absence
of a listener effect (even four independent fair signs have one-sided
minimum 1/16). This audit only quantifies what pre-mark rate change can
predict and what later samples can change.

Run `python3 -I experiments/turn-braking/replay.py "$D"` with NumPy and
SciPy. Independently reconstruct nominal scoring with quaternion angles
and a second least squares implementation. Preserve misses and shifts.
