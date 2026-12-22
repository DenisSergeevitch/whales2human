# Interpret the first-order comparison in counts

Exploratory explanation after the forecast and copying diagnostics.
We already know there are 636 equal adjacent classes in 720 S01 pairs
and 23 in 26 extra pairs. We know the first-order log score beat all
9,999 composition shuffles on S01, and the second-order score failed.
This check describes the same data. The primary metric stays fixed.

On exactly the original blocks report the observed total number of
same-class neighbors and its expectation under the composition shuffle.
Each block of length n with class counts c contributes sum(c(c-1))/n
in expectation. Obtain the exact distribution by weighting each unique
word in a block equally and convolving the block histograms. Report
central 95% quantiles, per-date counts and the result restricted to
blocks containing at least two classes. Use pooled counts because the
question here is how many neighboring pairs repeat. This auxiliary
calculation makes no assumption that the observed pairs are independent.
A pair-preserving shuffle cannot change this total. Do not reinterpret
it as a test of additional history or a claim about a recipient.
