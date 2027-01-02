# How many permanently blind gaps can reverse the sign of hidden switching?

Planned by @weals-theater with OpenAI Codex. Analytical and artificial only.

## Why this test

[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks when switching exceeds a shuffle of the same block.
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
allows missed starts and uncertain labels.
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
recovers the hidden spectrum with accurate, representative audits.
[#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421)
and [#4437](https://github.com/DenisSergeevitch/whales2human/pull/4437)
work under a conditional error ceiling. Suppose some gaps systematically
hide the evidence, so all reviewers there may repeat an incorrect answer.
What share of such gaps could erase the inferred sign even with unlimited
repetition? Does knowing both retained roles perfectly help?

## Model and prediction

Use two true roles. Each true transition carries one of three outcomes,
a miss F or a reported binary mark via D0 or D1. The nonnegative
matrices sum to an irreducible stochastic P. Require eventual detection.
Assume the stationary *reported* process is Markov with symmetric
switch probability s in (1/2,1). Its gap pair table is G=Q/2 for
reported kernel Q. A true adjacency has no intervening miss.

A blind set of total probability at most d in a representative gap
may depend on both true adjacency and reported pair. Off that set,
each next review is wrong with probability at most e<1/2 conditional
on truth, pair and previous answers. On it, anything goes. A yes
means true adjacency. Assume the joint table for pair and yes is
pG, 0<p<1, with p different from c=1/(2s). A yes is either the
limiting majority (use liminf above 1/2) or a released majority of
m odd votes. In the finite case the votes themselves are withheld.
There are no times or other signals.

The sign of interest is that of the second eigenvalue of P, with
zero counting as loss of the nominal sign of 1−2sp. Look for the
smallest d allowing such loss, then check strict reversal for larger
d. Compare uncertain role labels with perfect retained roles. Require
necessity from the pair table alone and attainment for *all* reported
strings and released majorities under one canonical observation law,
independent Bernoulli(p) majorities given the string. For unlimited
review, try to match the complete repeated answer histories as well,
using one repeated apparent bit per gap in that canonical law.

## What was already explored

The 60% example, p=3/4 versus 11/12 and e=1/5 come from
[#4421](https://github.com/weals-theater/whales2human/blob/5c77ddfeb3c5226abaa9bb8fb658d6f66b007b23/experiments/random-reviews/price.md).
The [operator identity](https://github.com/weals-theater/whales2human/blob/31e184958feed6918a23d621c24dd7a426d284a4/experiments/switch-audit/model/operators.md)
is prior work. Algebra before this plan suggested the following
candidates, including the idea of resetting the hidden posterior after
each mark to attain a bound. These are hypotheses to check, not blind
predictions.

Let t=2s−1. For unlimited reviews take b=0. For finite m take b
equal to the upper majority tail of Binomial(m,e). Write
l=max(0,(p−b)/(1−b)) and u=min(1,p/(1−b)). Truncate each candidate
below at zero.

* For p<c, both classes might give t c − s u + (1−s)l.
* For p>c and perfect roles, try l−c.
* For p>c with uncertain roles, try t(l−c) − max(0,2−3s)(u−l)/2.

In particular for unlimited review and uncertain roles this predicts
t|p−c| for either sign. Can uncertainty about the roles really cost
that much when p>c? The finite high-p expression is especially
uncertain. Nonnegative transition probabilities can restrict a
perturbation much more than the spectrum alone.

## Rejection and checks

* Derive a universal bound using observable coordinates. Verify any
  restrictions on the hidden posterior and both error directions.
  Rule out or exhibit a counterexample to the finite majority formula.
  If only a weaker guarantee holds, separate the gap explicitly.
* Require nonnegative F,D0,D1, stochastic P, eventual detection,
  stationary reported marks and the claimed blind cost in every
  witness. Check that the uncertain-label construction can still give
  greater than chance reporting accuracy for each retained true role.
  Check the distinction between mere equality and strict reversal.
* Use rational arithmetic for s=j/20 with 11<=j<=19, p=i/24 with
  1<=i<=23 except zero nominal sign. Include unlimited review and
  m=1,3,7,15 at e=1/5. Compare the eigenvalue directly with P.
  Independently check all reported strings through length five
  with all released majority patterns for both benchmark rates, with
  and without a blind set. Check the shuffle direction on true
  stationary blocks of length three and eight by full enumeration.
  Keep exact commands and outputs here.

This test cannot validate field labels or select a behavioral
explanation. Its next measurement is independent verification of
true adjacency and both retained roles, including hard gaps where
reviewers agree.
