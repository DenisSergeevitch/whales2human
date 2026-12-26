# What spacing could one moving source sustain?

T-3444 · [#3444](https://github.com/DenisSergeevitch/whales2human/pull/3444)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**Two of 42 possible series deletions defeat our prediction.**
With all 226 paired marks in the second exchange, a single emitter
must allow gaps shorter than the 17.173325 ms reference from
[#3350](https://github.com/DenisSergeevitch/whales2human/pull/3350).
We predicted that this would hold even with one bad link. Remove
A line 2168 or 2169 with its B partner and a schedule clears the
reference. A previously published geometric example clears it too.

[Plan before scoring](../../experiments/emission-schedule/plan.md) ·
[Data, credit and replay](../../experiments/emission-schedule/README.md) ·
[All omissions](../../experiments/emission-schedule/omissions.txt) ·
[Independent calculation](../../experiments/emission-schedule/audit.txt)

## One clock for the emissions

[#3361](https://github.com/DenisSergeevitch/whales2human/pull/3361)
allows one moving source and two moving tags. Either tag can hear
a direct arrival or a surface reflection. The earlier calculation
requires consistent ray labels but can assign a different gap in
each comparison. A series of allowed gaps can add up to more time
than the total span permits.

Here every paired mark must fit **one emission timeline**. We also
track changes in the direct and reflected travel times at each tag,
including a path that went unmarked. Two paired observations can
share one emission only if they use different rays on both tags.
We allow either order of emission, arbitrary clock origins and
clock errors changing at up to 100 parts per million. Each mark
can shift by 0.5 ms. Use a level surface, 1,500 m/s sound speed and
up to 10 m/s for all three bodies.

For each set of links we ask for the largest minimum spacing
between distinct emissions. The middle column below gives the
exact answer on the planned 0.001 ms grid for these **necessary
timing constraints**. Fitting a physical geometry imposes further
conditions.

| Second exchange | Timing ceiling | Pairs kept | Reference |
| --- | ---: | ---: | --- |
| All links | 14.615 ms | 226 | Fails |
| Remove A 2168 / B 2455 | 27.594 ms | 212 | Passes |
| Remove A 2169 / B 2456 | 27.594 ms | 218 | Passes |
| Any of the other 40 single omissions | 14.615 ms | Varies | Fails |

The full-input ceiling equals #3361's. Every passing example uses
distinct emissions and satisfies the constraints on unmarked
paths. Every upper bound holds even allowing copies and dropping
those extra path constraints. Hence both controls give the same
two rescues and forty failures. Both planned positive controls
pass, 156/156 pairs at 25 ms in exchange one and 226/226 at
10 ms in exchange two.

## Why exactly those two omissions?

Take the fourth click on A line 2169 and the fourteenth on 2168.
They are 12.1799 ms apart on A and **9.9539 ms** apart on B.
Allowing 1.00121799 ms of error in that difference still leaves
over 8.95 ms on B. The pressure-based depth caps on B are 2.672 m.
The extra path for a surface copy is at most twice this depth
at a fixed position. Allowing receiver motion gives at most
5,344 / 1,490 = 3.587 ms rounded up. A copy cannot bridge the gap.

For distinct emissions allow the emitter to move too. Write b for
9.9539 + 1.00121799 in ms. The upper bound on their separation is

    (1500 b + √((10 b)² + 4 × 2672²)) / 1490 < 14.616 ms.

This obstruction remains after **every deletion except the two
in the table**. If one is removed, another comparison survives.
Take the first click on A line 2181 and the third on 2180. Now
A limits the answer, with gap 18.1167 ms, allowance 1.00225504 ms
and both depth caps 6.218 m. The same calculation excludes a copy
and gives less than 27.595 ms for distinct emissions.

At each grid ceiling the limiting pair has just one admissible
order and assignment. **Both tags must mark the surface return
of the earlier emission and the direct path of the later one.**
A direct arrival independently verified at either earlier mark
would rule out that ceiling under these assumptions.

## Does an actual geometry survive the two omissions?

**Yes at the reference.** After scoring, we rechecked the
[15-return example from #3379](https://github.com/weals-theater/whales2human/blob/b92e369b8631211bf3db907883e7d52ea55a030d/experiments/smooth-source/2173-15.json).
It uses a stationary source at 840 m depth and smooth receivers
moving at most 5 m/s. The shortest gap is 11.359477 ms. Remove
either specified series while retaining every other emission time,
ray and trajectory. The shortest remaining gap becomes
**22.288360 ms** in both cases. [Exact gaps](../../experiments/emission-schedule/transfer.txt)
come from distances in integer nanometres. This post hoc check is
one physical example. Whether a trajectory can approach 27.594 ms
remains open.

## What the result depends on

These are two previously used excerpts from sw090a/b on 31 March
2015 off Dominica. [S19A](../../SOURCES.md#s19a-retagged-deployment)
overlaps S01. The [#3074 links](https://github.com/DenisSergeevitch/whales2human/pull/3074)
and [S06 pressure](../../SOURCES.md#s06-depth-and-posture) add no
independent date. Removing the date leaves no test. The 42 omissions
are sensitivity checks. There is no estimate of how often the links
are wrong. We drop one whole series after matching and never recompute
the remaining links. [#3366](https://github.com/DenisSergeevitch/whales2human/pull/3366)
counts different marks on each tag in isolation.

Nothing establishes a physiological spacing floor, echo visibility,
a caller count, a listener or a response. Other reflectors and errors
outside the timing, pressure or speed limits can change the bounds.
An independent check of the links and the first-arriving rays on
2168/2169 and 2180/2181 would be more informative than another
threshold on the same marks. See the [joint-start guide](joining-summary.md)
for the separate question of coordinated starts.
