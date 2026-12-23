# How much could the next marked start reveal?

[Additional plan](listener-cycle-power-plan.md) after the [listener-cycle forecast](../theories/failed/listener-cycle.md). The planned 57-clock exercise can give one wearer several starts before its previous-start clock resets. Here the observation is **which clock contains the next start, or none**.

## First hold all labels independent

In the [initial calculation](listener-cycle-plan.md) the two sets of start probabilities are logistic(z) and logistic(z + w), with z the frozen baseline log odds and w = d log M. Here d = C(G−H). Even a perfect test can miss an interaction if measured phase usually agrees with the clock. For an event of size α and power γ, Cauchy–Schwarz bounds the joint square-root affinity ρ above by √(αγ)+√((1−α)(1−γ)). Compute ρ as the product of the one-clock affinities. If ρ > √α, the upper limit on power is (√α ρ + √(1−α) √(1−ρ²))².

Further calculation after seeing those bounds. The optimal test sorts possible binary vectors y by log likelihood ratio w·y minus a common constant. Round each weight to a multiple of .0001. [Convolve](listener_cycle_limits.py) the resulting integer scores under both **original** probability laws. Randomize at the cutoff bin for exactly 5% size. That attained power is a lower bound. Let c be the rounded threshold in log likelihood units, including the original constant, and ε the original minus rounded coefficients. Every rejected vector has likelihood ratio at least exp(c + ∑ min(ε,0)). Every accepted vector has ratio at most exp(c + ∑ max(ε,0)). Replacing up to .05 of null mass can gain at most .05 times their difference. Use ordinary double precision. Check by enumeration on small cases and one opportunity per bout, choosing largest absolute d and earliest tie. Choosing that opportunity can itself require future information.

| Later views | Active | M = 2 | M = 4 | M = 10 |
| --- | ---: | ---: | ---: | ---: |
| Screened | 55 | .13307–.13322 | .27402–.27426 | .52326–.52355 |
| One per bout | 9 | .08658 | .14162 | .24961 |
| Screened alternate | 85 | .31371–.31403 | .77775–.77804 | .99253–.99256 |
| One per alternate bout | 13 | .17616 | .43931 | .79964 |
| All marks | 57 | .13352–.13369 | .27462–.27485 | .52256–.52286 |
| All marks, alternate | 88 | .32138–.32173 | .78766–.78796 | .99316–.99319 |

The planned affinity limits for all 57 were .24152, .48007 and .75226 (rounded up). With one per bout the limits were .14461, .26758 and .45524. As a dependence stress draw a single uniform per bout, comparing every probability in that bout to it. Recalibrate the independent score on 100,000 such null draws of the panel. In separate simulations of the same size, rejection rates were .0492, .0488 and .0495 under the null and .0895, .1464 and .2569 under the alternatives (Monte Carlo standard errors ≤.0016 per estimate, conditional on calibration). These rates describe one test and one dependence model. They do not bound other tests.

## Let a start end the opportunity

For a fixed list of risk intervals, let the chance p of a start in each next 200 ms depend arbitrarily on the full preceding history. Allow the alternative chance q to satisfy

    |logit(q) − logit(p)| ≤ |d| log M,

where d is the supplied phase contrast C(G−H). Even the sign can change at each clock. At p = 0 or 1 set q = p. The test can know both mechanisms. Only the conditional start probabilities differ. Other information follows the same conditional laws. This setup permits dependence through observed history. It restricts how much the two hypotheses can differ **conditionally**. Bounds on marginal chances alone would be insufficient.

At the first qualifying clock t for each previous wearer start b, choose the latest outside opening s already aged [0.2,0.8) s. Reserve clocks from t while the same opening remains under 0.8 s old and the wearer start is at most 8 s old. Under no new wearer start, all their contrasts can already be computed. The last clock is at most t+0.4, so all required pitch samples precede t−0.6. A later cue cannot extend this reservation. After expiry reserve again if a new qualifying clock occurs while b is still current. Preserve the whole reservation even if a wearer start interrupted it. The simulated first start skips **all** remaining clocks for b. Clocks with d = 0 can be omitted because p = q there and the most favorable design is free to skip them.

