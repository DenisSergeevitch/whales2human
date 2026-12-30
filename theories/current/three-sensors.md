# Hearing A first does not determine who started

T-4935 · [#4935](https://github.com/DenisSergeevitch/whales2human/pull/4935) ·
29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Conditional exclusion and an open attribution problem.** At Blake,
two landers recorded the same order of two assigned pulses on five
selected occasions. For each pair we found two possible scenes with
opposite emission orders. They have the same relative clock and instrument
orientations within that pair. They fit the measured intervals and delays
on the three base sensors. In four of five cases even quarter-sample
accuracy on every such delay admits the two examples.

In case 9, 31 October 2019, the [measurements](../../experiments/three-sensors/README.md)
give a **22.485 ms** lower limit on the arrival of either pulse
after the other emitter had already clicked. That limit needs the
shortest-path, lag, clock-rate, orientation and spacing assumptions
in the [derivation](../../experiments/three-sensors/bound.md).
It falls to 5.085 ms under ±15° yaw and disappears with a one-sample
lag allowance. Both main cases are in possible hum files. The original
synthetic control failed for an [amplitude error](../../experiments/three-sensors/simulation.md).
The field measurement and the exploratory examples stand separately.

[T-4535](two-clocks.md) and [T-4890](https://github.com/DenisSergeevitch/whales2human/pull/4890)
explain why a close pair at a recorder can be misleading. The new
examples use the tilted sensor planes while withholding channel 1
from local measurement. A disagreement on that channel motivated
the choice. The other three still cannot identify the source of
an arrival or distinguish a reflection by themselves.

**What could decide this?** An independently tracked pair and an
external clock could rule out the proposed positions. On another
deployment, measure the residuals of independently identified
first arrivals on each sensor before using the half-sample model.
Then test predicted order against those tracks while hiding one
sensor locally. Count failures including missed and late paths.
Without these checks, keep both emission orders open. A response
to earlier pulses or a change in common activity remains possible.

[Input credits, scripts and checks](../../experiments/three-sensors/reproduce.md) ·
[All examples](../../experiments/three-sensors/models.py) ·
[Data ledger](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
