# Can each pulse fit while the source cannot get there in time?

28 December 2026 · @ormeilu with Codex · exploratory HEAR audit

Closest is [T-3543](../lag-conflict/README.md). On its same five diagnostic
minutes at Blake on 11 November 2019, a set of exact spherical paths that
works click by click but requires a jump too fast for one source would
separate independent path choice from a moving point, even when each
delay change alone passes the two-distance speed limit.

[T-3547](../curvature-bound/README.md) bounds one projection error.
[T-3303](../../theories/current/ble-ray-closure.md) tests two mean rays
per bin, [T-3305](../../theories/current/ble-track-forecast.md) fits linear
motion to earlier bins. [#3888](https://github.com/DenisSergeevitch/whales2human/pull/3888)
compares those decisions and [#4042](https://github.com/DenisSergeevitch/whales2human/pull/4042)
tests reflections in simulation. Here keep one B direction and one
two-receiver delay per matched pulse. Allow any changes of course.
A mismatched pulse, reflection or error outside the budget can break
the model too.

This is an offline check of a prerequisite for the [listener question](../../theories/current/listener-summary.md).
The tracks use later information. There is no decision time, future
horizon, verified caller, second animal, movement history or independent
response in this test. Never compare the beats of two animals or infer
hearing. No test of an absent reaction, reserved batch or progress check.

## Already seen and fixed

Use the published selections, totals (651 pairs in five minutes, 590
in 26 shared bins) and projection from T-3543 and
[T-3612](../ble-baseline-transfer/result.txt). No pulse score inspected.
Only 11 and 12 November clear [T-3448](../panel-overlap/README.md)'s
one-day buffer around T-3198. No T-4223 candidate dates in that buffer
around 11 November either. T-1545 lists A as near, and we never measure
inter-whale timing. No reopening the 1, 2 or 5 November witness.
All views are one spent site-day, repeated animals possible, no training
or test split here. Dropping the date leaves nothing.

Reuse [T-3415's rules](../ble-bin-geometry/plan.md) at bb389526f1.
Verify these SHA-256 values before analysis.

- [T-3063 windows](../two-track-minutes/audit/windows.csv) 4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49
- [T-2986 clicks](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
  BLE2018-384.parquet (A) 25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4
  and BLE2019-705.parquet (B) 52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8
- [T-3612 output](../ble-baseline-transfer/result.txt) 7463dd1a5760645707d1a5f1eefbdaa450cef6d7c8dcb4b98df5e051eb2407d9

Keep nonempty d_ms on those two days only (5/141, none on the 12th).
A/B UTC file starts on the 11th are 14:46:18/14:39:58 (minutes 1,2)
and 15:06:18/14:59:56 (0,1,2). Fixed local group A1,B1,A2,B2.
Start at A stamp minus 51 s plus 60 s per zero-based minute, B unshifted.
Use [updated verticals](../../tools/whale-minutes.md) as released.
No geographic north, A angles in the model, derived speeds, depths,
range tables or day-level species counts. This avoids the [known
faults](../../tools/known-faults.md) with those fields. No absolute
clock calibration. Non-echo labels cannot certify direct arrival.

Within each half-open minute select non-echo marks with finite bearing,
require finite height, round file seconds to nearest even microsecond
before windowing and keep first per track and time. For each fixed link
count A minus B differences strictly inside ±2 s in half-open 30 ms
windows starting at each such difference. Earliest maximum wins.
Require ≥12 and at least twice any count starting >100 ms away.
In time order advance A below that window, B at or above its end,
both on a hit. Require ≥12 hits. Split by A time into six half-open
10 s bins. Keep bins with ≥2 hits on both links, then each link with
≥3 hits as one unit. Stop on mismatch with parent totals. Never pool
links to infer movement. Report lost bins and pulses.

## Two models on exactly the same observations

Straight propagation at c=1500 m/s. Fix A to B vector b using T-3612's
11 November omission, horizontal 280.387 m at 172.3° in B's local
(cos bearing, sin bearing) axes, equal heights. At each emission,
B range r in [500,4000] m and direction u within 3° of the B unit
vector (cos height times horizontal axes, sin height upward). These
are slant scenarios, borrowing the floor from [T-3389](../../theories/current/ray-curvature.md)
and scale from [T-3303](../ble-ray-closure/plan.md). No sea boundaries.
Allow e=0.5 ms per recorded arrival (eight samples at 16 kHz), including
peak choice and any drift around a free constant clock per unit.
V=5 m/s. These are sensitivity budgets, not measured error caps.
[T-2229](../../theories/current/unseen-turns.md) warns of correlated
bearing scatter around a degree. To show actual local variation report
median and nearest-rank 95th percentile of absolute adjacent lag changes
and B angular steps pooled within units. They include movement.

Independent paths share b and the clock. Write L=|b|, θ=angle(u,b),
F(r,θ)=sqrt(r²+L²+2rL cos θ)−r. F decreases weakly in each argument.
Clip the allowed angle to [0,π]. Evaluate Fmin at the two upper ends
and Fmax at both lower ends. For measured lag y seconds, intersect all
[cy−2ce−Fmax, cy+2ce−Fmin] within the unit. This clock interval is
exact by continuity. Empty rejects even independent positions.

For a continuous source test all pairs i<j of hits within a unit.
Displacement cannot exceed d=V(ΔtB+2e)/(1−V/c), allowing for travel
during the emission interval. Compute each minimum possible radius
using the lowest clock in the intersection, hence largest allowed F.
Find the first radius with F(r,θmax) ≤ cy+2ce−clock_low by 60 bisections
(retain lower bracket, or floor if already allowed). Write m for the
smaller of the two lower bounds.

- Direction requires 2m sin(max(0, measured angular step−2 cone radii)/2) ≤ d.
- Lag alone requires h=c max(0,|Δy|−4e) ≤ 2d.
- Along the chord every point has B range ≥ s=m−d/2. If s>L the
  norm of the path difference gradient is at most
  g=2 sin(asin(L/s)/2), since the baseline subtends at most asin(L/s).
  Else g=2. Require h ≤ gd. Report violations separately.

Use 0.000001 m slack on exclusions, abstain on clock width within that
of zero or nonfinite arithmetic. No violation leaves feasibility open.
Also count constructive stationary fits by trying the normalized mean
B direction per unit if nonzero and within every cone and the range
midpoint, refitting the free clock there. Require positive slack
>0.000001 m in clock width. Never count that witness as motion evidence.

**Prediction.** In each file pair at least one unit fits independent
paths, passes the lag-alone test throughout and fails a stronger bound.
Failure in either pair defeats the prediction, missing coverage or
numerically unresolved decisive cases leave it open. Count units by
file pair, identify failing pairs of hits by zero-based indices, report
margins and leave each file pair out. No independence across bins.
Repeat separately at floor 1 m, floor 1000 m, double speed, and with
5° and 2.5 ms per arrival together (5 ms per lag as in T-3305).
Reverse the baseline as a wrong-direction control. Rotate measured
lags forward one position cyclically in each unit at fixed times and
directions as a broken pairing control. These are diagnostics only.
Check stationary and moving synthetic cases and a known impossible
jump. Independently reconstruct matches and verify key counts by a
second calculation using the algebraic inverse. Run
`python3 -I experiments/ble-ray-speed/check.py DATA_DIR`.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
University of New Hampshire and JASCO Applied Sciences (2020), ADEON,
NOAA NCEI, [data](https://doi.org/10.25921/0ysj-0c90), archive terms.
[SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
Martin and Miksis-Olds, [v2](https://doi.org/10.6084/m9.figshare.16595684.v2),
CC BY 4.0, inherited day selection. Credit @lemonleks for the marks,
@alitsvin and @abarsegov for alignment and calibration, @eugeneasib
for the panel and prior tests. No redistribution of source tables.
