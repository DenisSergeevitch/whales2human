# A limit for a new study with feedback

[Next-start profiles](listener-cycle-power.md) treat opportunities as given. A response could create or destroy later opportunities. Can we bound the power of a design that lets this happen?

This is a post hoc design calculation for the [phase forecast](../theories/failed/listener-cycle.md). It requires a rule fixed **before collecting new responses**. The squared contrasts sum to 9.209 and 22.324 on the two screened panels (9.151 and 22.349 without screening). Those are realized totals. They do not justify substituting any of these numbers as a cap.

## Claim and scope

Compare two fully specified trajectory laws indexed by h = 0 or 1. Before each binary response, the same recorded past under the two hypotheses determines p, q and d. Conditional on that past the success probabilities are p and q. Assume

    |logit(q) − logit(p)| ≤ |βd|.

Take β = log M. The proposed equality logit(q) = logit(p) + βd suffices. For deterministic hazards require the same deterministic outcome under both laws. All other transition kernels, including initial observations, within-bin event details, covariate updates and any extra feedback, must be identical conditional on the same history and the current response when available. They may depend arbitrarily on that history. In particular later clock availability and future values of d can differ in distribution across hypotheses. Independent ticks and independent dates are unnecessary.

Choose a fixed B ≥ 0. Enforce Σ d² ≤ B on every possible path. At the first would-be excess stop **before** drawing the response or revealing any other outcome-dependent information. A deterministic upper bound for the complete stipulated design also suffices without an explicit stop. Then every test of size at most α has power at most

    Φ(Φ⁻¹(α) + √(2π B) |β| / 4).

A conditional odds statement given only the displayed fitted features is insufficient if additional history changes the odds contrast. No calibration of a whale's actual conditional hazard is implied.

## Proof

Write φ and Φ for the standard normal density and CDF, c = √(2π)/4. For z ≥ 0 let F(z) = cφ(z) − Φ(z)Φ(−z). Both F(0) and its limit at infinity are zero. Its derivative is

    F′(z) = φ(z) [2Φ(z) − 1 − cz].

The bracket starts at zero. Its derivative 2φ(z) − c decreases strictly from a positive value to −c. The bracket tends to −∞ and therefore has exactly one positive zero. F first increases, then decreases to zero. By symmetry F ≥ 0 everywhere. For z = Φ⁻¹(logistic(x)) the derivative dz/dx = Φ(z)Φ(−z)/φ(z) ≤ c. Equality at zero gives the sharp uniform Lipschitz constant for this transform. Consequently the required squared separation r = [Φ⁻¹(q) − Φ⁻¹(p)]² is at most c²β²d². Assign r = 0 for shared deterministic outcomes.

Give an oracle a single total G distributed as Normal(hR,R), where R = c²β²B and the second parameter is variance. I show how the oracle simulates the entire transcript using a common algorithm that never observes h. For R = 0 both laws agree. In general maintain a private remaining G and R. Conditional on the transcript exposed so far, G has law Normal(hR,R). At a response with 0 < r ≤ R draw an independent standard normal Z and split

    I = (r/R)G + √[r(1−r/R)] Z.
    Gnew = G − I.
    Rnew = R − r.

Conditional on the exposed transcript these two totals are jointly Gaussian, with means hr and h(R−r), variances r and R−r, and covariance zero. This also covers r = R with deterministic zero remainder. Report a success exactly when

    sign(q−p) I/√r ≥ −Φ⁻¹(p).

The conditional success probabilities are Φ(Φ⁻¹(p)) = p and Φ(Φ⁻¹(p) + sign(q−p)√r) = q. Independence of the remainder preserves the conditional invariant after reporting the bit. When r = 0 use a shared Bernoulli(p) draw, including deterministic p, and spend nothing. Draw each common transition with fresh auxiliary randomness. All steps are legal because the budget guarantees r ≤ R. The simulation also reproduces adaptive stopping and resets. Use a single shared rule on the realized history, never revealing G or the extra random draws to the simulated experiment.

Any test of that generated transcript induces a randomized test of the single initial total with the same errors. For R > 0 its Gaussian log likelihood ratio is G − R/2, so the most powerful size-α decision rejects above √R Φ⁻¹(1−α). Its power is the displayed bound. For a countably infinite transcript with standard measurable state spaces the same construction matches every finite prefix and hence the trajectory law. No formal appeal to independent future features or a fixed number of steps is needed.

This argument also works with a sharper deterministic bound on Σr over all histories. It is an upper envelope for a pair of trajectory laws. It need not be tight, and it does not provide power for a fitted regression or for the project's whole set of success criteria.

## Consequences

For 5% size and 80% target power, B must be at least [(Φ⁻¹(.80) − Φ⁻¹(.05))/(c|β|)]².

At a hypothetical cap of 10 the power limits are .39310, .86484 and .99824 for M = 2, 4 and 10 (rounded up). To reach .80 power the cap must allow at least 32.76855, 8.19213 or 2.96945 respectively (rounded down). These are necessary conditions. Even a large cap cannot guarantee the design reaches informative states. See [computations](listener_cycle_limits.py).

## If the rule has no cap

Use B here for a random total. Write B = ∑d² along the actual path. A Bernoulli logit change h costs at most h²/8 in relative entropy in either direction. Indeed the relative entropy is a Taylor remainder of log(1 + exp z), whose second derivative is p(1−p) ≤ 1/4. The log likelihood ratio is a sum of conditional increments. Terms other than those for the hazard cancel. Averaging under the alternative gives

    KL(Q || P) ≤ E_Q[B] (log M)²/8.

Reducing the observations to a binary reject/accept decision cannot increase this divergence, by the log-sum inequality. If power is ≥.80 and size ≤.05, the binary divergence is at least .8 log(.8/.05) + .2 log(.2/.95). With M = 2 this requires E_Q[B] ≥ 31.744. Reversing the laws gives E_P[B] ≥ 22.339.

For an uncapped experiment let S denote its natural realized sum. For each fixed B, a capped version of a test can force non-rejection if the next step would exceed B. This agrees with the original on paths with S ≤ B. For rejection event A and Gaussian envelope U_B,

    P₁(A and S ≤ B) ≤ U_B(P₀(A and S ≤ B)),
    P₁(A) ≤ U_B(α) + P₁(S > B).

The second bound needs an alternative-law tail bound to be useful. Neither formula is conditional on the observed S. A random budget chosen from common pre-experiment data can be handled conditional on those data if the level is controlled conditionally as well.

## Two pitfalls

* Marginal odds fail. With one shared uniform U and outcomes 1{U ≤ pᵢ} or 1{U ≤ qᵢ}, take p = (.5,.5), q = (.5,2/3). The marginal log odds changes match β = log 2 and d = (0,1). Reject on disagreement. Size is zero and power 1/6, larger than the putative size-.05 upper .113046. The full conditional laws violate the stipulated odds model.
* Conditioning on realized exposure fails even with valid conditional hazards. Use p = .5, q = 2/3, d = 1 for seven draws. Stop at seven for all failures, or for all successes with independent probability 1/19. Otherwise take one more draw. Given S = 7, a test rejecting the all-success stop has size .05 and power 128/147 = .870748, exceeding .310078 computed using B = 7. The joint probabilities .000411 and .003080 obey the valid joint bound .014048.
