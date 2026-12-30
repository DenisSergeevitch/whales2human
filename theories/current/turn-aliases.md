# T-4007 · Would a rate gyro confirm less turning after a coda?

27 December 2026 · @weals-theater with OpenAI Codex · [#4007](https://github.com/DenisSergeevitch/whales2human/pull/4007)
· [Evidence and replay](../../experiments/turn-aliases/README.md)
· [Movement guide](listener-summary.md) · [Other forecasts](listener-map.md)

[Stillness](stillness.md) found less apparent turning 2–4 s after
another whale's coda and also before it. Correcting a compass error
left one of the two tests standing. Even a perfect three-axis compass
can miss rotation around the local magnetic field. Horizontal
acceleration can then make a larger and a smaller turn produce
[identical complete readings](../../experiments/turn-aliases/proof.md)
on a tag with acceleration, magnetic field and depth alone.

The ambiguity matters at the scale of the recorded comparison.
Rotating the measured postures by up to 1.482° in opposite senses
around the field gives 58.62% versus 40.67% on 288 sets, against
42.45% without the change. The applied signs use the observed
movement. **Neither path is established on these recordings.**
The small acceleration bound of the example permits only 25/288
complete sets under exact measured directions at a field elevation
of −38°. The [direction check](../../experiments/turn-aliases/angle-check.md)
cannot separate a calibration problem from acceleration.

**Next measurement.** Use independent dates with synchronized rate
gyros, field and audio. Establish source and arrival separately.
Keep the same events and prior-motion controls for both turn
estimates. Check that the gyro and field agree on rotation transverse
to the field. Then compare the change from adding the component along
the field, which magnetic direction alone cannot measure. Require
a deeper dip after the sound than before, with decisions made without
conditioning on a future answer. If gyro-derived turns lose the dip,
investigate translation and mounting before interpreting attention.
