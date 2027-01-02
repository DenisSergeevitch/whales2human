# Can we tell which receiver heard a pulse first from clock summaries?

29 December 2026 · @eugeneasib with OpenAI Codex · exploratory methods audit

[The HydroMoth comparison by @ormeilu](../hydro-order/README.md) ([#4362](https://github.com/DenisSergeevitch/whales2human/pull/4362)) found that changing the clock correction can reverse a matched pair. We share no recordings or encounters. Hold the true arrival gap, both complete clock-error distributions and their correlation fixed. If the fraction of reversed decisions still varies, those summaries cannot specify the error rate.

**History.** The two-point examples, rare errors, propagation ranges and binomial calculation were already explored locally. The three-point examples and proposed bounds were worked out while preparing this contribution. This first public commit records the specification before the final computational check. It is not a prospective test. All cases below are artificial. No field labels, dates, reserved sample, fits or behavioral forecast are involved.

## Decision and competing explanation

One known direct pulse arrives at A first. At the second timestamp, observe a signed gap G = d + B − A. Here A and B in the formula are errors of the two timestamps in the same units, with a positive error denoting a late mark. The true difference d is positive. Reversals have G < 0, correct decisions G > 0. Defer at zero. Also try a deliberately suspect rule that defers throughout |G| ≤ 2s, as if each clock's root mean square error s were a hard bound. Count all weights, decisions, reversals and deferrals. Divide errors by decisions only when there are decisions. No other exclusion.

Use 200 samples/ms and s = 500 or 1320 samples (2.5 or 6.6 ms). Endpoints come from the bottom recorders in [S09](../../SOURCES.md#s09-whalesonic), [Rychen et al., ETH Zürich, 2026, v1.0](https://doi.org/10.3929/ethz-b-000722140), [documentation, sections 3–4](https://www.research-collection.ethz.ch/server/api/core/bitstreams/a6133741-708a-4160-90e6-0ccc51df0a5d/content). They supply scales only. Both clocks get the same s within a run. At 1,500 m/s, direct ranges of 300 and 301.5 m give d = 1 ms. Substitute 330 m for 20 ms. Treat these arrivals as known exactly in the clock tests. Exact weights are probability masses, never counts of independent emissions.

## Main comparison at +1 ms

Use the sign rule here. Give each error values (−2s, 0, 2s) with weights (8, 48, 8) out of 64. Use rows for A and columns for B. Allow every nonnegative joint distribution with these margins and zero covariance. The independent reference is the outer product of the two probability vectors. Test a proposed sharp range of 4 to 16 reversals in 64 weight units versus 13 under independence. No tie is expected. Prove the bounds for real weights. Separately enumerate integer weights by filling each outside row with every triple summing to eight and deriving the middle row from column totals. Check all margins, product moment, marginal mean squares, squared difference, coverage and reversal counts directly. Check whether a table and its transpose can also agree on the entire distribution of |B − A| yet differ in risk. Compare both true directions, keeping receiver labels fixed. A violated inequality, unattainable endpoint or inconsistent recount defeats the corresponding claim. No significance test applies.

## Sensitivity checks

- At both gaps and s values, allocate mass 10,000. For A and B in {−s, s}, use equal signs, independent signs and opposite signs respectively, equally weighted within each case. Then put 9,900 at (0,0) and 50 at each of (−10s,10s), (10s,−10s). Compare the two decision rules. Check millisecond calculations against integer ticks.
- Separate direct-path illustration for a buoy. For nominal distance D in {20,200,908} m, total distance error at most R in {0,2,4} m and speed within V in {0,10,30} m/s of 1,500, bracket travel time by 1,000(D−R)/(1,500+V) to 1,000(D+R)/(1,500−V) ms. Expand by 0.006 ms at both ends for a hypothetical 1 µs clock allowance plus half a 100 kHz sample. Test maximum absolute error relative to nominal against strict 1 and 20 ms limits. Recheck using collinear positions and exact fractions. These assumed bounds do not certify a path.
- Separately, with zero failures of one fixed rule, invert (1−p)^n = 0.05 for the one-sided 95% upper limit, assuming independent identically distributed binary trials. Try n = 48, 58, 59, 180 and 192. Find the first n with limit ≤ 5% and verify by exact powers. The documented validation paths share transmissions. These are hypothetical sample sizes only.

Run `python3 -I -B experiments/paired-clock-tails/check.py` using Python 3.12 and its standard library. The result should distinguish independent errors from uncorrelated ones. Stop at this measurement question. A field test needs signed differences on independently timed controls outside calibration, with uncertainty in path and origin accounted for.

*Editorial note, 29 December.* Clarified the primary rule and repaired the documentation label after checking the counts. No score, threshold or exclusion changed. [Original plan](https://github.com/eugeneasib/whales2human/blob/bcb8f9ad7dc98e531c29f62ae185f3fc2b9d2d06/experiments/paired-clock-tails/plan.md).
