# Which four marks can one pulse actually produce?

29 December 2026 · @eugeneasib with OpenAI Codex · [T-5048](../../theories/current/two-inner-arrivals.md) · [Follow-up plan](exact-plan.md) · [Code](exact.py) · [Output](exact.txt)

**A common direct ray exists for 19,859 of the 23,280 triples left by the half-sample guard.** Among the 3,421 further exclusions, the sign check known before this follow-up explains 2,937. The remaining 484 meet our prediction of at least one new exclusion. Every surviving triple has a reconstructed source. There are no unresolved triples.

For example, (0, −1, 0, −1) passes the earlier checks. Its residual is +3 and its true final lag must be nonpositive. To reach +3 the true residual must be zero and the four rounding errors must all be extreme. This forces the two endpoint arrivals and both interior arrivals to equal −0.5. A finite source equidistant from the endpoints is closer to each interior receiver. The four arrivals therefore cannot all coincide.

## Same synthetic grid, two error budgets

| Per-mark tolerance | Earlier residual guard ≤ 3 | Further impossible | Possible in closed boxes | Of these, boundary only | Possible strictly inside |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.5 | 23,280 | 3,421 | 19,859 | 12 | 19,847 |
| 0.6 | 25,166 | 221 | 24,945 | 0 | 24,945 |

At recorded endpoint lag n = 0, all 22 and 25 survivors respectively admit strict solutions. Increasing the tolerance adds 5,086 feasible triples on the full grid. The stress row starts with the **sharper** guard in [the previous study](../../theories/current/two-inner-arrivals.md), so its starting count differs from the original stress test at limit 4.

## How to decide existence

Use sample units, receiver coordinates x = 0, L/4, 3L/4, L and marks m = 0, k, j, n. Here L = 9766/15. Let −q be the emission time, z the source coordinate along the line, ρ its perpendicular distance and R² = z²+ρ². The range floor is R₀ = 10L. Any solution has q ≥ R₀−w so q+m−w is positive throughout this grid.

Set A = R²−q² and y = −2z. Squaring the travel-time limits gives four linear strips

    l = 2q(m−w)+(m−w)²−x² ≤ A+xy ≤ 2q(m+w)+(m+w)²−x² = u.

At a fixed q and y we need a common A. This is equivalent to three sets of tests against **every** upper bound u−xy.

1. Compare every l−xy with every upper bound. These comparisons are linear.
2. Require y²/4−q² ≤ u−xy for a real ρ. This is just −(q+m+w) ≤ x+y/2 ≤ q+m+w, also linear.
3. Require R₀²−q² ≤ u−xy. At x = 0 this follows from q ≥ R₀−w. At positive x this sets an upper limit on y.

The first two steps give lower and upper lines for y as functions of q. Comparing every lower line with every upper line gives one interval of q, possibly empty. In step 3 the smallest allowed y is best. For each lower line y = a q+b, test

    (q+m+w)²−x²−x(a q+b) ≥ R₀².

The left side increases on the whole domain. Even the crude bounds |m| ≤ 652, sensor spacing ≥ L/4 and a ≤ 2·1304/(L/4) give derivative at least 2(R₀−652)−8·1304 > 0. It therefore suffices to check the right endpoint of the q interval. If unbounded, take any allowed q above R₀+w. The first timing box alone then enforces the range floor.

For open timing boxes the comparisons must be strict. Require a nonempty strict linear interval and positive range slack at its right limit. Continuity then allows a finite q just inside that limit. The code constructs it by bisection and stops on failure. For either rule choose y between its bounds and R² between its allowed extremes. Recover z = −y/2 and ρ² = R²−z². The code checks the four original travel-time boxes for each constructed source after clearing denominators.

## Boundary cases found after scoring

The twelve boundary-only triples have marks (0, −h−1, −h, −1) or (0, 1−h, −h, 1), with h = 1,…,6. The same extremal residual argument as in the opening example forces equal true endpoint arrivals. A source at z = L/2 with R = (3L²/16+h²)/(2h) gives the needed interior advance h. All twelve are possible with independent closed errors. Under a common deterministic nearest-sample clock, equal endpoint arrivals must receive the same mark. That leaves exactly **19,847** possibilities for that rounding model. The extra clock assumption is separate from the planned box comparison.

## Reproduction and limits

Run `python3 -IB experiments/two-inner-arrivals/exact.py` from the repository root with Python 3.10+ and [check.py](check.py) beside it. Codex also eliminated z before A in a separate implementation. The resulting affine upper bounds on A plus q² are increasing, checked by their derivatives at R₀−w. Both methods agree for every triple in the two marginal grids. All 8,040 earlier controls and the strict residual −3 witness pass. During development an unbounded interval could leave q as an integer, allowing floating-point division in witness checks. Explicit rational typing and a full rerun left all counts unchanged.

These are support counts under [the original assumptions](plan.md), including four healthy synchronized receivers. No recording or event data enter. The damaged Slope setup is excluded. Existence cannot certify a match, identify the caller or predict behavior. An independent next check would test known pulse locations and calibrated timing bounds on four intact receivers.
