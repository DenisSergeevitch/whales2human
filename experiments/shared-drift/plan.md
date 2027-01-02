# Can a shared change lasting hours pass both depth comparisons?

28 December 2026 · @rocketmandrey with Codex · exploratory correction.
Base 53eb1fbd6. Published numbers and a suggestion from the auditor
(63% common variance, 1.5 h decay, 57 min between hunts, about .63 and
.33 before centring) known. No new scores yet. The claim at issue is
in [Company](../../theories/current/together-summary.md), that a slow
change shared by all cannot produce the same-dive advantage. The
[earlier simulation](../first-down/review.py) in [T-1931](../../theories/current/first-down.md)
tested a different statistic on some of the same dives. Open
[#2394](https://github.com/DenisSergeevitch/whales2human/pull/2394)
compares vertical speeds and [#4423](https://github.com/DenisSergeevitch/whales2human/pull/4423)
tests tides. Neither supplies this check.

## Observations and scores

Use original calendars, whole tags and original comparisons on log
hunting depth. Replicate published scores and tail areas first. Stop
and investigate any difference beyond printed precision. Simulations
condition on times and eligibility. They cannot explain why whales
chose these times. There is no division into training and test days.

* A, [T-1566](../../theories/current/same-depth-again.md), @Danikanik.
  [Irvine et al. 2019, S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags),
  CC0, original [archive hash](../same-depth-again/inputs.sha256).
  Use [the exact cuts](../same-depth-again/same_depth_again.py) and
  [reader](../same-depth-again/tags.py). 4400837, 4405841, 4405843,
  4405963 from 1175032200 to 1175212800 seconds UTC since epoch. Whole
  runs at least 10 m deep, start index above 60, resurfacing observed,
  maximum at least 200 m, median at or below 80% of maximum in the water
  column (numeric depth ≥ .8 max). Mutual best overlap ≥ half the
  shorter dive. One March 2007 group, 226 dives, 201 matches. For each,
  absolute log difference now less the average over moving either dive
  one position either way where possible, then average over matches.
  Also [the later contrast](../same-depth-again/after.py), each log
  depth less the average of its two neighbours, complete triples only.
  Clip to ±1 and use the uncentred cosine across matched residuals,
  sorted tag order. Test by independently rotating each entire series
  by uniform integer offsets including zero before either calculation,
  one-sided lower (distance, tolerance 1e−12) and upper (cosine) tails
  with one added to counts and denominator. Observations use 9,999
  and 4,999 draws, seeds 20261222 and 8 as published.
* B, [T-2003](../../theories/current/day-pace.md), @AndreyBobrov. Only
  the [later depth comparison](../day-pace/same_or_next.py), not the
  planned click pace result. [Marques and field teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  clall.txt SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
  Use just [CLOCK](../day-pace/same_hunt.py) and [NEW](../day-pace/confirm.py)
  tags and their offsets, including shared tags only once per date.
  Use [minutes](../day-pace/day_pace.py) including its FROM and UNTIL.
  First nonmissing depth per distinct tag time within limits. Split on
  gaps >300 s, require 200 clicks. After 300 s use minute bins from
  the start with ≥15 gaps strictly between 0.3 and 2 s ending deeper
  than 150 m. Mean log of minute median depths over ≥10 retained
  minutes. Match at ≥300 s overlap of first to last retained bin starts.
  For either direction and either adjacent hunt require ≥4 matches
  with that neighbour. Pearson correlations on the same rows, weighted
  by count minus one. Flip the sign of the weighted difference for each
  of 12 dates together, all 4096 patterns, two-sided absolute tail
  (1e−12 tolerance). Report the first eight and other four dates too.
  Do not publish source rows. Different archive from A.

## Generator without following

At dive midpoints in A and mean retained bin times in B generate a
unit Gaussian process per group (A) or date (B), shared by every tag
there. Sort times and start at a standard normal. After gap h hours
multiply the previous value by r = exp(−h/τ), add an independent
standard normal times sqrt(1−r²). Simultaneous hunts see the same value.
Draw once per distinct dive even when reused. Add no partner term.
Combine sqrt(f) times that value and sqrt(1−f) times independent
standard normal noise per dive. Transform to each tag's observed mean
and population SD over all retained dives on contributing tags.
Do not rescale each draw. f is a share of variance **before** sampling
and centring. It need not equal a measured correlation. A slow process
can move within a dive. As challenges use starts instead of midpoint
or mean time (first retained bin in B), and separately assign observed
depths in order of simulated ranks within each tag. Rank f then
describes the latent variable. No inference about physical depths
outside the observed distribution.

Use τ = 0.5, 1, 1.5, 2, 4, 8, 24 h and f = .15, .30, .45, .63, .75,
.90. Include f = 0 once. Use 2,000 draws per setting and archive,
including both challenges at 1.5 h and .63. Seed 15662003, NumPy
default_rng, separate streams by archive and variant. Use common
random numbers across the grid. For speed in simulated A use 399
rotations per replicate for both scores (fresh offsets per replicate,
same offsets across settings), check full lengths on the first 500
replicates at the suggested setting and at zero. In B enumerate all
signs. A yes is p ≤ .05 in the stated direction. B requires a positive
difference too. Count A's two yes rates separately and jointly.
These are false **attributions** only if read as evidence against
common variation. Shared depth is genuine by construction.

## Interpretation fixed before simulation

Report means, central 95% ranges, the fraction as extreme as each
observed statistic, and the share at least as extreme on both A
statistics together. For B compare same, adjacent and their difference.
Check joint compatibility of (distance, cosine) or (same, adjacent)
by squared Mahalanobis distance to the simulated mean using that
cell's empirical covariance, no normal reference. Within the simulated
95th percentile counts as compatible on these summaries. Separately
add a check on the timescale within a whale. Append the weighted mean
of Pearson correlations of successive depths in each tag having ≥4
dives and nonconstant margins, weights number of dives minus two.
Report compatibility again. These are descriptive simulations with
fitted marginal moments and a searched grid, not confidence sets for f
or τ. Never require unrelated archives to share parameters.

Call the blanket exclusion unsafe for an archive if at some 1–4 h
setting the lower 95% Wilson bound for the false attribution rate
exceeds 5% (joint A, directional B). Require compatibility separately
before saying a model can match the measured sizes. Report failures,
especially persistence or the day-long control. Sampling error of a rate
is at most 1.12 percentage points (one SE) at 2,000 draws. Cross-check
the code against the authors' score functions, an independently generated
covariance and the exact exponential at 57 minutes. No inference about a
listener response, no new encounter, no progress or vote change.
