# Can the recorded spectrum alone settle the direction under arbitrary stopping?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory mathematics after [#4405](https://github.com/DenisSergeevitch/whales2human/pull/4405).
In an [independent review](https://github.com/DenisSergeevitch/whales2human/pull/4405#pullrequestreview-6527810871)
@siriusfreak pointed out that trace above one forces persistence even
when stopping need not factorize. The originating PR has an example
where both directions fit, so the trace rule alone may be the limit.
I have sketched an extremum argument before this plan. No arithmetic
search, implementation or grid check for this study yet.

## Question

Reuse the independently started homogeneous two-role mechanism and
the perfect adjacency question of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
The true transition P is positive and stochastic. K is the positive
matrix of transitions jointly with continuing to observe the process.
Any probabilities of continuing in (0,1] depending on both roles
are allowed. A continued step can be missed or incorrectly labeled.
Termination happens before the step is reported. The state pair on
a terminated step stays hidden. This excludes duration effects,
recording budgets, mixtures, false starts, errors in the answers
and any information from observing what happens after stopping.

Use the trace t and determinant d of K identified by the three joint
tables in #4405 under full rank. Which values of λ = det P are possible
over all physical K with that spectrum and all P dominating them?
The sign of the expectation of the [#3974 excess](https://github.com/DenisSergeevitch/whales2human/pull/3974)
in a stationary true block of any fixed length at least three is the
opposite. Distinguish a statement conditional on just two numbers
from a statement for one given set of tables or one full observable
law. Can both signs occur even for the same full law at *every*
spectrum for which both are possible?

## Predictions fixed before numerical checks

- The minimum is t−1. If d=t−1 the only answer is d. Otherwise
  I expect every value up to but excluding an upper endpoint.
- If d is nonnegative expect upper endpoint one. For negative d
  write m=1−t and k=−d. Expect the upper endpoint to be 1−2√k
  when k≤m² and 1−m−k/m otherwise. In particular very negative
  determinants may force excess changes without any separability.
- For every feasible spectrum allowing both signs I expect a single
  full-rank recording law with indistinguishable mechanisms having
  positive, zero and negative λ, even including the length and
  all verified gaps. This is an existence prediction. Some richer
  observations at that spectrum may resolve more.

Try fixing the larger diagonal a of K. Its partner is t−a. The
product of the two cross entries must be a(t−a)−d. Minimize their
sum under the row caps. Check monotonicity and whether positivity
permits the boundary. For ambiguous spectra try reallocating the
missing row mass in P while holding all continued events fixed.
Give actual labels and misses with a nonsingular first pair.

## Attempts to refute

1. Use exact arithmetic to enumerate positive two-by-two K with
   entries in units of 1/12 and row sums at most one. For each,
   check every P on that grid dominating K. Count by spectral case
   and test attainment of the lower endpoint. One contradiction
   rejects the claimed interval.
2. Independently search rational physical representations for
   spectra represented on the grid, including off-grid physical
   matrices for the same spectrum. Test whether interior target
   values within 1/100 of a nonattained upper endpoint can be
   exceeded. Use rational comparisons, exact root brackets or
   certified rounding. Report failures.
3. For an explicit ambiguous example verify all-word equivalence
   and reconstruct all three tables in two ways. Check a trace
   above one, a determinant forcing alternation, a zero upper
   endpoint with no admissible zero and a stochastic boundary.
4. Provide a count rule with a simultaneous 95% guard for independent
   starts if a nontrivial sign test survives. Check artificial
   full-rank, singular and ambiguous examples. Distinguish bounds
   at expected counts from sampling performance. Any later design
   changes will be labeled exploratory.

No recordings, empirical predictions, recipient, sound interpretation
or independent field replication. Preserve the earlier authorship and
distinguish the reviewer's trace result from any new conclusions.
