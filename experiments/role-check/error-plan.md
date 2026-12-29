# T-4051 · How much can extra mark categories and calibration buy?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to [the first plan](plan.md). The six binary error scenarios
admitted witnesses at both extrema. In the three-role example, equal
response probabilities left different switching fractions possible
even with identical proportions. Next test how far the error result
extends and how little context dependence can defeat identification.
These are constructed probability checks using the original methods.

## More marks than roles

Keep the binary P and retention from the first calculation, now with
three symbols for left only, right only and both. Use the conditional
retained rows (1/2,1/4,1/4) and (1/4,1/2,1/4) of
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
The two recorders need not be independent. Keep the truthful joint
table as the observed check answers and allow up to 1/100 disagreement.

Start with weights f from the first two rows and columns, padding
with zero. For the full pair table G, a proposed column of true
role-1 masses given each first mark must be in the column space of
G. Test whether the largest possible local error in π₁ per unit of
allowed disagreement is exactly

    min max_x |g_x|   over g with g G = f G.

Seek an exact dual witness, a vector of changes in that column space
with sum of absolute values one. On the example minimize the maximum
absolute weight on the line of all equivalent weights by checking
all intersections of signed coordinate lines. For the dual check
directions in the two-dimensional column space where one coordinate
vanishes, with both signs. An equal value proves the bound without
relying on a numerical solver. Try the witness in both directions
at 1/100 and validate the resulting mechanisms as in the original
plan. Compare with max |f_x| for the padded weights. Expect a strict
improvement. Keep the bound even if finite witnesses fail.

## When the expert also uses the neighbouring marks

Take the three-role base and the transformation preserving the role
proportions from the earlier example with tied responses. This time
use **distinct** probabilities c = (1/4,1/2,3/4) in both mechanisms.
Allow the extra response on a verified adjacent pair to depend also
on its two marks x,y. Require exactly c_i as the response probability
for each earlier true role i when averaging over these pairs.

Compare the ideal first mechanism with the transformed one using
a perturbed response in role 1 only (indexing from 1). Subtract
the transformed ordinary response table from the first one.
Divide the difference in each cell by the transformed joint mass of
that mark pair, adjacency and role 1, adding this correction to c₁.
Check that all probabilities are valid, calibrated exactly within
role and yield identical observed tables. Report the largest correction
and any failures. Use the same one-parameter transformation approaching
identity to ask whether arbitrarily small context dependence can
suffice for exact ambiguity. Retain the original examples unchanged.

Run `python3 -I experiments/role-check/error.py` from the root with
the same environment. No claim about field error rates or the effect
of finite samples.
