# Is knowing the parity of missed events enough?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## A different observation experiment

The fixed-count comparison of [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and the registration question in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
meet in [#4245](https://github.com/DenisSergeevitch/whales2human/pull/4245).
Checking true adjacency gives a direct transition operator. Now
suppose a separate counter stores **only the parity** of the
number of missed starts between two retained ones. Zero, two
and four look the same. A positive flag cannot certify adjacency.
Can we still distinguish true alternation from persistence and a
mixture of both signs? Compare the number of these bits needed
with the number of exact adjacency bits. This is a question about
what information an auxiliary record would have to preserve.
There is no claim that a counter grouping true starts is available
or can be made from alternating labels.

Use the [same window and visibility assumptions](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md)
as the exact result. One stationary regime per retained window.
Two true states, irreducible transition matrix P=F+D₀+D₁ where
the three matrices describe misses and two retained labels jointly
with the next state. No false starts. Recording may depend on both
states. Assume eventual retention and a unique stationary retained
law. A regime with nonzero covariance at consecutive retained marks
is visible. At most r ≥ 2 distinct second eigenvalues λ of P among
visible regimes, with arbitrary nuisance variation within a level.
Use exact probabilities, correct order, interior gaps only, arbitrary
adaptive inspection after seeing all marks, no clock or supplementary
labels. The sign of expected excess changes against a permutation
of the counts in a fixed unselected true block of length at least
three is opposite λ in that regime. Exclude neutral levels from both
strict signs. They count toward r when visible.

## Forecast and strategy

This is exploratory mathematics. Codex derived the candidate
determinant identity and a separation approach before writing this
plan. No new arithmetic test has run. With n=2r−1 I predict **2n**
parity bits are necessary even with arbitrarily many retained marks
and suffice at some finite length. Compare n adjacency checks.
The forecast requires matching proofs. A universal procedure using
2n−1 parity bits defeats it. Leave any unclosed gap explicit.

* Let R=I−F and Q=R⁻¹(D₀+D₁). The signed even-minus-odd operation
  should insert C=(I+F)⁻¹R at the checked gap. Try recovering
  λ as det(I−C+2CQ)/det(I+C). The sign of a single mixture
  determinant need not represent the mixture. Build positive
  weighted moments 0 through n instead, using only observations
  on the same window and no regime label.
* Try representing a determinant by a word between two copies
  of I−Q, using the commutator of a mark operator A with Q to
  exchange the two eigendirections. Check the sign of the final
  weight for both positive and negative visibility covariance,
  and guard against singular mark operators. Every requested
  parity must precede an actual consumed mark. Give a finite
  length guarantee, without assuming it is optimal.
* For necessity use fixed retained operators and vary C on
  a positive open family across λ=0. With at most d questions
  the probabilities should have total degree at most d in C.
  Try to show that separating alternating λ levels approaching
  zero requires multiplicity n on an irreducible quadratic.
  Check openness in the original transition probabilities,
  inclusion of every answer transcript and whether many regimes
  at one level are essential.

## Planned checks

Construct rational miss and label kernels, test both signs of λ,
neutrality, both signs of h and zero visibility. Include singular
operators and asymmetric misses. Check even and odd probabilities
via a separate augmented-state first-return calculation. Evaluate
the moments for r=2 and 3 from signed word operators and compare
with the hidden-chain formula. Verify a mixture in which using one
average parameter would give the wrong support. Test a boundary
of the lower proof by restricting nuisance variation. Attempt to
supply an explicit pair of finite mixtures for r=2 in addition to
a general existence proof. No claim of necessity will rest on
rounding a numerical match. Include a deliberate incorrect analysis
that reads even parity as adjacency.

This concerns exact probabilities, no finite-power claim. False
starts, corrupted parity, gaps that cannot be matched between
records, intermittent auxiliary coverage or regimes changing
within a window would require different arguments. The input
will consist solely of synthetic laws and earlier mathematics.
