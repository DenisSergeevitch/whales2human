# Which part of the fourth-gap rule can survive?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory follow-up. Both primary predictions have already failed in
each archive. E gave more squared error than zero in A and than
repeating the last gap in B. I know all scores from forecast.py. I have
derived the identity for the overlap below. No lower bound for B has
been evaluated on these data. The original decisions stand.

## A. Indistinguishable profiles

In the [first plan](plan.md), write p=j−2 and q=m−j−1. Prove that E
holds throughout a full triangle of mean profiles exactly when the
contrasts there are additive in p and q. Among those families,
characterise equality with R at **all scored interior positions**.
Check the conjectured form K/[(p+1)(p+2)]+L/[(q+1)(q+2)] for all
contrasts involved, mentioning the free extreme positions on the last
diagonal. Use exact arithmetic to check the dimension of this space for
triangles with maximum m from 5 through 15. Use explicit interpolation
of log gaps, an additive shape R misses, a recursively stretched shape
E misses and an example where these predictions agree despite nonzero
contrasts. This is a question of distinguishability on the forecast
domain, independent of the empirical failures.

## B. Most favourable retrospective offsets

Consider predicting x₄ by x₃ + b Z + a with Z=x₃−x₂. Write Y=x₄−x₃.
The rule in B has b=1 with one offset per archive and target year.
Repeating the last log gap uses b=0 and zero offset. On exactly the
graded cases and weights of B, find the least possible error if every
target year gets its own best offset **using all its outcomes**. Then
allow a distinct offset for each target date unit. Even single-row
units get this privilege. These are lower bounds on loss, unavailable
as forward predictions.

For each archive separately, report the error of last, the empirical
E rule, the future-year optimum at b=1, and the per-date optimum at
b=1. The conjecture is that even the date optimum still loses to last.
Check the decomposition of E loss into this unavoidable term and
squared differences between the estimated and ideal offsets. Use the
original equal date and year weights including within-year weighting
for the year optimum. No independence or population claim.

A common b may be too strong a constraint. For one common b per
archive first find the **entire** interval permitting the per-date
optimum to tie or beat last. Then, only as a boundary on the same
scale, allow a different b on each date, all at least c. Find the
largest c in [0,1] for which the best such fit can still tie or beat
last. Use the analytic quadratic minimum on each date and monotone
bisection to within 10⁻⁷. Handle constant Z explicitly. If c=1
already allows a tie or win, report this and make no exclusion.
Check all conclusions about b=1 on the original B year omissions
with training and scoring refit as specified. Give a separate numerical
check of the fixed-slope bounds from pair differences within dates.

Only an offset **shared** by the chosen group is covered. An offset
varying with a prefix feature, known type or call-specific information
is outside this class. Extra flexibility can fit finite samples even
if it has no forward value. A failure at b=1 is a limit on carrying
the previous change forward and adding offsets, not evidence against
every use of two distances or every shared profile.
