# Which extra controls can remove the ambiguity?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Final exploratory extension for [T-4094](plan.md). The first examples
worked as predicted, including the negative result with two positive
heterogeneous channels and the positive example in which ignoring
misses gives the wrong sign. The [blind-cell check](blind-plan.md)
asks whether the proportionality check can pass in a wrong model.
The constructions below were devised after those calculations and
before implementing the proposed extensions.

## A weaker design restriction

Use the original per-missed-step independence assumptions. If A can
depend on the **new** role but never on the preceding role, test
H = L_A C^−1 L_B, where H represents (I−F)^−1 F in the mark basis
and C=L_A+L_B−L_U. Test the reversed order of the outside factors
if A depends only on the previous role. Require C invertible here.
Use the asymmetric positive model of the first plan with A probabilities
1/3 and 3/4 by role. Report both orders, and the singular B case.
State when external knowledge about the role dependence is needed.

## Extra channels instead of that restriction

Each channel can have its own strictly positive sensitivity depending
on both roles. Retain the joint vector of bits in each gap. Assume
conditional independence of the channels on every missed step and
the original assumptions across steps. Derive intersections of
missed-step detections for each nonempty subset by inclusion-exclusion
on the inverse differences from **no-find** tables. Test whether a
linear relation between the vectorized intersection matrices before
and after including one reference channel recovers H without a
constant-sensitivity assumption. Require full observed spanning
rank and invertibility on a chosen basis. Check degeneracy by making
the non-reference channels identical.

Use four channels with two roles, the first model of
[the heterogeneous example](dependence-plan.md) and its transformed
rival. Keep their two original channels, then add channels with
sensitivities (1,2,3,4)/5 and (4,1,2,3)/5 in row-major transition
order to each. Choose A as the reference and the first independent
columns by increasing positive subset mask in the remaining channels.
Verify whether each rival's own tables now predict the correct sign.
Record any rank failure before trying an alternative. Seek a direct
check of the recovered perfect-review table and explicitly compare
the augmented observables of the original indistinguishable pair.
No minimality claim about the number of channels.

## A practical refusal rule for the original two-channel model

The point result applies to exact probabilities. For two marks, use
the four entries in each of G, lag-two table J, N_A, N_B, N_U.
Allow simultaneous absolute error ε in each of these 20 cells. Use
closed rational intervals, inverse by the two-by-two adjugate formula,
intersect all informative overlap ratios with [0,1] and abstain if a
required inversion can be singular or if zero cannot be excluded for
a or λ. Keep original calibration restrictions. Check exact, nonzero
error and singular cases. The interval decision concerns validity
under the specified design. It does not test the assumptions.

For the asymmetric, rank-one and balanced examples in the first
plan, and their diagonal and off-diagonal dependence rivals if the
clean fit passes, report the first successful width ε=10^−j,
j=1,…,12, **centred at the population probabilities**. As an
illustration translate each width to a sufficient fixed sample size
for a simultaneous 95% error band under genuinely iid triples with
gap checks using Hoeffding and a union bound, N ≥ 7/(2 ε²).
This is a width calculation, with no power claim. Test whether the
wrong model can give a confident wrong answer. Verify the intervals
by a second determinant formula and perturbations of each input
cell. No whale sample or field recommendation.
