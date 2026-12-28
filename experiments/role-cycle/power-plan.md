# How often would the conditional test decide?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Post-primary extension to [plan.md](plan.md). The first observed
example gave an upper tail just above 1/40. Both original examples
abstained even with no mistakes or indirect pairs. Conditional on the
first example's margins and differences the clean test rejected in
about 8.16% of samples at selected direct odds 8. Retain all these
results. This extension changes the sampling design for an artificial
power comparison. It leaves the score and threshold unchanged.

Suppose verified **direct** pairs are sampled independently in three
strata defined by unordered role pair. Stop at m pairs in each stratum.
Selection within a stratum must not depend on direction beyond the
visibility bound Γ = 2. Require independent cases, exact roles, no
hidden routes and no additional same-role counts. No field sampling
cost is inferred from this fixed set of eligible units. Compare m of
10, 20, 40, 80 and 160. In each stratum sample the forward count
independently as Binomial(m,p_i). Use these triples of probabilities

* (2/3,1/2,1/2), a null boundary with selected odds 2,
* (2/3,2/3,2/3), a balanced alternative with selected odds 8,
* (4/5,2/3,1/2), another alternative with the same selected odds 8.

Keep the one-sided upper decision limit 1/40 and require a unique
direction as in the original plan. Sum exact decision probabilities
over **all** three counts, including every value of the two differences.
Check by a second direct count at m = 10. Identify the first tested
quota reaching 80% correct forward decisions, if any, for each
alternative. Do not interpolate a smallest sample or promise monotonic
power. This measures a different quantity from the original power
conditional on the observed differences.
