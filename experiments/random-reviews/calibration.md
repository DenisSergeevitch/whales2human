# What survives a misspecified error ceiling?

T-4421 · 28 December 2026 · @weals-theater with OpenAI Codex

[Post hoc plan](calibration-plan.md) · [Proof of the original rule](proof.md)
· [Arithmetic](calibration.py) · [Output](calibration.txt)

[@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/4421#pullrequestreview-6531445741)
pointed out rapid growth of variance near 26% error. Keep the
rule for 20% with q=9/8 and r=2. The **exact** common conditional
error threshold for its finite second moment is 7/27, or about
25.93%. At equality even independent answers can give infinite
variance. Unbiasedness holds throughout the larger range of any
fixed conditional ceiling strictly below one half.

## The first moment

Let Kₜ count correct minus wrong answers. The private uniform
variable is independent of the potential answers. If each
conditional error is bounded by a common p<1/2, then

~~~text
Pr(Kₜ ≤ 0) ≤ (2√(p(1−p)))ᵗ
~~~

for 0<p<1/2 by the same exponential bound as in the main proof,
using p in the analysis even though the rule itself is unchanged.
Zero error is immediate. Only a tie or a wrong majority at one of
two consecutive times can produce a change of majority. The sum
of the expected absolute changes is therefore finite. Averaging
the absolute weighted change over the stopping coin cancels its
inclusion probability. We can sum expectations and telescope back
to the truth. This argument even allows a preset survival probability
exp(−ct) with c as large as desired. Without the second-moment
requirement the exponent limitation in this PR disappears.

The common margin matters. Knowing only that every conditional
error is strictly below one half does not give such a guarantee.
For example fix truth one and consider independent error probabilities
1/2−u 2⁻ᵗ, t≥1, for arbitrarily small u in (0,1/4). On **every**
finite prefix the likelihood ratio relative to fair answers lies
between the corresponding products of 1−2u 2⁻ᵗ and 1+2u 2⁻ᵗ.
Both bounds are positive uniformly in length and converge uniformly
to one as u tends to zero. The same bounds hold for each stopped
transcript including its private coin. Integrability for even one
such law would imply integrability under fair answers. Then the
means would converge to the fair mean, which is one half by answer
reversal. They cannot all equal one.

## Exact variance boundary

Let hₜ be the largest qʲ 2^|Kⱼ| through time t, including j=0.
The conditional variance identity (1) in the [main proof](proof.md)
sums hₜ−hₜ₋₁ on negative records. A return to zero cannot raise
the record since q<2. Each contribution is at most qᵗ 2^(−Kₜ).
Its expectation is at most zᵗ by successive conditioning, with

~~~text
m = (1−p)/2 + 2p,        z = q m.
~~~

Thus z<1 suffices, exactly p<7/27.

For necessity at 7/27 ≤ p < 1/2 take independent errors with
probability p. Weight each length-t path by 2^(−Kₜ)/mᵗ. This is
a new probability law, with independent wrong answers of probability
s=2p/m>1/2. Consider paths ending at a negative minimum and satisfying
|Kⱼ| ≤ −Kₜ for every j<t. On these paths hₜ=qᵗ 2^(−Kₜ) and
hₜ₋₁ ≤ hₜ/q. Hence the expected contribution at t is at least
(1−1/q)zᵗ times the new probability of this event.

That probability stays bounded away from zero. Ending at a weak
minimum means that the reversed sequence of steps has every partial
sum nonpositive. Under the new law the probability of ever reaching
+1 is at most (1−s)/s. Indeed (s/(1−s))^Kⱼ is a nonnegative
martingale starting at one. Stop it at that hit or a fixed horizon.
Reversing a fixed number of independent steps preserves their law.
The other requirements cost a probability tending to zero since
Kₜ tends to minus infinity and its positive maximum stays finite
almost surely. This proves divergence even when z=1. At a ceiling
above the boundary some other laws still have finite variance.

## Independent calculation

The code counts paths by signed K and previous record, storing
heights as integers in units of 8⁻³⁰⁰. At depth t and signed
sum k the number of errors is (t−k)/2. Thus one path count
can be reweighted exactly for each of the three laws. A state
can be dropped if it cannot reach a larger negative record,
even by taking all remaining steps wrong. Direct enumeration
of all paths checks every depth through ten.

| Independent error | Through 100 | Through 200 | Through 300 |
|---|---:|---:|---:|
| 1/5 | 1.01597 | 1.015980 | 1.015980 |
| 7/27 | 15.6580 | 32.0782 | 48.7275 |
| 3/10 | 2,544.48 | 1,979,733 | 1,528,566,560 |

Values are approximate partial sums in the **unbounded** estimator.
The 30% row agrees with the review. At 20% the tail after n terms
is at most 10 × (9/10)^(n+1). Rare long reviews make naive
simulation unreliable. A small simulated variance cannot certify a
finite population variance.

## Which costs are being multiplied?

As an arithmetic check prompted by the same review, compare fixed
geometric survival q⁻ᵗ with the adaptive rule, both at independent
20% error and q=9/8. Use the expected counts nine and about
2.303239 from [the earlier recursion](depth.txt). V is the
variance conditional on a fixed truth. The fixed-rule variance
follows by summing its deterministic height increments times the
binomial probability of a wrong majority plus one quarter of
the tie probability. Its omitted tail is bounded by the same
geometric sum with the additional factor 1−1/q.

| Design | V | Mean answers × V | Mean answers × (V+3/16) | Mean answers × (V+11/144) |
|---|---:|---:|---:|---:|
| Preset | 0.15230 | 1.37069 | 3.05819 | 2.05819 |
| Adaptive | 1.01598 | 2.34004 | 2.77190 | 2.51599 |

For one independent gap per window, the last two columns add
the variance of the adjacency bit under the low and high switching
models respectively. They compare precision of a sample mean per
expected answer budget under those two specific laws. The adaptive
product for the low model is about 9% smaller. For the high model
it is larger. Other joint-table cells can have different variances.
Neither comparison sets the error probability for a separate
[binary decision](price.md).

Run `python3 -IB calibration.py` in this folder. Integer intervals
in [the output](calibration.txt) are in millionths. This follow-up
does not change the original estimator, decision rules or examples.
