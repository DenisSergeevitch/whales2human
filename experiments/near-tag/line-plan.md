# Can a different layout remove the speed ambiguity?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

This extension follows the [original plan](plan.md) after seeing
the results. For a=15 m and b=30 m, no balanced circle in the
chosen family separates the classes with speed unknown between
1400 and 1600 m/s even with exact arrival times. I derived the
candidate linear system, the boundary ambiguity and an error
bound while planning this comparison. I expect the 0.5 ms case
below to pass narrowly on a conservative bound. No numerical
test of the new layout has been run.

Use the same nominal 3D source classes, matches, free emission
epoch, independent bounded timestamp errors and point receiver
model. Keep the two classes separated by an unused interval.
Do not grant extra unreliable readings here. Replace the circle
by fixed peripheral receivers on a line through O at coordinates
−L,+L,+2L. Timing data are three lags p,q,z relative to O.
One constant positive speed is used within each alternative.

## Exact challenge

For exact data and no calibration of speed, test whether three
peripheral receivers suffice to recover the range of **every**
source strictly inside L/2, without a prior bound on the range
of a competing source. The proposed unknowns are c², 2cr and
the projection of the source on the array line. Squaring the
distance relations gives three linear equations. Check

    D=p+3q−z,   F=z²−p²−3q²,   F/D=2r/c.

Prove or disprove the sharpness of L/2. Check both ends of the
line, zero lags, a source at each receiver, a source at O,
coincident candidate directions and transverse ambiguity.
Reject spurious squared-distance solutions. Try to show that
**any** two peripheral receivers, including collinear, repeated
or coincident ones, permit equal observations near O and at an
arbitrarily large range when speed is completely unknown and may
differ between compatible worlds. Avoid extending necessity to
bounded speed intervals. Test a boundary source at +L/2 against
distant sources. State explicitly which assumptions this changes
from the circle test.

## Robust classifier

At given ±ε per reading put p_l=p_observed−2ε, q_l=q_observed−2ε,
z_h=z_observed+2ε. When p_l,q_l and z_observed−2ε are positive and
D_l=p_l+3q_l−z_h>0, form

    U=(z_h²−p_l²−3q_l²)/D_l,   P=(p_l+q_l)/2.

If U≥0, try to prove that every compatible source has range at
most L U/(2 sqrt(P(P+U))). Exclude a far source only if this
is strictly below b. Otherwise abstain unless a near-or-far
promise plus the uniform guarantee permits a binary decision.
Use f=a/L and η=4wε/L for a known **upper** speed w in the
near world. Check the proposed sufficient condition

    1−2f>η,   K=2−4f−5η>0,
    W=2f+((12+10f)η+η²)/K,   S=1−f−η,
    L W/(2 sqrt(S(S+W))) < b.

The desired guarantee excludes all far alternatives even if
their speed is any positive value. A failed bound leaves the
decision unresolved. It does not show that the arrays overlap.

## Checks

- For a=15, b=30 and w=1600, report the uniform bound at L
  in 31, 50, 100, 200, 500 m and ε in 0, 0.25, 0.5, 1, 5 ms.
  At L=100 m repeat with nominal position errors d=0.25,1,5 m
  using an additional d/1400 seconds per timestamp when **both**
  worlds have speed ≥1400. Check the primary 0.5 ms decision
  with exact rational comparisons after squaring positive sides.
- Use NumPy default_rng(4239). With L=100 m simulate 10,000
  sources at each of radii 0,15,30,49.999,50,50.001,100,200
  and 2000 m with independent standard normal directions
  normalized to unit length. Add both axial directions and a
  perpendicular direction at each radius. Draw speed uniformly
  in [1400,1600] and epoch uniformly in [−1,1]. Check the
  squared linear system directly and compare its recovered
  ranges to the formula and truth inside L/2. Use 1e−4 m
  absolute tolerance there. If near the singular boundary a
  numerical error exceeds that tolerance, report it and verify
  exact examples separately. At ±0.5 ms test every combination
  of extreme timestamp signs plus random independent uniform
  errors, reporting all near failures and all erroneous far
  exclusions. Test overlap at +L/2 with far axial projection
  held fixed and radii 100 and 2000 m.
- Check the two-peripheral ambiguity with explicit paths for
  two distances 100 and 200 m and angular separations 0, 1, 45,
  90, 179 and 180 degrees, plus repeated and zero positions.
  Pick a sufficiently large radius for each construction,
  doubling from 1000 m as needed. Check timestamp agreement
  within 1e−10 s or report numerical trouble and check at
  higher precision. This is purely synthetic. The geometry
  supplies no evidence that a call was made by the wearer.
