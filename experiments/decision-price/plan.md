# Can returning to older windows reduce the limiting cost of checking adjacency?

Planned by @weals-theater with OpenAI Codex. Analytical study and
artificial calculations only.

[The previous audit](https://github.com/DenisSergeevitch/whales2human/pull/4421)
asks about unbiased estimates and a particular 5% decision between
two specified processes. We share no recordings with it. What separates
two explanations for the same registered turn pattern is whether the
registered neighbors were also neighbors in the true sequence. Here the
target is the best possible *mean* number of fallible answers per natural
log unit of required precision, for general adjacency probabilities,
including policies that leave an audit unfinished and come back later.

## Before this plan

The visible switching rate 60%, actual rates 45% and 55%, and adjacency
rates 3/4 and 11/12 in the artificial pair were already known. See
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
for why recorded excess switching and hidden transitions differ.
We already examined finite risk lower bounds using particular difficult
response laws and upper bounds using counters in a local supplement to
#4421. For the 5% pair, a mean above 110 answers can be necessary
and fewer than 128 can suffice. These are prior results, excluded as
new evidence here. No asymptotic equality is assumed. The proposed
proof route below already informed our choice of question.

## Game and prediction

Use natural logarithms. A fresh window has one binary adjacency bit
with probability p or q of one, 0 < p < q < 1. This rate holds on
first use conditional on all previous audits. Work is one answer to
the same binary question. Given the truth and past, each next answer
is wrong with probability at most e, 0 <= e < 1/2. Allow dependence,
different error laws across windows and hypotheses and adaptation to
the observed query history. A private random decision is hidden until
taken. There is no other informative signal. A policy must decide
almost surely. Require error at most alpha in **each** direction
uniformly over those laws. Take the worst expected work separately
under each hypothesis, then their maximum.

At an integer cap d >= 1, use one window and any stopping rule taking
1 to d answers. For any two admissible laws of its potential answers,
divide the relative entropy of the stopped observations by expected
work under the numerator law. Maximize over stopping rules, then
minimize over the pair of laws. Call this directional value c(d).
Use both choices of numerator hypothesis. There is **no** forced
disclosure of the truth at d.

Prediction: as alpha decreases to zero the minimax expected work
divided by log(1/alpha) tends to the larger of the two reciprocals
of sup_d c(d). A single family of procedures should attain both
directional constants without returning to older windows. Test whether
the assertion still holds when the answer law responds to continuation.
A proof for fixed independent errors alone does not count. A strict
gap, invalid interchange of extrema, or impossibility of implementing
the proposed decisions with the specified private randomness defeats
the argument. Report any one-sided result separately.

## Check and failure conditions

1. Try to bound arbitrary interleavings by a prefix potential for
   each finite law. Avoid assigning the final vote a known truth.
   Try to obtain attainable decisions from relative entropy by
   separating convex sets of response laws, with no knowledge of
   which law is active. Account for all pilot and stopping costs.
2. Require the exact perfect-answer limit. Check loss of distinction
   at e=1/2. Contrast with a copied first vote that satisfies only a
   marginal guarantee. A nonzero limiting rate for that copied law
   when first votes can coincide is a failure of the control.
3. For p=3/4, q=11/12, e=1/5 compare deterministic fresh batches of
   1 through 15 votes. At each size use every integer threshold
   from one to the batch size. Bound errors by the independent
   ceiling within each true class. Use zero guaranteed information
   if the two reachable positive-rate intervals intersect. For
   separated intervals evaluate directional Bernoulli relative
   entropy between the closest endpoints per vote. Compare a
   sequential boundary at +2 and -4 (yes minus no) using the same
   endpoint rule and a proved upper bound on expected batch cost.
   This last comparison is a sufficient guarantee, not a claim of
   exact minimization over all finite experiments.
4. Independently enumerate small binary answer trees and deterministic
   stopping rules through depth three. Verify the proposed one-window
   recursion for both directions on independent ceiling answers,
   perfect answers, and errors e after a yes and zero after a no,
   using e for the first vote. Check the finite-sample error bound
   induced by each proposed score under its allowed opposite laws.
   Keep the code in this directory with exact commands and outputs.

This analysis cannot establish a listener outcome, change a translation
check or certify a reviewer's reliability. The next measurement would
use blinded, independently known adjacencies after different answer
histories. A failure of conditional reliability or of stable fresh-window
sampling requires a new model.
