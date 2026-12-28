# What does the weak penalty cost on a noiseless panel?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Exploratory follow-up to the [first plan](plan.md) and
[extra-start diagnostic](optimization-plan.md). The regularized
mirror panels and extra starts have been scored. The first fits
give 134 side and 44 surface false wins above the original margin,
unchanged after adding the true parameters as a fifth start. Parts
of the regularized two-source panel and all ray controls have been
inspected. No unpenalized fits or Jacobian diagnostics have been run.

## A paired change to the fit

Take all 244 velocity triples in each of the same three panels at
the true 280 m spacing. Repeat the four-start procedure from the
first plan, setting the velocity and position residual blocks to
zero and keeping their dimensions. No fifth start. Keep all other
rules including training and later bins, physical flags and the
100-evaluation limit. Report selected caps, physical fits, raw wins,
absolute margin wins (image minus two > .119075 and two better than
persistence) with and without quality, losses and gains relative to
the regularized decisions, and median losses. Record any unsuccessful
fits. Treat a lower cap-free count as a drawback. Predict fewer
margin wins on both single-source panels, with at least half the
paired-source panel still winning at the original margin. No noise,
field prevalence, general optimization guarantee or tuning to these
examples. Do not select a different penalty if this fails.

## Local conditioning before fitting

At the true parameters compute the Jacobian of the first three bins
of scaled direction and delay predictions, without penalty. Use
the true image parameters on the two image panels, the true two-track
parameters on all three, and distinguish the algebraic surface image
from two physically permitted sources. Scale every perturbation axis
by 10 m per position coordinate, 1 m/s per velocity coordinate, one
degree per angle and 1 ms for bias. Different physical scalings give
different condition numbers. Use symmetric finite differences of
1e−4 in these units and repeat with 1e−5.

For each panel and parameterization report the range and median of
the smallest singular value and of the largest/smallest ratio.
Treat a ratio of smallest to largest at most 1e−8 as numerically
unresolved. For the other cases take the unit right singular vector
associated with the smallest singular value. Report the ratio of
late to early predicted change along this vector, calculated from
the two unpenalized Jacobians. Use Euclidean norms at both times.
As a direct small-perturbation check, add and subtract 0.01 times
that same scaled vector at the generating parameters. Compare the
norms of the resulting differences of predicted late and early
data. Report the maximum relative difference of the two ratios and
the two step sizes' numerical-rank counts. This checks sensitivity
of the forward map. It does not claim that a particular algorithm
will move in that direction or estimate uncertainty in real data.
