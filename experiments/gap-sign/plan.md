# Can we afford enough gap checks to name the sign?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Scope and prediction

[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
identifies a population sign using exact moments. Here the marked
law must be learned and verification is costly. Can a test protect
against announcing the wrong sign near a zero denominator, and what
must even a good choice of gaps cost? We expect the number of gap
checks needed for fixed power in the family below to grow as the
inverse fourth power of the role-report contrast. Try to prove this
both for a constructive procedure and as a lower bound allowing
adaptive selection in dependent lists.

Primary numerical prediction with report accuracy 3/4: even knowing
the marked law, **500** independent pair checks cannot give 80%
power at both named alternatives with at most 5% chance of a wrong
sign or a sign at a tie. Give the designer free choice of the observed
endpoints, with replacement from their conditional distributions.
Require a certified lower bound above 500 at **each** alternative.
Failure to clear this gate is inconclusive unless a procedure succeeds.
The 500 comparison follows the earlier budget example in
[#4030](https://github.com/DenisSergeevitch/whales2human/pull/4030).
That model allowed a persistent extra cue and checked true roles.
Our audit returns only whether the starts were adjacent in truth.
[#4036](https://github.com/DenisSergeevitch/whales2human/pull/4036)
addresses a fixed table. [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
had a different observation law. The older constructions and answers
are known. The sign rule and candidate bounds were derived before
this calculation. No whale records, source assignments, listener
forecast, new encounters or progress claim. This resolves uncertainty
about design and sample size under explicit assumptions.

## Fixed finite procedure

Assume a stationary irreducible binary Markov chain at every true
start. Conditional on the chain, independently at each step record
a joint miss or one mark drawn according to the ordered pair of true
roles on that step. A mark may include both recorders' detection
states and wrong labels. Require eventual detection, correct order
and links, no extras and stationarity of the retained process. Use
one common law. No persistent third state, history-dependent
ascertainment or timing covariates. The target is λ = 1−a−b for the
two true switch probabilities a and b. Negative means excess changes
relative to independent draws with the same true role proportions.
No conditional independence of the two recorders is needed.

A draw is **one** stationary triple of retained marks per independent
unit. Do not treat overlapping triples, dates sharing animals, or
channels on the same encounter as independent units. For a prespecified
pair of ±1 functions X,Y of single marks set

    u = E X₀, v = E Y₁, s₁ = E X₀Y₁, s₂ = E X₀Y₂
    g = s₁ − uv, h = 1 − u² − v² + uv s₁.

Take m independent calibration draws. Protect all four means for
each of K prespecified contrasts. Primary K = 1 uses the reported
bit (+1 for role 1, −1 for role 0, prefer left if both) for X and Y.
Secondary K = 4 includes in order the same contrast then indicators
coded ±1 for left only, right only and both, again X = Y. Choose
the largest absolute empirical g, breaking ties in the stated order.
These are alternative procedures, no choosing between them after
scoring. Clip intervals to [−1,1] with half-width sqrt(12/m) for
K = 1 or sqrt(15/m) for K = 4. Use simultaneous Hoeffding bounds.

Use fresh independent blocks, each comprising a candidate and two
independent reference draws. Keep the candidate only if its X₀
differs from the first reference's X₀ and its Y₁ from the second
reference's Y₁. Spend a verification on the first gap of every
accepted candidate. The reviewer must reliably tell whether zero
starts intervened (A = 1) or at least one (A = 0). No retries for
uncertain results. Abstain on any unresolved verification. Stop after
n checks, abstain if fewer than n acceptances in 8n blocks. For
accepted checks record Z = X₀Y₁(2A−1). Bound ρ = E[Z | accepted]
with half-width sqrt(9/n), clipped to [−1,1].

Test the identity and the sign rule

    2 λ g² = 2g² − (s₁−s₂)(g + hρ).

Evaluate the right side by ordinary interval addition, subtraction,
multiplication and squaring, without dividing by g. Square across
zero with lower endpoint zero. Intersect h with [0,4]. Round square
roots upward to multiples of 10⁻¹². Use exact fractions thereafter.
Abstain if h or g can be zero, intervals are inconsistent or the
final interval contains zero. Otherwise name its sign. Prove total
false declaration probability below .05 including calibration,
selection and screening. No optional stopping based on outcomes.

## Constructed family

Use the symmetric family of #4031. J has every entry 1/2, L = I−J,
k = −1/4, miss matrix F = J/2 + (1−z)L, detection matrix
D = J/2 + kzL. Rows index the previous role, columns the current
role. True transition is F+D. Compare z = 3/5 and 11/10 separately
with the tie z = 4/5. Use left only, right only, both with probabilities
1/4, 1/4, 1/2 given retention independently of roles. One binary
report per detection matches the new role with probability p, drawn
independently given the roles. Both instruments use that **same** bit
when both detect. Use p = 3/4, 5/8, 9/16, 17/32, and the blind p = 1/2
case. Thus t = 2p−1 measures available contrast. No exact miss counts,
role verification or physical timing.

1. Reconstruct probabilities of all marked triples with the first
   adjacency bit from F,D and the reporting mechanism. Check the
   formula including t = 0, the absence of differences in the
   unaudited law, acceptance and coin means. Also test a nonsymmetric
   control with a = 1/4, b = 1/2, retention (1/4,3/4,1/2,3/4) in
   order 00,01,10,11, report accuracy 3/4 and the same recorder mix.
   Substitute the unselected E[Z] for ρ alone and report whether
   the identity or the sign changes there.
2. At m = n = 2^j for j from 6 through 44, find the first sufficient
   size for each alternative and K by a conservative power certificate.
   Allow each calibration mean to differ from truth by sqrt(10/m)
   for K = 1 or sqrt(12/m) for K = 4. In the latter require the true
   label contrast to win for every such calibration. Allow the audit
   mean to differ by sqrt(6/n). Enlarge these ranges by the test
   half-widths before checking the sign. Include the chance of too
   few screens. Require a proven success probability at least .8,
   not an estimate conditional on making a declaration. Give the
   maximum number of independent units, including references. A
   sufficient size need not be necessary. Report failures and no
   passing size at zero information.
3. Separately grant the exact marked law. On fresh random endpoint
   pairs test using the coin count. With balanced labels all pairs
   can be used without references. Under λ = 0 compute its success
   probability from the sign formula. In each direction use the
   largest nonrandomized tail of mass ≤ .025. Use SciPy binomial
   cdf and survival functions with a 10⁻¹² safety margin at the
   cutoff. Report both powers and tie size at n = 500 and the first
   power of two as above reaching .8 for each direction. These are
   numerical comparisons. Keep them separate from certified bounds.

## What even targeted selection can buy

Compare each alternative to the tie by the chain rule for relative
entropy and the decision event. Any procedure with the stated power
and risk needs at least kl(.8,.05) nats, use 1.9 as a conservative
lower bound. Use the Bernoulli divergence upper bound (p−q)² divided
by twice the smaller of p(1−p) and q(1−q). Report conservative lower
bounds on the number of gap verifications.

* Fresh pairs can be chosen by either ordered mark without context.
  Take the maximum per-query bound over possible endpoint reports.
* Stronger experiment: give the analyst all marks in any finite
  number of independent stationary retained lists of fixed lengths.
  Allow arbitrary adaptive queries about any gap including immediate
  neighbours of previous queries. Repetition reveals nothing new.
  For each model use the largest absolute nontrivial eigenvalue γ
  among Q = (I−F)⁻¹ D, 2D and 2(Q−D). Bound the absolute left and
  right conditional role means before joining the queried edge by
  the nonnegative solution of b = (t + γb)/(1+tγb). Propagate the
  resulting probability interval under each model, allowing opposite
  endpoint errors for the two models. Keep conservative rational bounds.
  No assertive sign at zero information.
* Independently enumerate feasible symbol and adjacency histories
  in binary reported lists of lengths 2 through 5, with every other
  edge either unqueried or known 0 or 1. Sum all binary role paths
  and check each queried bit probability against the bound. A single
  valid counterexample defeats that bound. Explain why this finite
  check cannot replace the proof for arbitrary lengths.

From the repository root run `python3 -I experiments/gap-sign/check.py`
and `python3 -I experiments/gap-sign/budgets.py` with Python 3.12
and SciPy. Ask an independent analyst to check the identity, power
or lower bounds. Preserve any discrepancies. No family frequencies
are empirical frequencies.
