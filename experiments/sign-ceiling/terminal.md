# When no fixed budget can give even 50% success

[Added after the growth calculations](uniform-plan.md). This statement
does not require the simulated counts. It applies to independent groups,
including nonidentical laws and repeated visits nested in a group.
Fix the group count and the analysis in advance. Do not monitor crossing
or choose among several analyses.

Let Yᵢ be the log of the **largest** possible factor for group i,
using all absolute differences with their original weights. For an
inactive group take Yᵢ = 0. At the .10 s margin each lies between
log(.955) and log(1.855) since the two waits are capped at 2 s.
Suppose the Yᵢ are independent and the **sum** of their expectations
is nonpositive. Then

**P(any assignment of signs can pass the fixed test) < 1/2.**

This strengthens an earlier 5/8 bound by moving the comparison point
in the proof. It drops the count requirement. It is a statement about
a design law. A negative log from one observed panel cannot supply the
hypothesis on expectations.

## Proof

The sum S of Yᵢ must reach log(20) > 2.9. Let V be its variance.
For V ≤ 8, the one-sided variance inequality gives

    P(S ≥ log(20)) ≤ V / (V + 2.9²) ≤ 8 / 16.41 < 1/2.

Indeed, apply the squared-moment bound to S − E[S] + V/2.9 at
2.9 + V/2.9. This also handles V = 0.

Now V > 8. Write Xᵢ = (Yᵢ − E[Yᵢ])/√V, W = ΣXᵢ and Wᵢ = W − Xᵢ.
The sum of E[Xᵢ²] is one. Each Xᵢ lies in an interval containing
zero of width at most b = .7/√V < 1/4 since log(1.855/.955) < .7.
Set x = 3b. It suffices to bound P(W > x + b) since S ≥ log(20)
implies W > 4b.

### A comparison function

Use a shifted solution of the normal Stein equation at zero. Define

    f(w) = −½ ∫₀^∞ exp(−|w|t − t²/2) dt,      g(w) = w f(w).

The function f is absolutely continuous on every finite interval.
For w ≠ 0 integration by parts gives

    f′(w) = g(w) + 1{w > 0} − ½.

Also g is 2/3-Lipschitz. By parts again

    g′(w) = −½ ∫₀^∞ t² exp(−|w|t − t²/2) dt,

including its continuous extension at zero. Its magnitude is at
most √(π/8) < 2/3.

### An independent replacement

Independence and centering give E[Xᵢ f(Wᵢ − x)] = 0. Hence

    E[g(W − x)] + x E[f(W − x)]
        = E[W f(W − x)]
        = Σ E[Xᵢ² ∫₀¹ f′(Wᵢ + tXᵢ − x) dt].

For each i take an independent copy Xᵢ* and write W* = Wᵢ + Xᵢ*.
This has the law of W and is independent of Xᵢ. The integration
point is within b of W* − x since tXᵢ and Xᵢ* belong to the same
interval for 0 ≤ t ≤ 1. Thus the integrand is at least

    g(W* − x) − (2/3)b + 1{W* > x + b} − ½

almost everywhere whenever Xᵢ ≠ 0. Zero increments contribute zero.
Multiplying by Xᵢ², averaging and summing cancels the g terms and gives

    P(W > x + b) ≤ ½ + (2/3)b + x E[f(W − x)].

Since E|W − x| ≤ √(1 + x²) ≤ 5/4, integrate only up to one and
use Jensen's inequality on the exponential, then t² ≤ t, to get

    −E[f(W − x)] ≥ ½ ∫₀¹ exp(−7t/4) dt
                 = (2/7)(1 − exp(−7/4)) > 2/9.

The strict inequality follows already from the cubic expansion of
exp(7/4) with positive remainder. As x = 3b, this gives
P(W > x + b) < 1/2. No continuity assumption on the data was needed.

## Limits and sharpness

For iid groups with zero best log expectation and positive variance,
the central limit theorem gives a limiting probability of 1/2 for
the best product alone. For instance use one pair per group with
magnitude 0 or 1 and choose the probability of 1 as
−log(.955) / (log(1.405) − log(.955)). The minimum counts are
automatic from ten groups onward. Thus no smaller uniform constant
works. With positive expected log in the iid design the all-favorable
product eventually clears 20 in probability when support grows.
With dependent groups the replacement argument need not hold. With
repeated looks, the probability of ever passing need not obey the
terminal bound. Other factors or tests require their own analysis.
