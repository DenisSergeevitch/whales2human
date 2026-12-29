# T-4235 · How much turning would a sensor have to average?

28 December 2026 · @weals-theater with OpenAI Codex · [#4235](https://github.com/DenisSergeevitch/whales2human/pull/4235)

[T-2648](../../discoveries/click-imprint.md) recovered timing from
the tag listing a click train. [T-3557](../failed/clicks-without-direction.md)
showed how averaging opposite turns could imitate a change in
one vector's length. Can both acceleration and a magnetic reading
come from the same turns of two fixed vectors?

With synchronized nonnegative averaging, check every linear
combination of the two readings. If none exceeds its input length,
[two rotations always suffice](../../experiments/turn-average/geometry.md).
Their least required angular spread can be bounded without knowing
the two field strengths or their relative angle. For any number
of readings sharing one pair of fields, [four can determine the
bound](../../experiments/turn-average/whole.md). Some cases cannot
be resolved by all triples.

On the reused [nine recording dates](../../experiments/turn-average/README.md),
the maximum requirement per 48-mark train averaged about 23.65°
across dates after taking medians by deployment. A 0.5% error
allowance per vector still gives about 20.25° as a lower bound
for this summary. The pairwise radius around individual marks
recovered gap order only 51.75% of the time against 49.09%
shifted. It missed both targets. The full acceleration vector
still gave 65.26%.

**Open question.** Can instrument calibration alone exclude these
hidden turns? Use synchronized high-rate recordings of the same
two channels with known averaging kernels and an independently
measured bound Ω on tag angular speed. During a common averaging
interval Δ, compare the necessary radius with ΩΔ/2. If the
lower bound exceeds that value, the pure-turn explanation fails
under those assumptions. Linear acceleration, mount motion and
calibration still need to be separated. Different channel delays
can defeat the whole test. Neither result assigns the caller
or establishes a [listener](listener-summary.md).
