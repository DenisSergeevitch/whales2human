# Does a caller's deviation from its running pace recur on the next marked return?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Reuse precisely the [T-967](https://github.com/DenisSergeevitch/whales2human/pull/967)
eligibility, date and no-reuse panels on Assayag et al. S19A and
Gubnitsky et al. S04. Earlier comparisons to the previous wearer's
whole distribution failed. Instead give each call its own evolving
reference tempo. We know previous losses, but no scores on the
following comparisons. Source and identity limits remain. No claim
about hearing or why a return happened.

At the end of the intervening other-role A, given the marked return
B to wearer P's slot (50 ms clearance as before), predict B's score
from A's corresponding score. Expect positive slopes. For each call,
e is the sequence of log gap durations from gap two onward minus the
mean of the PRECEDING log gaps in that call. A single e is allowed.
Indices scaled from 1/n through 1 where n is the length of e. Each
of these 17 functionals is one forecast:

1. Mean absolute e (primary).
2. Signed average e.
3. Final e.
4. Largest absolute e.
5. Average positive part including zeroes.
6. Average negative magnitude including zeroes.
7. Fraction of e strictly above zero.
8. Fraction of total absolute deviation in the final e.
9. First absolute peak's scaled index.
10. Time centroid of absolute e using scaled indices.
11. Largest absolute running sum of e divided by n.
12. Range of running sums including zero divided by n.
13. Mean absolute running sum divided by n, excluding initial zero.
14. Fraction of adjacent e pairs with opposite strict signs.
15. Mean absolute successive difference in e.
16. Maximum absolute successive difference in e.
17. Fraction of adjacent e pairs getting strictly smaller in magnitude.

Use zero for absent pairs and undefined ratios. Resolve exact zero
by comparing gap powers to earlier integer products. Document tie
conventions for floating computations and check a second way.
Use original T-967 first 14 baseline columns plus P's corresponding
value. Add A's value. Compare with history, training median, P as
prediction and substitution of every other same-date A. Reporting
relative to history alone can overstate a gain. Ridge 10, training
population scaling and free intercept. Absolute error equally by
date, hold each earlier date out, fit all earlier dates for separate
May tests and repeat both without shared rows. Check with an
independent calculation. Show date losses, omissions, uncertainty
and misses.

Require 30 early, ≥5 dates with variation and ≥8 nonmodal values
each for cue and target. Require 10 per May date with variation in
both. Fail a supported forecast for nonpositive mean slope or an
augmented loss at least that of any control. A supported failure
on the earlier panel or either supported May date defeats reliable
transfer. To advance require all supported, ≥1% gains against all,
positive earlier omissions and lower bounds (9,999 paired resamples
of fixed scored dates, seed 45967) and improvement over history on
all three no-reuse panels. Otherwise open. This family is part of
50 exploratory questions. No multiplicity correction.
