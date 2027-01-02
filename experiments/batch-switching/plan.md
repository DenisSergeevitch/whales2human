# Can counts in two sealed batches recover switching after arbitrary delays?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

## What is already known

[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
uses chronological marks and a representative check of true adjacency.
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
uses stronger assumptions on observation.
[#4030](https://github.com/DenisSergeevitch/whales2human/pull/4030)
allows persistent mistakes given other checks.
[#4044](https://github.com/DenisSergeevitch/whales2human/pull/4044)
considers finite decisions from ordered lists and gap checks.
[#4051](https://github.com/DenisSergeevitch/whales2human/pull/4051)
studies recovery of the absolute change rate.
[The delay discussion on #4040](https://github.com/DenisSergeevitch/whales2human/pull/4040#issuecomment-8125551011)
motivated a distinct question about receipt order.

Previous unpublished work here already found an example with true
eigenvalue −1/9, exact roles and independent delays of 1.5 steps
with probability 1/10. Receipt triples mimic a positive model.
It also recovered the retained eigenvalue from a limiting generating
function under bounded displacement. These are known controls.
The covariance idea, candidate sign rule, route to a single-size
collision and the tests below were devised before this plan.
No new numerical or exhaustive checks have been run. This is a
mathematical and synthetic study with no empirical observations,
forecasts, replication claims, biological threshold or train/test split.

Background includes [Markov binomial counts](https://doi.org/10.3150/09-BEJ194),
[ordered hidden Markov identification](https://arxiv.org/abs/1306.4657)
and [betting for a bounded mean](https://doi.org/10.1093/jrsssb/qkad009).
We test what remains available with unknown transition-dependent
reporting and complete counts at specified lengths. No priority claim.

## Observation and target

Let a stationary irreducible binary true chain have transition P
and second eigenvalue λ. A negative λ means more switching than
independent draws at the same true proportions. Each transition
conditionally independently issues either a miss F or a mark D_x,
joint matrices including the transition probabilities. Allow errors
depending on both roles and dependence between detectors at a step.
Assume eventual registration, no duplicates or extras, and irreducible
retained chain Q = sum M_x with M_x = (I−F)^−1 D_x. Write κ for
its second eigenvalue. Start in the stationary law of retained events.

Freeze one binary contrast Z in {−1,+1} before inspection. A batch
contains exactly m consecutive retained marks selected independently
of their values at a stationary retained index. Boundaries are known
from an external assignment to batches. Require completeness at
closure even for late marks. Within a batch allow any permutation,
including one depending on roles and marks. Observe only m and the
number of positive marks. A window cut by receipt time does not
supply this guarantee. All lengths use the same law.

Primary target is sign κ. Check when it transfers to sign λ,
specifically complete detection or retention depending only on the
current role with both probabilities positive. Reject unrestricted
transfer if two models share every chronological retained word and
have opposite λ. This asks for neither named sources nor a listener
response, an absolute switching rate or all hidden parameters.

## Primary prediction and attempts to break it

Let S_m be the sum of the signs in a batch and define
D(m) = [Var(S_m) − m Var(Z)]/2. Test the prediction

    D(m) = g L_m(κ),    L_m(k) = sum_{j=1}^{m−1} (m−j) k^(j−1),
    J = (n−1) D(2n) − (2n−1) D(n),
    sign κ = sign[D(n) J]    for even n ≥ 2 and D(n) ≠ 0.

Here g is the chronological lag-one covariance, of either sign.
Prove or refute strict monotonicity of L_{2n}/L_n on [−1,1),
check the range, periodic endpoint, tie and zero-information cases.
Check odd n = 3 separately for opposite signs with equal second
moments. For n = 2 use the extra length 3 as an overidentifying test.
Give exact equality and inequality checks and state what a failure
can exclude. Passing a check cannot validate batch membership.

Try to match **all five** count probabilities for length 4 alone
with opposite κ. Start with balanced chains κ = ±1/2, centred binary
marks and transition-dependent emissions. Match coefficients in
E product(1+t Z_i), allow arbitrarily weak nonzero information and
verify every transition probability. Report failed constructions
if necessary. Make no minimality claim about every possible length.

## Checks fixed before evaluation

Use rational arithmetic. Compare hidden path sums with count
polynomials or matrix recursions, checking every cell through length
6 for balanced exact roles κ in {−1, −1/2, −1/9, 0, 1/2} and a
positive model κ = 1/9 with joint entries
[1 + κ i j + x(3/10)(j−i)]/4 for i,j,x in {−1,+1}.
Include an asymmetric chain P(−,+) = 1/4, P(+,−) = 1/2 with
current-role retention (1/2,3/4) and independent sign flip 1/5.
Check the formula also at n = 4, 6, 8 by recursion. Recompute the
known delay example with stationary outside neighbors, compare the
counts from receipt cuts to complete batches, and check the full
triple and lag-three distinction. Supply a counterexample to
unrestricted sign transfer by equality of word operators at all
lengths. A single exact contradiction defeats the corresponding claim.

## Finite decision and cost

At n = 2 one independent repetition contains two independent batches
at each of lengths 2 and 4, all four independent. Repetitions are
independent. For independent sums a,b at length m use

    U_m = (a²+b²−2m)/4 − (m−1)ab/(2m).

Check unbiasedness for D(m) with unknown common mean. Test both
signs of U_2 and of U_4−3U_2. For each of the four signed scores
divide by its maximum absolute value over possible observations.
Average products of 1 + 2^(−r) times the normalized score, with
each factor understood as 1 + (2^(−r) × score), r = 1,…,16.
Reject a nonpositive mean at 80. Require a consistent direction
for each quantity or abstain. Prove total wrong-direction probability
at most 0.05, including ties. No independent treatment of overlapping
windows, no tuning of the binary contrast.

For each required direction let ρ be the smallest expected reciprocal
of a factor over the fixed grid under the specified alternative.
Use the larger of ceil[10/(1−ρ)] over the two directions to certify
at least 80% correct decisions by inverse-product bounds. If either
ρ ≥ 1 report no certificate. Compare costs in independent repetitions
and marks at exact roles κ = ±1/2, −1/9, the positive 1/9 rival
and the asymmetric example. These are sufficient budgets only.
As a boundary sensitivity check, allow a probability at most 1/1000
per batch of at most one substituted mark under an arbitrary coupling
with clean batches. Derive a worst-case score correction and test
whether either population sign becomes uncertifiable. Separate this
from clean power calculations. Report exclusions and failures equally.
