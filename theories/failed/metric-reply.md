# T-4276 · Do the acoustic reply exclusions survive without bearings?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

The first pulse must reach the second source before a reply.
[#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242)
used the directions of direct sound paths to exclude that timing
in 47 cases even though all four recorders agreed about order.
What if we know the distances between recorders but impose only
symmetry and the triangle inequality on travel to the sources?

All 47 then admit a reply with 10 ms to react. But **we predicted
all would also admit an immediate reply within a kilometre**.
Only 33 do. The other 14 need longer paths even for unrelated
emissions. Retire that range prediction. On six of the 47 the
reply condition does increase the necessary range by more than
a metre. The largest such increase lies between 79 and 80 m.

The broader model can describe arbitrary networks of paths.
An example fitting it need not represent actual propagation.
The original direct-path exclusions still apply under their
assumptions. What could narrow the alternatives is an independent
bound on admissible paths between the two emission points.

[Results and replay](../../experiments/metric-reply/README.md) ·
[Exact delay and range limits](../../experiments/metric-reply/proof.md) ·
[First forecast](../../experiments/metric-reply/plan.md)
