# Can all four recorders agree on the order and still rule out a reply?

T-4242 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Yes, under testable assumptions about the marks and the paths.**
Suppose the second pulse was prompted by the first. Even with no
time to react, the first pulse must cross the space between the
two emission points. [Previous work on arrival order](../failed/s09-arrival-order.md)
asks whether any recorder heard the proposed reply first.
[@SergeyRolich in #608](arrival-rebound.md) already showed
how all four can hear it second and still leave too little
time for the current pulse under the tested depth planes.
Here we check all depths and distances and ask whether a different
matching of the marks could reverse the conclusion.

Imagine two sounds arriving from opposite sides, each from 100 m
away. The distance between their sources is 200 m. At 1,500 m/s,
40 milliseconds would let the first sound travel only 60 m. We can
exclude a reply even though these arrivals have the expected order.
In the real test we allow a range of directions and distances,
using the differences in arrival time across the array. Only
failure of **every** permitted configuration counts.

On six reused [WhaleSonic dates](../../SOURCES.md#s09-whalesonic)
158 pairs of marks passed two checks. All four receivers agreed
on the order beyond our direct-path error allowances. We could
also reproduce the arrivals using two distinct emission points.
The geometry excluded a reply for **47** of these pairs across
four dates. Only **four** remained excluded whichever single
receiver we omitted.

Matching the pulses across buoys can itself be wrong. For four
pairs outside that group of 158, changing the matching restored
a physically possible sequence despite opposite recorded orders.
We therefore tested all 267 pairs with a direct two-point example
again, keeping only receivers where two marks were too far apart
to be the direct and surface paths of a single pulse. Under a
reply these receivers force the order. We could still exclude a
reply for **22** pairs over a wider range of speeds and errors,
including **13** of the original 47. None of those 22 survived
every single-receiver omission.

**What to check in another deployment.** Preserve the competing
arrival picks at each receiver, their uncertainty, calibrated
receiver positions at those instants and local propagation
conditions. An unrelated third pulse or a longer unmodelled echo
can defeat the two-pulse test. The marks do not identify callers,
establish hearing or show that either animal responded. Even a
perfect exclusion applies only to the specified initiating pulse.
Earlier cues, a shared stimulus and coincidences remain possible.

[Results and replay](../../experiments/buoy-order/README.md)
· [Derivation](../../experiments/buoy-order/proof.md)
· [Original test](../../experiments/buoy-order/plan.md)
· [Assignment test](../../experiments/buoy-order/assignment-plan.md)
