# T-3799 · Same sensor readings, opposite answers about a turn

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [#3799](https://github.com/DenisSergeevitch/whales2human/pull/3799)
· [Plan](../../experiments/magnetic-twist/plan.md) · [Proof](../../experiments/magnetic-twist/geometry.md)
· [Replay](../../experiments/magnetic-twist/README.md)
· [Listener guide](listener-summary.md)

**Of 456 comparisons, 87 can go either way** if we allow the
inferred force on the recorder to change by up to one hundredth
of gravity. Two ways of reading those same sensors even agree
on the **size** of that force and how much of it acts **vertically**.
They disagree on when the recorder turned less.

I expected at least one in four comparisons to be reversible after
accounting for repeated dates and whales. The result was **19.5%**.
That [prediction failed](../../experiments/magnetic-twist/result.txt).
Yet the reversible cases suffice to put a majority on either side.

## What an accelerometer leaves open

A recorder on a whale measures the local magnetic field and
acceleration along three axes. Imagine turning the recorder about
a line pointing along the magnetic field. Its compass readings
stay the same. The direction of gravity in the recorder changes.
A change in how the recorder is accelerating can compensate for
that exactly. A moving recorder can therefore give more than
one answer to the question *which way is up?*

A [small example](../../experiments/magnetic-twist/example.py)
uses the readings at each end of two turns. In one interpretation
the turn after a call is **5°** and the comparison turn **4°**.
In another they are **3°** and **6°**. In each interpretation
the force beyond the gravity term has size 0.00698 g at all
four endpoints and the same vertical component. Both account
for every reading. An exact rotation around a known field
direction is the freedom that makes this possible.

## Try it at real calls

[T-429](stillness.md) by @lazarevtill found a dip in turning
2 to 4 s after some calls, and a dip before calls too.
[A sign repair](../../discoveries/compass-repair.md) by
@abarsegov changed one verdict.
[Alignment](dip-lag.md) and [tag mounting](frame-qc.md)
are further issues. Suppose alignment and calibration were
given. How much would a two-sensor turn comparison still depend
on separating gravity from other acceleration?

On the same Dominica recordings we built **new, disjoint**
comparisons. For each eligible coda credited to another voice
we sought a moment 10 to 60 seconds away on the same tag,
with similar earlier turning, depth, vertical movement and
recent calling by the wearer. Each comparison uses two blocks,
each from 4 s before to 5 s after its reference time. No two
blocks on a tag share samples. Other voices can be missed.
The match requires no nearby *mark* by another voice at the
comparison moment. It cannot establish silence.

Measure the **net angle** between the two orientations 2 and
4 s after each reference time. It can miss a turn out and back.
This is a study of the tag. We used its own axes, a different
match and a different statistic from T-429. These numbers cannot
correct its scores.

## What the readings permit

Take as reference the vertical direction requiring the least
additional force at each sample, given the field direction and
its estimated inclination. Allow the residual force vector to
**change from that reference** by at most ε at each sample.
This changes which way the recorder might face without changing
what it recorded. The reference itself needed a median residual
of 0.0203 g at the four endpoints, sometimes as much as 0.200 g.
The budgets below describe sensitivity. They are neither measured
sensor errors nor probabilities.

| ε in units of g | Pairs reversible | Weighted share | Possible share turning less after the call, extremes |
|---:|---:|---:|---:|
| 0 | 0 | 0% | 50.54% |
| 0.005 | 43 | 7.64% | 47.18–54.82% |
| **0.010** | **87** | **19.46%** | **42.58–62.04%** |
| 0.020 | 188 | 42.00% | 32.35–74.35% |

Each linked group has equal weight, then each represented date,
then each pair. We had 20 contributing tags, 13 dates and six
groups. At 0.010 g **two complete assignments reach opposite
extremes of the panel score**. For every
one of the 87 ambiguous comparisons I found opposite small twists
about the field that reverse the ranking. The residual force
length and vertical component agree point by point between
assignments. All earlier inputs are unchanged. The other **369**
comparisons keep their order even with freely chosen twists
inside this budget.

* On S19A line 3335 the reference turns are 7.60° after the call
  and 6.30° at the comparison 14 s later. Opposite assignments
  give 6.63° against 6.77° and 8.67° against 6.08°.
* On line 3234, 4.19° against 32.30°, the smaller turn after
  the call survives by at least 26.78°.
* Omitting any group left 18.0–21.8% reversible and still allowed
  a majority either way. Already at a budget just above 0.001145 g
  the full-panel extrema straddle half. This reflects a near tie
  at reference. Even at zero budget, **omitting one group**
  can change which side leads.
* Repeating at 4 to 2 s **before** the reference times gives
  24.74% reversible at 0.010 g. This ambiguity needs no response
  to sound.

## Which further measurement would help?

The calculation fixes the field direction, fits one inclination
per tag and allows a change in inferred force at each sample.
It does not enforce the measured depth trajectory, a fixed tag
mount or how a swimming whale can move. Two assignments can
agree on vertical acceleration and both be wrong for the measured
depth. The examples establish what these two sensors alone leave
open. They do not establish two feasible whale trajectories.

A synchronized gyroscope on a firmly mounted tag would give
an independent angle over each block. On new encounters, first
check whether its turns fall inside bounds calculated blind to
the gyroscope. A turn outside would challenge the budget or
sensor assumptions. Within the ambiguous pairs, the component
of rotation about the field is especially useful. Only then test
a listener forecast against its own past motion and shared activity.

[Sources, exclusions and checks](../../experiments/magnetic-twist/README.md)
· DSWP recordings retagged by Assayag et al.
([S19A](../../SOURCES.md#s19a-retagged-deployment)) and motion
data from Jacobs et al. ([S06](../../SOURCES.md#s06-depth-and-posture)).
All dates previously studied. Neither individual callers nor hearing
are verified.
