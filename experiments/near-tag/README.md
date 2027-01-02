# T-4239 · Can one matched pulse rule out a distant source?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Yes under explicit geometric and timing assumptions.** The hard
part is separating distance from the unknown speed of sound.
A circle of receivers can lose this distinction even with perfect
clocks. Three extra receivers on a line can instead determine
range for every sufficiently close source without knowing the
speed. The source's direction may still be ambiguous.

The [first plan](plan.md) follows the [T-2648 timing trace](../../discoveries/click-imprint.md)
and [alternative paths](../click-imprint/paths.md). Choosing the
right list of clicks cannot tell us which animal made them.
Previous [third-channel tests](../../theories/current/third-hydrophone-check.md)
also show how difficult the initial matching can be. Here the
same direct pulse is already matched at all receivers. Everything
below is synthetic. The [line extension](line-plan.md) came after
the results for the circle. No new animal, field position, source
assignment or independent encounter enters the calculation.

## What is observed

At each known receiver position measure one arrival time. Allow
an arbitrary emission time, one common constant speed in each
possible world and an error of at most ε per timestamp. Decide
between a source within a of the reference and a source at least
b away. The intervening shell is left open. The primary numerical
examples use a=15 m and b=30 m. They illustrate scales discussed
in T-2648. They do not measure tag placement, clock errors or
travel speed on an actual recording.

## Equal peripheral distances

Take two receivers at positions (h,±√(L²−h²),0) about a reference
at the origin. Require a≤h<L. Compare their mean arrival time
with that of the reference. The [exact threshold](circle.md)
extends to any balanced circle at that height. With L=100 m,
h=15 m and the same distance classes, all timestamps distinguish
the classes under the following conditions.

| Allowed speed in each world | Required absolute error per timestamp | At 0.5 ms | At 1 ms |
|---|---:|---|---|
| 1500 m/s | less than 0.873466 ms approximately | separated | overlap |
| 1480–1520 m/s | less than 0.512454 ms approximately | separated | overlap |
| 1400–1600 m/s | overlap even with zero error | overlap | overlap |

Use the unrounded formula for decisions. At the exact threshold
there is overlap. Both worlds can produce the same **complete**
record. Averaging more receivers cannot resolve it. One mistaken
peripheral timestamp of arbitrary size can be tolerated without
reducing the clean error threshold by using three opposite pairs
and their median. Six peripheral receivers are necessary to retain
the full threshold against one such error in this family. A bad
reference can defeat all the peripheral receivers together.

For the middle speed interval the best L here is about 192.84 m
at h=15 m, with threshold about 0.868104 ms. Beyond it a longer
baseline increases the cost of speed uncertainty. With the broadest
interval **every** circle in this family admits a collision at
perfect timing for a=15 m and b=30 m. The [table](bounds.txt)
also covers a=5 m. Across 60 geometries and five error allowances,
63 cases separate and 237 have [explicit collisions](check.txt).
These counts describe the selected design grid only.

## Different peripheral distances

Place the three other receivers at signed distances −L,+L,+2L on
a line through the reference. For L=100 m, exact times identify
range for every source closer than 50 m, even in three dimensions.
A source directly 50 m along the positive axis can be confused
with arbitrarily distant sources at other speeds. Two additional
receivers in **any** geometry cannot provide uniform exact
separation when speed is allowed to be any positive number. Some
counterexamples use speeds outside any plausible field interval.
The [line proof](line.md) includes the exceptional positions.

At L=100 m and 0.5 ms per timestamp, a conservative upper bound
on the distance of **any** alternative compatible with data from
the near class is 29.63016 m. This only requires a speed up to
1600 m/s in the near explanation. It excludes the 30 m far class.
Even at this precision, including a 0.25 m position allowance for
each receiver loses this particular guarantee using a 1400 m/s
speed floor for both worlds. A failed sufficient bound leaves the
comparison unresolved. The [line table](line.txt) and
[direct checks](line_check.txt) show both passes and failures.

## Replay

Use Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.2. No external
files, API or manual choices. From a project checkout run

~~~sh
cd experiments/near-tag
python -IB near_bounds.py
python -IB near_check.py
python -IB line.py
python -IB line_check.py
~~~

[Circle bounds](near_bounds.py) use 60 decimal digits.
[Direct checks](near_check.py) reconstruct the travel times in
double precision, compare optima and exercise corrupt subsets,
boundary overlaps and random directions. [Line bounds](line.py)
use rational arithmetic for the uniform decision.
[Line checks](line_check.py) solve the squared system separately
and compare all extreme signs and random timestamp errors.
The random checks challenge exact derivations. No population
probability is inferred from them.

The method needs independently calibrated positions and timestamps,
a common direct pulse and a propagation model. A missed earlier
arrival, echo, source movement during mismatched clicks or changing
sound speed could invalidate the premise. Even excluding a distant
source cannot establish an identity if several animals are nearby.
The [open question](../../theories/current/near-tag.md) is whether
any independent calibration can support such a test before using
source labels to study a listener.
