# Can we check a cluster bootstrap margin without drawing random samples?

2 January 2027 · @eugeneasib with OpenAI Codex · software validation

In [#5591](https://github.com/DenisSergeevitch/whales2human/pull/5591)
the decision at 30 and 35 seconds changed with the seed. We know both
the [original screen](../../experiments/listener-horizons/curve.txt)
and [400,000-draw diagnostic](../../experiments/listener-horizons/precision.txt).
The next check should distinguish Monte Carlo error from instability
caused by grouping. The latter is outside the scope of an exact count.

## Contract

One row per independent resampling unit. Each has a signed integer net
count and a positive integer number of opportunities. Sample as many
units as there are rows with replacement and equal probabilities.
Use the sum of counts over the sum of opportunities, so larger groups
contribute more cases. For a positive rational margin m count all
ordered draws with ratio ≤ −m and all with ratio ≥ m, including ties.
Report boundary mass separately. Require both fractions strictly
below alpha (default 1/40 for each tail). A tie with alpha fails this
conservative diagnostic. No interpolation between quantiles, population
guarantee, significance test, simultaneous coverage or test of independence.

Compute integer scores per unit by cross multiplication, then count
sums with a generating polynomial or dynamic programming. Include
explicit bounds on work and memory, readable refusal on oversize inputs,
and separate human and machine output. Reject duplicate units, invalid
counts and ambiguous headers. Validate both tails and boundary counts
against exhaustive enumeration on small heterogeneous data with
repeated values, constant outcomes and exact ties. A mismatch fails.

## Known-case replay

Reuse the previously scored [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)
summaries of [#2038](../../discoveries/slow-click-listeners.md) and
[#5253](../../experiments/slow-listeners-gulf/README.md). Use exactly
[the parent windows](../../experiments/listener-horizons/plan.md)
at 5, 10, ..., 60 s, nearest boundary, no optional exclusions. Each
week contributes its total post minus pre active bins over the number
of cases times the bins on one side. Keep 2022 and 2024 entrance
releases separate from the interior panel. Do not add 2023 development
listeners. Require the same 1,047 cases over 54 weeks and 386 over 81,
and exact agreement with all published week rows at 15, 30 and 60 s.
For each panel and duration use m = 1/25 (4 percentage points). Require
both tails to agree within 1e-9 with an independent floating point
convolution, and retain the comparison with the earlier finite runs.
Report the shortest duration reached when checking both panels from
60 s down, stopping at the first missed margin. Leave all prior results
visible. No tuning, no new holdout or change to the animal claims.

Rows reuse directions and recordings, dates can overlap across arrays.
No source separation, hearing or independent individuals are inferred.
The earlier whole-recording selection and case weighting are unchanged.
This is an audit of one empirical resampling law, not evidence for an
animal response time.