| Later views | Reservations | Distinct b | Potential clocks | Observed clocks | Observed starts | Power upper at M = 2 | M = 4 | M = 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Screened | 25 | 23 | 65 | 55 | 7 | .25487 | .61680 | .93796 |
| Screened alternate | 39 | 36 | 91 | 85 | 4 | .42048 | .88285 | 1 |
| All marks | 26 | 24 | 68 | 57 | 8 | .25497 | .61702 | .93809 |
| All marks, alternate | 40 | 37 | 94 | 88 | 4 | .42080 | .88320 | 1 |

All bounds allow 5% false positives. Even doubling the odds per unit of contrast would be hard to detect on either profile. These are upper bounds for the stated designs. A high bound does not establish useful power.

A deliberately generous stress carries each b that reached its first 200 ms grid point of age ≥1 s before another start through age 8 s as if there were no reset. Use the recorded pitch and outside marks throughout. Each hypothetical interval still ends at its first simulated start. The screened panels now offer 119 and 202 possible clocks in 33 and 60 intervals, with upper bounds .65045 and .75392 at M = 2. Without screening the main panel offers 122 active clocks across 34 informative intervals and the alternate 214 across 64. Doubling gives power at most .65050 and .77314 respectively.

The tables treat the resulting ordered lists as fixed inputs to new next-start experiments. Enrollment depends on the original histories. Later reservations may exist because earlier clocks had no start. Extended schedules can use motion after an actual start and can overlap. Neither table bounds the power of every possible trajectory on these dates. The original sensor filtering and the retrospective assignment of roles remain limitations.

## Why this bounds power

For a remaining sequence and any null weight x in [0,1], maximize

    F(x) = sup [ (1−x) Q(reject) − x P(reject) ]

over all allowed pairs of mechanisms and all randomized tests. With no observations left this is max(0,1−2x). Each fixed test and pair gives an affine function, so F is convex. A size .05 test has power at most [F(x)+.05x]/(1−x) for any x < 1.

Work backwards. For a branch with probability a under P and b under Q, its weight is w = xa + (1−x)b. Its contribution is at most w times the child F at xa/w, or zero when w = 0. For a start use (p,q) and skip to the next interval. For survival use (1−p,1−q) and advance one clock. Add the contributions and maximize over allowed hazards. This allows different future choices on every history. Summing common ancillary transitions cannot increase the envelope because it is already a supremum over those future choices.

### Numerical guarantee

The [implementation](listener_cycle_stop.py) checks one-step exact optima and 480 small trees by enumeration. It uses only the supplied contrasts. It increases each |d| to the next .001 grid point if needed. With this value n/1000, it chooses integers L,D with L²⁰⁰⁰ ≥ D²⁰⁰⁰ Mⁿ. This enlarges the maximum odds ratio to r = (L/D)². Fractions of the fitted phase are floating-point inputs. The following bound is conditional on those inputs.

* Keep x on a grid with K = 500 steps. Between grid points use the chord joining neighboring upper bounds. Convexity ensures this is an upper bound.
* At fixed p and fixed choices downstream the objective is affine in q. It therefore suffices to check q = rp/[1+(r−1)p] and its opposite obtained by interchanging start and survival. Include p = 0 and p = 1.
* For the increasing-odds curve let H = 1+(r−1)p. Space J = 50 steps uniformly in 1/√H. Since q = r(1−1/H)/(r−1), its maximum departure from the chord between H = A and H = B occurs at H = √(AB). It equals r(1/√A−1/√B)²/(r−1) = (L−D)/[(L+D)J²]. Reflection has the same error.
* Hold the two child policies and tests fixed. The objective is affine in p and q. Linear interpolation along a chord cannot exceed the larger endpoint value. Moving off that chord costs at most (1−x) times the departure above, since the two alternative rejection probabilities differ by at most one. This remains true for the best downstream choices. The evaluated grid pairs need not themselves satisfy the odds limit. They use the same admissible downstream policies, whose rejection probabilities lie in [0,1]. Rounding p and q down in units of 10⁻⁷ adds at most 10⁻⁷ to the weighted objective per clock.
* Errors bounded by A + (1−x)B propagate through the branches with exactly those same weights, because the two branch masses sum to one and their alternative portions sum to 1−x. They also interpolate exactly across x. Charge both errors for every active clock, even those skipped on a particular path. The code rounds the remaining objective up in units of 10⁻⁸ and minimizes the final power upper bound over the grid, rounding upward to five decimals.

The three grids affect tightness. These allowances cover choices between grid points and arbitrary decisions from the simulated series. See [the feedback case](listener-cycle-feedback.md) if the list can change.
