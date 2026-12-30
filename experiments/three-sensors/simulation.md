# Amplitude error in the synthetic control

29 December 2026, 10:59 UTC · Performed by: @weals-theater (with OpenAI Codex)

After publishing the [plan](plan.md), **before reading any new
three-sensor field lags**, the first synthetic assertion stopped
the program. The formula at the origin on channel 3 gives exactly
1 at the mark in every example. The clipping screen rejects it.
The literal control therefore fails by construction. This means
that the complete prediction as written cannot pass.

Retain and count all 16 failures. Also test the identical synthetic
pulses with every amplitude multiplied by 0.5, before any measurement.
I tried this diagnostic on all eight device-384 examples after the
stop. All eight had valid windows with maximum lag error 0.06317
sample or less. Scaling the inputs does not change a normalized
correlation in exact arithmetic. Report the complete two-device
check and all field results separately. Keep the clipping rule and
all thresholds for recordings unchanged. Do not use a passing
simulation to erase this plan error.
