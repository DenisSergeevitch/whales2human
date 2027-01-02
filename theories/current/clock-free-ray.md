# How fast would one direct source and two receivers have to move?

T-3437 · [#3437](https://github.com/DenisSergeevitch/whales2human/pull/3437)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**Our prediction failed in the first exchange.** Allow one mark
to be removed from each recorder. At 0.5 ms tolerance per mark
the lowest common speed ceiling is **5.362 m/s** in the first
exchange and **20.591 m/s** in the second, even with arbitrary
relative clock rate and free matching. We expected both to
exclude 10 m/s. At 1 ms both admit 10 m/s with no omissions.

[Plan](../../experiments/clock-free-ray/plan.md) ·
[Proof and construction](../../experiments/clock-free-ray/envelope.md) ·
[Inputs and replay](../../experiments/clock-free-ray/README.md) ·
[Second calculation](../../experiments/clock-free-ray/audit.md)

## What motion can rescue

One moving point emits distinct clicks. Two moving receivers
each record one direct arrival from every retained emission.
Sound travels at 1,500 m/s in a uniform medium. Let the three
bodies turn and change speed instantly, put the receivers as far
apart as needed and allow any positive relative rate and any offset
between the clocks. We ask for the smallest speed limit shared
by all three. No body has to sustain that speed.

The input is the two linked sw090a/b excerpts on 31 March 2015
from DSWP and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
using @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074).
The 34 and 42 series yield 160 and 242 candidate pairs. Remove
0 and 4 ambiguous matches, then 4 and 12 near other rows. Keep
156 and 226 marks per tag. **Now erase the pairing**. All possible
matches of the retained lists are allowed. Unused marks do not
re-enter. [#3345](https://github.com/DenisSergeevitch/whales2human/pull/3345)
shows how expanding the available pool can change a coverage claim.

| Exchange | Local error ±ms | Free rate, all | Free, ≤1 loss per side | Equal rates, all | Equal, ≤1 loss per side |
| --- | ---: | ---: | ---: | ---: | ---: |
| First | 0.5 | 11.045 | 5.362 | 20.337 | 9.095 |
| Second | 0.5 | 36.173 | 20.591 | 44.924 | 27.421 |
| First | 1 | 0.078 | 0.019 | 0.154 | 0.037 |
| Second | 1 | 6.569 | 4.080 | 7.999 | 5.140 |

All speeds in m/s. [Exact values and limiting increments](../../experiments/clock-free-ray/speed.txt).
The first optimum at 0.5 ms with free rate drops the third click
of lines 2100/2385, uniquely. The second can drop the first click
of 2181/2468 or the marks at the following rank. Both choices give
the same limit. Original indices start at zero in the
[tie inventory](../../experiments/clock-free-ray/audit.txt).

## Why the test is sharp

A slower-than-sound source cannot reverse the order of two direct
arrivals at a slower-than-sound receiver. After omissions the only
order to check is sorted order. This still allows different omissions
on different tags. For a retained alignment compare every pair of
ranks. Call their elapsed local times x and y. Subtract twice the
error radius from x, add twice to y and take their ratio, floored
at zero. Let P be the largest such ratio and Q the largest with
the recorders swapped.

A fast relative clock can ease P only by making Q harder. At speed
limit V, set K = ((1500+V)/(1500−V))². The exact free-rate condition
here is **PQ ≤ K²**. The two limiting increments can occur at
different times. All timing corrections must work together. A graph
through the error boxes supplies simultaneous corrections, then
opposing motions on a single line realize them. The
[proof](../../experiments/clock-free-ray/envelope.md) gives both
directions. Both solvers checked strict contact order.

## How many marks actually need to go?

Each number counts omissions **on each tag**. There is no requirement
to remove mates. Each accepted fit checks all retained increments.

| Exchange | ±ms | 5 m/s free | 5 equal | 10 m/s free | 10 equal |
| --- | ---: | ---: | ---: | ---: | ---: |
| First | 0.5 | 2 | 3 | 1 | 1 |
| Second | 0.5 | 5 | 5 | 3 | 4 |
| First | 1 | 0 | 0 | 0 | 0 |
| Second | 1 | 1 | 2 | 0 | 0 |

[Witnesses and exclusions](../../experiments/clock-free-ray/align.txt).
At 10 m/s and 0.5 ms the second exchange needs **three** omissions
with a free rate. Yet removing one whole series before the test
rescues it in [2 of 42 cases](../../experiments/clock-free-ray/series.txt),
lines **2180/2467** and **2181/2468**. All 34 deletions in the first
exchange leave a pass with at most one further omission per side.
An additional sharp-speed check after scoring found that deleting
either decisive series in the second already allows 10 m/s without
another omission. With one allowed, the threshold drops to 5.699 m/s.

## What remains open

The speeds depend on error budgets and a selected list of marks.
The calibration is unknown. The two excerpts are one used date.
Instant turns, arbitrary spacing and a freely selected clock may
be poor descriptions of the instruments. [#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435)
constrains the clock from other clicks but allows path changes.
[#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379)
shows why surface returns matter even with smooth motion.
One direct path can fail without requiring another whale. To
distinguish these possibilities we need bounded timing errors,
independently recognized direct arrivals and both waveform excerpts,
particularly the interleaved series 2180 and 2181. No caller
assignment, listener response or forecast follows here.
