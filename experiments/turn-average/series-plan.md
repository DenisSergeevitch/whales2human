# Does one pair of fields fit the whole series?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

This is an exploratory extension after the [two-sample test](plan.md).
The equal-date average of median joint radii is 5.58° on the late
blocks with exact readings. Its gap-order result of 51.75% against
49.09% shifted fails. That comparison remains final. I have derived
the following candidate argument while planning, including the
four-matrix candidate below. No numerical or rational checks of
these claims or new block results have been run.

## What could strengthen the result

Allow arbitrary mixtures of rotations in each sample under the
same conditions as before, but one common positive definite
two-field Gram matrix G for a finite set of observations. If
H_i is a measured Gram matrix, a candidate squared radius cosine
t∈[0,1] requires H_i ≤ G and tG ≤ H_i in positive-semidefinite
order. Try to prove that these inequalities suffice and that
the least radius of the full series equals the largest of the
least radii for subsets of size at most four. Prove the needed
finite convexity argument directly, handle singular observations
and try to show that even all triples can be insufficient.

The proposed sharp example uses four matrices. The first two are
diag(1,1/2) and diag(1/2,1). The next two have eigenvalue 1/4
along (1,1) and (1,−1), respectively, and 1/2 on the perpendicular.
Test a bound of t≤1/4 by comparing traces and construct a rational
matrix G for each omission permitting t≥251/1000. Check positive
semidefiniteness by exact principal minors. Require the numerical
method below to enclose the known answer for all four and to
show at least t=251/1000 feasible for each triple. On failure
report a counterexample or an unresolved claim.

## Real trains

Use the unchanged original 2,445 late blocks, markers, sensors,
sign corrections and dates. For each of its 48 marks at time s
use samples floor(fs × s) and floor(fs × s)+1. Require 96
different samples per block. Compare the largest of the 48
previous adjacent-pair radii, the largest over **all** unordered
pairs of these 96 samples, and the optimum across all 96 together.
Test if the common field adds more than 0.10° beyond every pair
in a majority of blocks with equal date and view weighting.
This is a numerical scale for a sensitivity analysis, with no
biological threshold. Count lower endpoints strictly above the
margin as guaranteed and upper endpoints as possible. Also report
the fraction gaining over 0.01°, pooled counts, view medians,
date means of view medians, single-date omissions and the previous
merged-date sensitivity. Apply the previous 0.1% and 0.5%
per-vector errors to the full-series lower bound, using the
largest combination allowance η over the 96 original samples.
Give the corresponding medians. No new order decoder.

## Computational checks

Use a common diagonal rescaling per block so the mean diagonal
of H is (1,1). Maximize t with M=tG under t H_i ≤ M ≤ H_i.
Start with 64 uniformly spaced directions from zero in [0,π)
and solve their finite linear inequalities for M and t. At each
iteration any positive definite candidate M gives a feasible
lower bound via rescaling, the smallest divided by largest of
all eigenvalues of H_i relative to M. Check it by constructing
the two positive-semidefinite differences. For an upper bound
combine the solver's nonnegative dual weights on the two families
of directions. Charge any residual on M using its trace bound
min_i tr(H_i). Include the all-pairs upper bound on t. Round both
endpoints out by 1e−8 on t and intersect with [0,1]. Refine with
directions violating the current matrix constraints or giving
extreme ratios until the radius interval is at most 0.001° or
12 solves have been used. Keep wide intervals and report their
number and largest width. A singular sample has radius 90° for
full-rank hidden fields. Check the all-pairs and solver intervals
against a separate generalized eigenvalue calculation on at least
one block per view and the exact four-matrix example.

The series result is still conditional on equal nonnegative
averaging inside a sample, one fixed pair of fields per series,
no intervening linear acceleration and the specified measurement
errors. It cannot determine the actual filter, movement or emitter.
