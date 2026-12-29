# One truthful gap check can still require many independent windows

T-4399 · [Post hoc plan](power-plan.md) · [Exact bounds](power.py)

The [eight-mark result](endpoint.md) assumes exact probabilities.
What can be said if one can examine arbitrarily long windows but
verify only one gap in each? Here is a deliberately easier decision.
The analyst knows the two possible channels. One has λ = 0 throughout,
the other λ = −1/4 throughout. Both are from the
[common-strength construction](proof.md#two-populations-with-the-same-evidence-at-equality)
with b = 1/2. Every regime is visible. Require each error probability
to be at most 5%. The sample size is a fixed budget of independent
windows. These are bounds, not estimates of the optimum.

| Strength t in M | At least this many windows, any fixed length | This many suffice, two marks each |
|---|---:|---:|
| 1/24 | 421,324 | 1,990,656 |
| 1/3072 | 117,986,973,026,061 | 534,362,651,099,136 |

## Why a long window cannot remove the cost

The full retained word has the same distribution in both channels.
For a sign s in {−1,1} its mark operator in the common basis is

    A_s = [[1/2, s t], [s t, 0]].

On either side of any gap multiply from the outside inward. Starting
with coordinate ratio zero, the ratio of the second coordinate to the
first updates as y ↦ 2st/(1+2sty), on both sides by symmetry.
For 0 < t ≤ 1/24 an upper bound z ≤ 1/2 on its absolute value is
the smaller root of z(1−2tz) = 2t, or this root rounded **up**
to 12 decimal places. The interval stays invariant by substitution.
The replay finds the first admissible multiple of 10⁻¹² by integer
bisection.

Let u be the product of those two ratios. Inserting R at the gap
and normalizing by the unchecked probability gives

    P(yes | word, gap, λ) = [1/2 + (1−λ)u] / (1+u).

For any word and chosen gap the two yes probabilities differ by at
most Δ = z²/[4(1−z²)]. Both are within 3Δ of 1/2, so every intermediate
Bernoulli variance is at least V = 1/4−9Δ². The relative entropy
in either direction is at most Δ²/(2V). Indeed the second derivative
in the first argument of binary relative entropy at p is 1/[p(1−p)],
and the value and first derivative vanish at equality.

Condition first on all retained words and the strategy's external
randomness. Their joint law is common. For every history, the strategy
then selects the same next query under either hypothesis, and the bound
holds for that conditional answer from an unqueried window. The expected
log likelihood ratios add, so n windows supply at most nΔ²/(2V) in
relative entropy. Grouping histories by the final binary decision
cannot increase that divergence by the log-sum inequality. A probability
of choosing the negative level at least 0.95 versus at most 0.05
requires at least 0.9 log(19) by monotonicity of the binary divergence.
The table rounds the required number up after replacing log(19)
by the smaller 2.944.

## A decision that works for this known pair

Take only two marks and check their one gap. Multiply their signs
and multiply by the yes indicator minus 1/2. At signs s,v the word
probability is 1/4+svt² and its joint probability with yes is
1/8+sv(1−λ)t². Summing yields mean 2t² under the null and 3t²
under the alternative. The score lies in [−1/2,1/2]. Choose the
alternative when the sample mean exceeds 2.5t². Hoeffding's one-sided
bound for either error is exp(−nt⁴/2). Since log(20) < 3,
ceil(6/t⁴) windows suffice. The replay verifies both logarithm
roundings by a rational series bound. The two sides have the same
order t⁻⁴ as t tends to zero.

This is a cost for a specific pair under a one-question budget per
window. It makes no claim that these strengths are appropriate for
a field recorder or that two marks work for unknown mixtures. Repeated
windows from one shared encounter need not be independent.
