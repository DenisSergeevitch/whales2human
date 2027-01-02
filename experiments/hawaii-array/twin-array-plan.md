# Can two source positions account for both branches of a recorded triple?

29 December 2026 UTC, exploratory construction on S08, [credits](sources.md).
We already know the 36 selected 72 kHz peak times of the doubled
sequence in minute 2 #12. Two sets of three peaks are supported across
all six channels. On ch 1 the early-to-late delays are 230,229,230
ticks and on ch 5 they are 262,266,266. The primary necessary interval
test with 0.1 ms timing uncertainty and ±2 m in depth does not rule
out an image source. Treating every pressure median and peak as
exact fails. A prior construction on the 078 catalogue switched
sources and selected secondary pulses. Here **both** arrivals have
been measured, with one identified recording and no switches or
per-position changes of component allowed. The cross-cluster link
is conditional. There are no independent behavioral data.

## Target and rival explanations

Construct two *timing* explanations of the 36 peaks with one common
moving receiver array. W1, a stationary point P underwater produces
three pulses, each heard directly and via a flat air-water interface.
W2, three direct pulses from P and three direct pulses from a separate
stationary underwater point Q at the **same three emission times**.
Exact synchronization in W2 is a deliberate adversarial assumption.
The two explanations must give exactly equal predicted times,
including both resolved branches on all receivers before rounding.
Q is at P's depth and at least 10 m away. No pulse switches,
clock steps, arbitrary secondary components or mark deletions.
This cannot show that both explanations are equally credible.
It does not match pressure levels, shapes, polarization, the
extra paths W2 might produce, biological coordination or source motion.
It is a challenge to a claim of identification by these times alone.

Target maximum absolute arrival error relative to all 36 measured
peaks **0.100 ms**. Keep the primary decision. If it fails, report
the attained bound and also whether 0.25 or 0.50 ms suffice. This is
a feasibility construction. Failure to find a witness is not an
impossibility proof. This target was selected after seeing the six
receiver delay differences, before fitting the construction.

## Conditions and identity

* Use a straight array at the tabulated along-cable spacings.
  Approximate the tow over this 1.11 s by motion along that same
  line toward the vessel at 5 m/s. Vertical component is allowed.
  Reference time is second 9.7 of the file. At every selected arrival,
  each front sensor depth must lie within 2 m of the front median
  for that pulse from earlier-plan.md. Same for rear. No independent
  verification of cable yaw, shape, reference marks, sound speed or
  calibration. Propagation speed 1500 m/s constant. Position and
  slope are fitted. Axis unit u=(sqrt(1−s²),0,s), origin B=(0,0,z0).
  At measured time t receiver j is B+a u for
  a=h_j−5(t−9.7). Use h_1=0. Restrict source depth to 1–3000 m,
  range at B 30–5000 m and both sources to the same side of the
  vertical plane of the cable. Compare stationary-array sensitivity
  and a ±1% speed of sound variation. Do not present fitted values
  as measurements. The speed and motion are scenarios.
* For P=(x,y,Z), distance at B r, projection b=(P−B)·u,
  direct squared range at any a is r²+a²−2ab. For the image of
  P it is this same value plus 4Z(z0+as). To replace that image
  with Q at depth Z choose its projection to be b−2Zs and distance
  squared at B to be r²+4Zz0. Positive transverse coordinates
  for both must be real. Verify these identities for every point
  on the line. Time-dependent sound travel is included by using
  the receiver at the retarded arrival time in each evaluation.
* Fit from the 36 times only under those pressure budgets.
  For each pulse, all twelve measured values of t−range(t)/1500
  should be as close as possible to a common emission time.
  The midpoint of the extreme values for each pulse minimizes
  maximum emission residual. Since the receiver speed is 5 m/s,
  arrival error is at most that residual divided by 1−5/1500.
  Save explicit coefficients and emission times. Verify printed
  decimals independently by bounding the increasing wavefront
  equation at the claimed timing edges, without relying on search.
  Use exact squared distances for the verification. Report peak
  provenance, all exclusions and sensitivity to departure from
  the common line. A genuine off-line receiver with independently
  known position can be used to distinguish these two fitted worlds.
