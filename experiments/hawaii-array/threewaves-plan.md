# The timing construction omits a return. Test that assumption on pressure.

29 December 2026 UTC. Diagnostic on the single selected HICEAS minute,
S08 as in [sources](sources.md). The 36 peak times admit an exact
pair of time predictions. A second submerged source Q would itself
be capable of generating a surface return **after** the common late
arrival. The 1 km construction predicts that position ~3.1–3.8 ms
after the late branch. The first two arrivals were selected by shape
and timing. Whole-file peak searches, the earlier rival checks, +/-25 ms
windows and 500 kHz summaries have already been seen. The following
three-signal error comparison has not been run. This is a feasibility
test of two narrowly specified *pressure* models, not new biological
evidence. Neither model includes unknown reverb, a changing radiation
pattern with frequency, transient interference, rough-surface loss
or dispersive distortion.

## Conditional pressure equations

At a single calibrated receiver, suppose a flat, sign-inverting
surface gives a delayed scalar multiple of the corresponding direct
pressure. This is a hypothesis, not a calibration of this array or a
bound on real reflection strength. For each of the 18 pulse-receiver
cells, write x,y,z for early, late and predicted third waveform
windows. Use the same receiver on all three. No gain tie between
different instruments or pulses. In the first world the isolated
signals satisfy `y = −a x` and there is no third signal. In the
second, `y = −a x + q` and `z = −b q`. The waveform q of a second
point source can be arbitrary but its reflection has the same
shape up to polarity, amplitude and shift. The implied constraint
is `a x + y + d z = 0` with d = 1/b. Require a,b in [.25,1.25]
and contrast [.05,2]. These are scenarios. Unknown and completely
lost reflections are excluded from both checks.

For equal RMS error budgets η in each observed window, exact
compatibility with the second model is equivalent to

    min RMS(a x + y + d z) / (1 + a + d) <= η.

Necessity follows by triangle inequality. Sufficiency follows by
subtracting that same weighted mean vector from all three observations.
The normalized weights span the quadrilateral in the simplex whose
vertices are the four endpoint combinations. Minimize over the four
edges and the interior stationary point. For the one-source model
use the corresponding line segment with d=0 and independently require
RMS(z) <= η. Also report the two-wave result alone. No restriction on a
second waveform's energy other than the equation. Even q=0 is allowed.
Check on noiseless exact examples, a known violation, and random
triples by a separate constrained numerical solver or exhaustive grid.

## Fixed windows and controls

Primary fitted row is 1 km, 1500 m/s, 5 m/s receiver movement.
Compute each modeled arrival by solving the moving-receiver equation
with image squared ranges `D²+4zZ` for P and `D²+8zZ` for Q, since
Q has equal depth. At that receiver the first arrival from Q already
shares the P image position in time. Use 500 kHz PCM and fourth-order
2–20 kHz Butterworth SOS forward and back on the full minute. Use
±350 µs around each modeled arrival, nearest sample, both endpoints
included, subtract each window mean. Fix the middle window. Allow
the first and third to slide independently ±200 µs at sample
resolution (2 µs). This offers deliberately generous alignment.
No variable time stretching. Require complete unrailed support.
Also check ±175 and ±700 µs radius, and an alternative third
window centered 1.5 ms later than predicted (shift cannot overlap
the main window at the primary radius). Report all 18 cells and
mark ambiguity, including whether the best shifts hit the boundary.

Calibrate a descriptive RMS budget for each phone and pulse using
the 95th ordered value of 100 centered windows at −110 through
−11 ms before the modeled first arrival, same width. These windows
are just local pressure references, not guaranteed noise. Report
η, 2η and 4η, plus the minimum required factor per cell.
A model needs all 18 cells to pass its declared common conditions.
The shifted-third comparison checks whether an easy fit could come
from unrelated pressure. State the risk of across-cell reuse.
Keep the time result even if both pressure models fail. No sound
or locations are distributed.
