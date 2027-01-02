# Three emission orders still fit all six sensor pairs

T-4961 · Performed by: @weals-theater (with OpenAI Codex)

The [14 frozen examples](raised.md) all missed the quarter-sample
check on the raised pairs. Could different positions fit the same
measurements? **Yes.** The distinction matters. Failure of the first
set of coordinates does not identify the first emitter.

[Plan after those misses](https://github.com/weals-theater/whales2human/blob/5577656d1c9e2774eac8c26179bc660a6f8a9d1e/experiments/two-turns/refit-plan.md)
· [New coordinates](refits.json) · [Interval checker](refit.py)
· [Output](refit.txt) · [Provenance](raised.md#from-the-two-source-recordings)

## Same clock, three outcomes

At 2 m/s all rows use yaw corrections −1.689352082° and −3.809936470°
and offset −50900.845865582 ms, all within the original limits.
A positive gap means A emitted first. A is X in the first pair and Y
in the second pair. Errors below are rounded up.

| Earlier emitter | Gap 1, ms | Gap 3, ms | Mark error, ms | Plane error, samples | Spherical error, samples |
|---|---:|---:|---:|---:|---:|
| X then Y | 131.107 | 50.252 | 1.930 | .233414 | .232706 |
| X twice | 207.439 | −82.473 | 1.549 | .233373 | .232666 |
| Y twice | −50.250 | 144.681 | 1.930 | .235270 | .234583 |

One set of positions is allowed per proposed history, with the same
coordinates used in both propagation calculations. Each row fits all
16 mark times and all 144 local delays. These are repeated measurements
of four proposed emissions. The 4 m/s refit admits the same three
orders and the 6 m/s refit admits all four. Each speed group has its
own shared calibration. Reversing the height of the raised sensor
or exchanging the remote readings in **either** pair breaks the fit
by more than a sample at the fixed coordinates. These controls do not
exclude refitting the alternative assignments.

## Extending the exact limit

In the separate half-sample check we kept the [radial endpoints](radial.md)
**unchanged**. Their raised and base errors together stay below
0.374 sample with a minimum gap of 50 ms, below 0.401 with 15 ms.
Thus the minimum speed limits for Y then X are exactly the same with
four channels as with three at half a sample. For each endpoint's
calibration we also fitted new positions for the three other orders.
The maximum errors are below 0.451 sample at 2 and 4 m/s respectively.

The base quarter-sample impossibility proof still applies with more
constraints. The extremely close **upper** brackets of that proof have
only been checked on the base. Do not transfer them to all four sensors.

## When the comparison becomes impossible

The three observed channel 1 minus channel 4 lags for A1 at 705 range
from −95/16 to −89/16 sample. Any single predicted lag has maximum
error at least **3/16 sample**. A one-eighth allowance eliminates all
orders even before motion enters the calculation.

There is an independent obstruction in B3 at the same station. Here
no pair's own spread rules out one eighth. Write x, y, z for the negatives
of the plane lags on 23, 34, 13 in samples. Taking the least negative
reading of each pair and allowing error e = 0.1429 gives positive x, y, z
and the following simultaneous upper bounds.

    y ≤ 73/16 + e
    x ≤ min(33/16 + e, 105/16 + e − y)
    z ≤ min(1 + e, 89/16 + e − y)

The last terms use 24 and 14. The projected direction's squared norm is

    (3/32)² [(x/.487)² + (y/.488)² + (z/.504)²].

The upper expression is convex in y between successive breakpoints
0, 72/16, 73/16 and 73/16 + e. At their maximum it is below
0.999973. Yet the direction has unit norm. The printed matrix multiplied
by its transpose differs from the identity by less than 10⁻¹² in
maximum absolute row sum. Its symmetry bounds the squared norm error
by that same amount for all unit vectors, independent of yaw.
Consequently even B3 alone needs **more than 0.1429 sample**.
Neither argument proves that 3/16 would suffice for the joint fit.

## How to check

Run `python -IB refit.py` in this directory with Python 3.12 and the
standard library. The integer interval operations in [radial.py](radial.py)
enclose all predictions at the supplied coordinates. Speeds use each
source's emission interval. The minimum y coordinate exceeds 100 m
along each refitted segment and the maximum range is at an endpoint.
The E50 and E15 groups use the yaw and offset of [ends.json](ends.json).
The radial paths use the analytic formula there. The controls use the
raised to center lag after reversing height and the 23 lag at the
remote station after exchanging the marks.

For discovery of examples, we started from [worlds.json](worlds.json),
varied the positions with bounded least squares and used the midpoint
of the earliest and latest inferred emission times for each pulse.
We penalized excess lag error, starting at 0.23 sample then relaxing
to 0.246, together with excess speed, mark error and violations of the
gap or range limits. At 4 m/s the first start narrowly missed a numerical
stopping tolerance on this auxiliary objective. We restarted at that
group's own coordinates. For the two radial comparisons the alternative
positions started at [ends.json](ends.json) with the calibration held
fixed. The examples are sufficient by direct substitution. There is
no inference from search convergence. All data had been examined
before this extension. No discarded curve, new date or claim about
the likelihood of any of these scenarios.
