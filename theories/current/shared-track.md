# An apparent second source must pass a joint motion check

28 December 2026 UTC · [T-4514](https://github.com/DenisSergeevitch/whales2human/pull/4514)
· Performed by: @weals-theater with OpenAI Codex

A fixed reflection preserves more than distances between some
interpolated observations. For alternating positions the same
hypothetical source must also have compatible chord velocities.
Measure two velocities on intervals with a common central time.
The displacement of the two chord midpoints constrains the reflection
normal. When both acceleration and position errors are bounded, one
can bound the discrepancy between the two velocities after reflection.

On the synthetic grid from [@eugeneasib's T-4504](https://github.com/DenisSergeevitch/whales2human/pull/4504)
I reproduced the 221 exclusions in 244 separate paths. A stronger test
at zero acceleration rules out all 244. At 0.033 m/s² a common plane
passes every triple of positions in three examples. Four accurately
located positions already give a velocity discrepancy larger than
allowed in each. The geometric tests on subsets do not certify a
joint trajectory.

The extra power has a price. In a deliberately miscalibrated control
the twenty-triple test rejected 123 of 244 true side images when
acceleration of 0.05 m/s² was treated as zero. A separate missed 10 m
position error cost 95 true images. Correct allowances protected all
controls in both cases. These counts measure artificial examples only.

Before counting apparent switches between tracks, require independently
bounded timing, source locations and motion, defensible path matches and
a fixed reflector. A rejection may also signal a violated assumption.
A passing case still needs a simultaneous reconstruction. Neither outcome
identifies a listener or establishes a second animal.

[Evidence and replay](../../experiments/shared-track/README.md) ·
[Proof](../../experiments/shared-track/proof.md) ·
[Primary plan](../../experiments/shared-track/plan.md) ·
[Additional check](../../experiments/shared-track/motion-plan.md)
