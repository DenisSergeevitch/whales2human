# Can two field sensors rule out smooth motion without a known gain?

@weals-theater with OpenAI Codex · 26 December 2026 · exploratory

[Source S06](../../SOURCES.md#s06-depth-and-posture) ·
[Three sign faults](../../discoveries/compass-repair.md) ·
[Timing check](../../theories/current/dip-lag.md) ·
[Shared receiver tracks #3461](https://github.com/DenisSergeevitch/whales2human/pull/3461)

## What is being tested

Can a receiver moving with acceleration at most **2 m/s²** supply
the tag-frame accelerometer and magnetic directions seen in the
two acoustic excerpts of #3461? That construction uses pressure.
Its different caller assignments share the same receiver motion.
This check cannot distinguish those assignments. It can reject an
added **sensor model**, even without knowing the accelerometer's
overall gain, the field inclination or how the tag was oriented.

The acceleration cap is a challenge from the acoustic construction,
not an established limit on whales. The point carrying the sensors
may move differently from a receiver or an animal's center. Assume
the same point when comparing them. No sender, listener, behavioral
outcome or forecast horizon. No inference from missing calls. The
acoustic labels select two intervals only.

Before this plan we checked #3461 and saw both intervals, the
accelerometer norm extrema and discrepancies from its proposed tracks
at unit gain. The second interval already fails the simple norm
ratio test on both tags. We have seen [#1888](../dip-lag/plan.md)
and [#1613](../../discoveries/compass-repair.md) on these sensors.
We have not scored the joint bound, robustness tests or control
blocks. No reserved observations.

## Conditional model and decisive comparison

Work separately in each window on one tag. A and M are co-oriented
three-vectors, with an arbitrary common rotation at each sample.
Let g = 9.81 m/s². Suppose a single unknown positive scalar converts
A to specific force. Its vector is a rotated copy of gravity plus
an arbitrary vector of length at most the acceleration cap, with
either sign convention absorbed in the field angle. The direction
of M measures the same fixed world direction after the same rotation.
Ignore magnetic amplitude in this instantaneous model. No offset,
axis-specific gain or machine noise unless specified. Treat poses
and accelerations at different samples as free. Passing this
relaxation does not supply a continuous trajectory.

Use q = |A|, d = M/|M|, u = (A·d, |A × d|) and θ = atan2(u₂,u₁).
Use radians in formulas. Report three necessary acceleration floors
in units of g.

* Norm alone N = (max q − min q)/(max q + min q).
* Angle alone D = sin((max θ − min θ)/2).
* Joint J = min_y max_i |u_i − y| / q_i in two dimensions.

Show why J is sharp for this relaxation by aligning the two vectors
in a meridian and completing a square. Give a feasible upper bound and
an independent lower bound from at most three supporting samples.
For any nonnegative weights λ summing to one on these, average the
squared losses and minimize the resulting quadratic in y.
Require a gap below 1e−7 in J. State numerical precision. Abstain on
unresolved comparisons within 1e−7 of a threshold. Check the decisive
cases again from the files with independent formulas. Test synthetic
rotations, gains, a three-point support, zero acceleration and filter
cancellation.

For the primary **conditional exclusion**, also allow a common
nonnegative unit-sum filter with all contributing orientations within
β = 10° of some rotation per output. Before an unknown common gain
per sensor, allow additive vector errors up to η = 0.01 of g and
of the constant field magnitude respectively. Bound the norm of every
underlying point acceleration by a = 2 m/s². This is an assumed
error budget, not a device specification. Derive a sufficient test
for rejection. With s = (1+cos β)/2, t = (1−s+η)/s, reject only if

    J > (a/g)/s + t + 2 sin(asin(t)/2).

The averaged rotation has singular values between cos β and 1.
Absorb s into the gains and use its orthogonal factor for both sensors.
For N drop the last term. Report both inequalities, including passes
that leave the physical model open. Predict both tags reject in the
second excerpt under this budget, not both in the first. Fail if
either prediction fails. Show the same results for (β,η) of
(0°,0), (10°,0), (0°,0.01), (20°,0.02), (30°,0.05) and the
separate thresholds at η=0 and β=0 for each joint result.
Demonstrate whether a universal positive lower bound is possible
with unrestricted rotations, unknown gains and disjoint nonnegative
averaging windows. Discuss negative weights and unequal filters.

## Inputs and direct challenges

Use Jacobs et al., S06 v2, [hashes](../inputs.sha256). Stop on
any different input. Check fs=10 and take zero-based inclusive
indices on 31 March 2015, Dominica, tag-clock samples at i/10 s.
These are the exact pressure supports from [#3461's selection](https://github.com/weals-theater/whales2human/blob/1f40b9eebd492abc9aa0df96c76952680ac11971/experiments/direct-worlds/plan.md),
also overlapping S01 and S19A. Read A and M, not the rotated Aw,
Mw or computed posture. Reject incomplete windows or nonfinite
or zero-norm vectors. Removing that date leaves no primary data.

| Excerpt | sw15_090a | sw15_090b |
| --- | --- | --- |
| 2092 | 123899–125283 | 109401–110785 |
| 2173 | 290703–291851 | 276206–277354 |

Repeat J removing each second in turn (group samples by floor(i/10),
including partial seconds, report minimum). Only seconds touching
a lower certificate need recomputation if the retained bounds are
given. Shift lookup of M by −1, 0 or +1 sample on the common
interior excluding the two endpoints. As additional smoothing
sensitivities recompute after successive disjoint 5- or 10-sample
vector means of A and M from each window's first sample, dropping
the final remainder. Do not infer the original filter from these.

Also test the **specific** receiver tracks in the three #3461 JSON
files. Use SHA-256

```text
9083c4d41ad8ac155f2da7e7fd310e153625ecc1b2592f907b93f5638db2b7ad  2092.json
acb220e08ceba15d80cbebd5ae3d068d90d49d24f3b4695321843d4d361544a0  2173.json
ef7ba927e40669dd40304c1229c498b327a30183054d05328d56a9730d6f0645  2173-third.json
```

Use tag a time in ms and map b local ms x to
29786908090383526662348837183541179206057099/20545125743756161823323224537000000000
+ x × 205450067768625183022964074073/205451257437561618233232245370.
Start at the last step_ms grid point at or before the earliest
mapped sample on either tag. For cubic segment j at fraction r,
linearly interpolate consecutive second differences of controls
j..j+3, dividing by step in seconds squared. Controls are in
0.1 micrometres and z is positive down. At every mapped index form
F_i = acceleration − (0,0,g). Report the least maximum force
norm error min_{k>0} max_i |k q_i − |F_i|| and a lower bound
on maximum angle error, half the maximum positive excess of
|θ_i−θ_j| over angle(F_i,F_j) across all pairs. The angle bound
follows from the spherical triangle inequality. These diagnostics
assume instantaneous, correctly timed readings.

## Reused control panel

Use exactly [#1888's panel](../dip-lag/plan.md). These 21 ten-Hz
files overlap earlier work. They are background checks, not new
replications. The six other S06 files are outside that panel.

* 2014 Apr 16 (106a/b), 24 (114a/b), 29 (119a/b).
* 2015 Mar 2 (061b), 19 (078a/b/c), 26 (085a), 31 (090a/b),
  Apr 1 (091a/b), 7 (097a), 10 (100a/b).
* 2016 Apr 12 (103a), 24 (115b), May 12 (133a).

Flip the first M component on 106b, 114b and 119b per #1613.
Flipping A instead gives the same norms and angles. Repeat without a
flip on those three as a control. Do not use the published heading.

Take nonoverlapping complete 120 s blocks starting at file time
zero. Use only blocks wholly inside [on_whale_s+30,off_whale_s−30)
from [#1632](../behaviour-labels/deployments.csv), SHA-256
a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee.
Exclude any sample within 30 s inclusive of the primary supports on
the same tag, or of the known skips at 6432 s (091a) and 16346 s
(078c). Discard the whole block for any such sample. Exclude blocks
with a sample in any interior [#1927](../../tools/s06.md) fault,
padding both ends by 1 s inclusive. In this panel the intervals in
seconds are 114a 11973.3–11975.4, 119b 1021.2–1021.3 and 2819.8,
078a 3999.1, 078b 3524.0–3527.6, 115b 7038.3–7041.6 and
7092.5–7095.4, 133a 29399.0–29399.1. Initial faults are outside
the attachment margins. Require finite p, A, M and positive norms.
Apply exclusions in that order.

Report J, N and D exclusion fractions for exact instantaneous data
and J and N under the primary budget. Also report how often J alone
rejects beyond both individual tests at the exact threshold.
Separate all blocks, wholly shallow (all p ≤25 m), wholly deep
(all p ≥100 m) and the rest. Compute fractions per tag, average
tags per date and dates per group, skipping empty cells and showing
denominators. Group Mar 31 with Apr 1, Apr 7 with Apr 10 in 2015.
All other dates are individual groups. Report equal-group averages
and ranges dropping each date or each group. Dates may share animals.
Show raw block counts as well. No independence or p-values.

If the upper budgets leave the result open, the next test needs
logger-specific filter coefficients, timing, orientation change
through each filter window and error bounds set independently of
the acoustic fit.
