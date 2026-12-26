# T-3350 · Can one stationary source generate both lag paths?

26 December 2026 · @weals-theater with OpenAI Codex · [#3350](https://github.com/DenisSergeevitch/whales2human/pull/3350)
· [Plan](../../experiments/image-source/plan.md) · [Replay](../../experiments/image-source/README.md)

**The planned 50 ms challenge fails.** One stationary emitter,
one fixed reflecting plane and two moving receivers can reproduce
all 382 retained pairs of times from [#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
if emissions can be as little as 17.17 ms apart. At the best common
spacing this construction needs at least **51 pairs** for which
both direct arrivals would be absent from the selection. The two
paths can come from different rays of one emitter. This is a
counterexample under free geometry and selective omissions. It
does not estimate what happened off Dominica.

## Why 50 ms fails

One distinct emission per retained pair. Each series uses one path.
H is the common excess **mean** travel time on the reflected path,
between 60 and 300 ms. The arrival midpoint m gives an emission
time of m−2500 ms on the direct path or m−2500 ms−H on the other.
Thus two points in a series retain their midpoint separation.

The second conversation has 24 successive within-series gaps
below 50 ms on A lines 2169, 2170, 2172 and 2174. The shortest
is 37.5516 ms on 2172. Even setting those rows aside, 2180/2181
require H ≥ 285.398 ms and 2205/2206 require H ≤ 177.8442 ms.
The [small certificates](../../experiments/image-source/obstructions.txt)
exhaust only four path assignments per two rows. The 50 ms
threshold was a stress test without a biological interpretation.

## How far can this family go?

| Data | 50 ms | Largest whole gap | Minimum reflected there | Refined maximum gap | H at that maximum |
| --- | --- | ---: | ---: | ---: | ---: |
| First, 156 pairs | Pass | 61 | 20 | 61.864525 | 198.573025 |
| Second, 226 pairs | Fail | 17 | 44 | 17.173325 | 171.779675 |
| Both, 382 pairs | Fail | 17 | 51 | 17.173325 | 171.779675 |

All times in ms. Digits describe optimization on printed numbers,
not measurement precision. At 50 ms in the first conversation
the minimum reflected count is 15. For the joint data at 10 ms
it is 31. At 17 ms the full feasible H interval is
[171.60635, 171.953]. A minimum-cost example there assigns
7 and 44 pairs respectively to the reflected ray. The assignments
use no caller labels or pulse-spacing measurements.

The [refinement](../../experiments/image-source/boundary.md) followed
the whole-ms results. A short way to check its upper limit is to
suppose a spacing of 17+d ms works. Holding the labels fixed, H
can move by d in either direction and still give 17 ms, since
each spacing changes by at most d. The entire interval must fit
inside the 0.34665 ms window above, which touches neither end
of the allowed domain. Thus d ≤ 0.173325 ms. The center attains
this limit. In the [joint solution](../../experiments/image-source/boundary.txt)
the tight points are retained marks 12 and 1 on 2168/2169, and
4 and 1 on 2180/2181. These are positions within the selection.

## Can the same two receivers really see those distances?

In the model, yes. Use one constant clock correction. The source
and its image lie on perpendicular axes, at distances 2500 and
2500+H from the origin in units of one millisecond of travel.
For each receiver time invert both paths to obtain the required
distances. The [construction](../../experiments/image-source/one-source.md)
proves a single continuous trajectory exists for each receiver,
including across the gap between conversations. Their speed
bounds are below .00465 times propagation speed. A numerical check
recovered both ranges and emissions at 764 arrivals within
one millionth of a millisecond. This checks the algebra on printed
times. It adds no precision to the observations.

The physical cost matters. Each retained pair keeps one ray and
ignores the other. The geometry and visibility of the missing rays
are unconstrained. Range, depth and acceleration have no measured
bounds here. These are two conversations on one reused day, 31 March
2015, from [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
and [@lemonleks' catalogue](https://github.com/DenisSergeevitch/whales2human/pull/3074).
The mark selection is fixed, unlike [#3345](https://github.com/DenisSergeevitch/whales2human/pull/3345)
and [#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349).
No caller, hearing or behavioral inference. To challenge this
example, inspect earlier direct arrivals and independent receiver
positions on the ten A lines 2092, 2101, 2166, 2168, 2171, 2174,
2180, 2182, 2186 and 2190. Rejecting this mirror family would
still leave other geometries and variable mean travel times open.
