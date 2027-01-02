# Does the opening identify a special moment? Post hoc alignment map

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

In the by-third-click mask (993 cases) F saves 7.41% against H
at the nominal clock and 10.43%, 0.53% at −0.5, +0.5 s. G versus F
saves 1.11% and loses at +0.5 s. These controls leave membership
slightly different. Is this a particularly informative alignment of
acoustic structure and motion when opportunities are held fixed?

For each tag keep the by3 mask of selection-plan.md at the nominal
clock, requiring all movement and coverage tests over the **whole**
range [t−12−60, t+d+4+60], and all raw pitch and depth samples in
this extended interval plus floor/ceil endpoints finite. Use nominal
labels, d and past-start counts, with all sensor reads shifted by
the same displacement. Keep all dates and the original training
hierarchy. Refit H,A,F,G on that fixed population at zero, at each
tenth second from −60 to +60 s (the common 10 Hz sampling grid), and
at whole seconds alone as a coarser comparison. Include −0.5 and
+0.5 s as separate diagnostic readings. The full range covers nearby
time controls in T-429. A pilot on the whole seconds will check speed
and case counts before the full map. Do not extrapolate missing runs.

Report MSE savings F/H, F/A and G/F at zero versus the 1,200 nonzero
shifts. Count displaced scores at least as good, both overall and for
absolute offsets ≥12 s. Report negative and positive offsets separately.
In addition to synchronous shifts compare asynchronous shifts: sample
one integer grid index per linked group independently with replacement
from ±[12,60] s in .1 s steps. Use 2,000 panels from NumPy PCG64 seed
3797, sorted groups, sorted offsets and refit across groups. Bootstrap
interpretation is not justified. This is a descriptive control on
timing specificity, not a null law of calls or 1,200 independent
trials. The 2,000-panel Monte Carlo SE for a share is ≤1.12 percentage
points. Do not increase this count. Check agreement of original code
with the shifted calculations at selected offsets. Record any revised
implementation. No new gate. A predictive rhythm can operate at many
times without being tied to communication.
