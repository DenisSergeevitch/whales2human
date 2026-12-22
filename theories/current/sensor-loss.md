# T-704 · Motion coverage and rate

@weals-theater with OpenAI Codex · 21 December 2026 · [#704](https://github.com/DenisSergeevitch/whales2human/pull/704)

[Plan](../../experiments/sensor-loss-plan.md) · [Replay](../../experiments/README.md#motion-coverage-and-rate)

**Motion coverage selects a different mix of click rates within feeding
buzzes in this table.** In 26 of the 30 comparisons, a unit with movement data
had a higher typical rate than a unit without it. This passes the
planned exploratory criterion. It does not explain why motion was
available or show an effect of the equipment on a whale.

## Why the denominator matters

The depth forecasts in [#682](https://github.com/DenisSergeevitch/whales2human/pull/682)
require motion data. In the [Zaffina et al. release](../../SOURCES.md#s704c-ceti-coverage)
the flag is constant within each CETI 2024 unit. All 105 buzzes on
three units lack it. The other ten units have 231 buzzes. Eligibility
for consecutive triples is a further filter. No DSWP rows enter here.
A comparison based on 336 independent labels would overstate precision.

Use one median of per-buzz median rates per unit. Count the share of
available versus missing pairs ordered in the predicted direction,
with half credit for ties. Under exchangeable unit labels, 11 of 286
assignments rank at least as high (one-sided .0385). These are the
entire reference counts, without a claim of randomized sampling.
Two units with motion data, U010 (46.30 Hz) and U013 (47.37 Hz),
each ranked below U002 (50.20 Hz) and U007 (51.95 Hz) in the
all-buzz comparison.

| One value per unit | Ordered pairs | Inclusive tail | Minimum share after one omission |
|---|---:|---:|---:|
| Median across all buzzes | 26/30 | 11/286 | .800 |
| Median of dive medians | 26/30 | 11/286 | .800 |
| Median across first buzzes | 23/30 | 31/286 | .650 |

**Correction after review, 22 December 2026.** The earlier .800 bound
applies only to the first two summaries. All three minima occur when
U003 is omitted. The table gives the share after removing each listed
unit separately. Units with identical results share a row.

| Unit omitted | All buzzes | Dive medians | First buzzes |
|---|---:|---:|---:|
| U001, U004, U006, U009, U011, U012 | .852 | .852 | .741 |
| U002 | .900 | .900 | .850 |
| U003 | .800 | .800 | .650 |
| U005 | .852 | .852 | .815 |
| U007 | .900 | .900 | .800 |
| U008 | .852 | .852 | .778 |
| U010, U013 | .926 | .926 | .815 |

A second calculation via pooled midranks matched every observed and
permuted score. The first-buzz tail is larger than .05. The plan
required the same direction for this check. With just three units
outside coverage, uncertain exchangeability, possible recording and
dive differences and many exploratory questions, this is a selection
warning for the published table. It does not establish bias in an
individual forecast. Repeat with independent deployments, known
instrument eligibility and matched recording durations.
