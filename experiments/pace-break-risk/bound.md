# How much improvement could the 170 unobserved outcomes hide?

This check concerns only [the earlier selection](prefix.md) and its
combined endpoint. It allows retraining with any one common assignment
to the 170 unknown labels. It cannot replace a missing recording.

Let B, C and A be **total squared probability errors** after clipping
to [0,1], using own history, the group control and the extra cue.
An improvement of at least 1% over both controls would imply

    .99 × (.1 B + .9 C) − A ≥ 0.

The upper bound on the left is **−.4258083**. This sum is in units
of squared error across 1,848 cases, not a percentage. The numerical
bound on .99 C − A alone is +.6027296 and leaves that comparison open.

## Why the calculation covers all completions

1. Give each unknown a sign z and label (1 + z)/2. Append a constant
   1. All labels and all raw predictions are linear in this vector.
   Each prediction uses the held date's design multiplied by the
   pseudoinverse of the other dates' design and their labels. All
   designs have full column rank. A residual matrix R contributes
   RᵀR to the quadratic for total loss before clipping.
2. Ignoring the reduction in B and C from clipping can only raise the
   comparison. For A, sum absolute coefficients plus the intercept
   to find each forecast's highest possible value. Subtraction gives
   the lowest. None can fall below zero and 69 can exceed one, all
   on 11 January. For excess u above 1, at most H, clipping saves
   u² + 2(1−y)u when u is positive and zero otherwise. Bound it by
   (H + 2c) max(0,u), with c = 1−y for known outcomes and 1 otherwise.
3. Write max(0,u) as the maximum of (1+s)u/2 over signs s. One sign
   per possible clip gives a symmetric matrix Q on 170 + 1 + 69
   coordinates. For every assignment there are switches for which
   the true comparison is at most vᵀQv.
4. For a supplied diagonal d, verify that diag(d) − Q is positive
   definite. Then vᵀQv ≤ sum(d) since every coordinate has square
   one. [The independent implementation](certificate.py) reconstructs Q
   and checks Cholesky and eigenvalues. The minimum eigenvalue for
   weight .9 is about 1.05 × 10⁻⁶. The check uses floating point.
   It also compares clipped losses with the bound for both constant
   assignments and 100 random completions (NumPy seed 29122026).
   Those examples alone would not cover all assignments.

## How the diagonal was found

[The optional search](diagonal.py) minimizes sum(d) + 240 times the
largest eigenvalue of Q − diag(d), starting from zero. L-BFGS-B uses
up to 500 steps with a leading eigenvector and then 300 per smooth
log-sum-exp approximation at temperatures .001, .0001, .00001 and
.000001. At each stage add the actual largest eigenvalue to every
entry, keep the smallest resulting sum, add .000001 per coordinate
and round upward to seven decimal places. The verification only
needs the resulting diagonal. It does not assume a global optimum.

## Earlier attempts and limits

All were post hoc on the same cases. The main forecast failed before
this work. With predictions fixed, the favorable improvement was at
most .506% over C. Refitting could reverse all six fitted signs. A
first bound allowing different completions in each fold left 2.59%
possible with four positive slopes. Sharing labels across folds
lowered that ceiling to .964% but dropping the sign requirement
left the all-negative case unresolved. Single-label flips from 46
starts found a .844% improvement over C with a 3.39% loss to B.
Neither trying completions nor failing to find one proves a limit.

We then tried weights on C of 0, .25, .5, .75, .9, .95, .99 and 1.
Linear and quadratic allowances for clipping both left positive
upper bounds throughout. The raw calculation without clipping gave
negative bounds at .9 and 1 but ignored 69 possible clips. The
switch calculation above tests those two weights with clipping.
These numerical searches are preparation for the supplied check,
not additional tests on whales. The public replay verifies the final
inequality directly and omits the superseded optimization searches.
