# Which timing rules can these recordings distinguish?

[T02 result](../theories/failed/two-offsets.md) · [Initial plan](two-offsets-plan.md) · [Mean discrepancy](two-offsets-mean.md) · [Family extension](two-offsets-family.md) · [Joint check](two-offsets-both.md) · [Replay](README.md#two-offsets)

## Result

Compare a change in timing based on the opening interval difference d with a change f(x)−g(y) based on the first and second arrival leads. The identity d=x−y makes the **linear** quarter pull exactly reproducible with f(t)=g(t)=t/4. The primary change C limits that pull to ±10 ms. For the separate responses f and g allow all nondecreasing curves with slopes between 0 and ¼. They may have different intercepts. For the common response use f=g. We compare changes before clipping the final predicted wait to [0,600] ms. Units below are milliseconds.

The first question uses the **largest error on any one example**, minimized over the curves. The second uses the **mean absolute discrepancy**, averaging first within dates and then over dates, also minimized. A curve that wins on average need not win on the worst case.

| Calls | Worst error, separate | Worst error, common | Mean, separate | Mean, common |
| --- | ---: | ---: | ---: | ---: |
| 51 earlier | 2.504–2.505 | 2.812–2.813 | .4360 | .5934 |
| 8 later | 0 | .100–.101 | 0 | .0168 |
| 59 together | 3.861–3.862 | 3.861–3.862 | .6963 | .9449 |

The separate worst error remains above 2.238 ms on every earlier date omission. It is zero on the later panel, including all its date omissions. The rule fails its planned 1 ms separation test there. Without any slope or ordering limits, two separate functions match exactly throughout. With slopes up to one, separate worst error pooled lies between 2.881 and 2.882 and mean discrepancy falls to .3902. With the original slope limit but saturating instead at 5 or 20 ms, pooled worst error lies between 2.251 and 2.252 or between 2.366 and 2.367, respectively.

## Why the mean bound applies to any third clicks

Take any target wait t and predictions P and Q. The difference in their absolute errors has magnitude at most |P−Q|. Applying the same final clipping to both predictions can only shrink that distance. Hence if two rules' changes differ by .741 ms on average, no possible third-click waits can give one a mean absolute error advantage above .741 ms. The two rules may still have very different errors on particular calls. This statement concerns the fixed observed prefixes and specified weights.

**Stronger, post hoc test.** Fit a single pair f,g on all 59 prefixes, minimizing the larger of the two panel mean discrepancies. No third-click outcome enters the fit. For the 10 ms pull the result is .740925 ms. Requiring f=g raises it to 1.041742 ms. Requiring one pair across all dates, allowing f and g to differ, to keep **every date's mean** within 1 ms also fails. With date weights (6,46,18,13,0,0,12,7)/102 in chronological order the best separate weighted error is 4,261,889/4,080,000 ms, above 1. At least one date must exceed 1 before final clipping. These stronger requirements differ from pooling or computing two separate fits.

## More than a single cutoff

Allow an adjustment h(d) that is odd, nondecreasing and concave on the nonnegative half-line, with all secant slopes there between 0 and ¼ including from zero. The adjustment reverses sign symmetrically and grows at a diminishing or constant rate. No jumps, asymmetry or increasing slopes are covered.

Interpolate through zero and the distinct positive magnitudes |d| in order, and extend flat after the last. At every magnitude m, assign four times the drop in slope there to a quarter pull capped at m/4. These coefficients are nonnegative and sum to at most one. Give the remaining weight to zero. The mixture reproduces h at every observed d because both its starting value and successive slopes agree. For each component take its own fitted f,g. Mixing those fits with the same weights preserves monotonicity and the slope limit. By the triangle inequality the mixture's mean error on either panel is at most the largest bound for any component. The component attaining the maximum belongs to the family.

Thus 60 levels including zero suffice on the 59 primary cases. The hardest member for the joint comparison is a quarter pull capped at 7.75 ms. The optimal worst panel mean is **1,255,755,083 / 1,530,060,000 ms**, about .820723. One pair suffices for both panels **for each h**. We do not use the same pair for different adjustments. The analogous maximum with a common function is 1.186909 ms.

| Different fitting targets, maximum over the family | Separate | Common |
| --- | ---: | ---: |
| Earlier dates only | .5572 | .7271 |
| Later dates only | .0764 | .0861 |
| All eight dates, pooled with equal day weights | .7547 | 1.0625 |
| Larger of the two panel means | .8207 | 1.1869 |
| All 59 cases weighted equally | .9365 | 1.1386 |
| Alternate tag choices, dates pooled | .7622 | 1.0826 |

For separate functions, omitting any one date and refitting the pooled comparison gives a maximum no greater than .863 ms. The looser roster gives .5991 ms pooled. The whole-tag exclusion changes no case. The curve fits can use the entire prefix distribution of the chosen roster. They establish what could be imitated in this sample, without showing that anyone could learn the right functions before the next date.

## How to verify the calculations

Each function needs values only at observed offsets. Linear interpolation and a flat extension preserve its slope limit. The [first plan](two-offsets-plan.md) writes the maximum-error problem as difference inequalities. At a proposed tolerance, a negative cycle contradicts the inequalities by summation. Without one, shortest distances satisfy them. The program prints a failing cycle's signed observation indices as B line numbers at each positive lower endpoint and checks a feasible fit at the upper endpoint. Signed indices refer to edge orientation, not a whale's response.

For a mean fit, a cost c on directed edge u→v represents the inequality F(v)−F(u)≤c. The observation gives two opposite edges with costs C and −C, each of capacity equal to the case weight. The sum of the two positive violations is the absolute residual. The slope edges have effectively unlimited capacity. For any balanced nonnegative flow, summing the vertex differences times flow gives zero. Therefore minus total flow cost is at most the weighted discrepancy of every allowed fit. The program augments on negative cycles with spare capacity, allowing cancellation by reversing used edges, until a feasible potential is found. It verifies all slope constraints and **exact equality** between the fit's discrepancy and the flow bound with integer or rational arithmetic. Weights are scaled to integers. Duplicate hand cases, a triangle and a rectangle check the solver.

To fit both panels simultaneously weight the earlier panel by p and the later by 1−p. Every such minimum is a lower bound on the best maximum. Each feasible pair defines a line of weighted costs over p. Intersect opposing lines, refit there, and continue until the lower bound is attained by one fit or a mixture of two. At the hardest cap the certifying earlier weight is 2990/3643. The [algorithm](two-offsets-both.md) checks both losses of the actual mixed functions. An independent implementation used linear programming and rational certificates. Its proposed joint answer was known before this second calculation.

## Which recordings would help?

Some combinations matter much more than others. Four B rows (1420, 1755, 2584 and 3099) selected by the pooled worst-error check have a minimum **equal-case** mean discrepancy of 3.8618375 ms at the original 10 ms cap. This post hoc set spans different contexts. Its weight cannot replace the original date average.

For a transparent synthetic design fix B's opening at 360 ms and seek four combinations in comparable contexts. Each entry is the change predicted by the 10 ms rule.

| First lead x | Second lead y = 160 ms | Second lead y = 300 ms |
| --- | ---: | ---: |
| 90 ms | −10 | −10 |
| 230 ms | +10 | −10 |

Adding the off-diagonal entries and subtracting the diagonal gives 20 ms. For **any** additive f(x)−g(y) the same sum cancels to zero, forcing at least 5 ms mean absolute discrepancy across the four opportunities. A common curve with values 0, 5, 10, 15 at 90, 160, 230, 300 ms attains 5.

Now impose the ¼ slope limit on each curve. Let each recorded lead vary independently by at most δ≤10 ms, keeping membership fixed. The proposed changes stay saturated. Four matched differences can now contribute at most 4 × 2δ/4 ms to the contrast. The remaining mean discrepancy is at least 5−δ/2 ms. The replay verifies examples attaining 4 ms at δ=2 and zero at δ=10. Two opposite 5 ms picking errors could already shift a lead by 10 ms before any localization error. This example separates predicted changes, with no assurance of statistical power for behavior.

This is a guide to selecting existing or future passive recordings. Require comparable prior pace and activity, independent source assignments and verified arrival times. Check all four combinations before viewing outcomes. The contrast only tests additivity on this scale. Applying one shared saturation **after** subtracting two linear responses gives C exactly, even here.
