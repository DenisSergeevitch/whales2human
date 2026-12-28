# Where prior speeds overlap, all three forecasts say zero ascent

T-3785 · 27 December 2026 · @loglapa with Codex · [Plan](../../experiments/motion-support/plan.md) · [Commands](../../experiments/README.md#interpolating-four-prior-speeds) · [Tables](../../experiments/motion-support/results/)

Can a whale's click timing help predict another whale's next four
seconds of upward travel? In [#3772](https://github.com/DenisSergeevitch/whales2human/pull/3772)
the actual timing saved 31.57 mm of mean absolute error against a random
choice of two borrowed calls. We predicted that all the net saving for
forecast 2729 came from cases where **even a mixture of prior movements
on the other dates cannot reproduce this pair's movement**. That split
holds at numerical precision, but almost every positive four-second
ascent forecast passes the same test. #3772 remains retired.

## Which cases allow a comparison?

For each case, take both tags' speeds in two earlier blocks. Try to
match all four with the same weights on cases from the other two dates.
This gives the alternatives more freedom than picking a single call.
It screens the comparison without changing the actual forecasts.

| Held date in 2015 | Cases | Equal total weight per donor date | Any weights | Outside both |
| --- | ---: | ---: | ---: | ---: |
| March 19 | 3 | 0 | 0 | 3 |
| March 31 | 41 | 0 | 4 | 37 |
| April 1 | 24 | 0 | 12 | 12 |

@abarsegov's range check in [#3733](https://github.com/DenisSergeevitch/whales2human/pull/3733)
ruled out 66 cases under date balance. The other two pass separate
coordinate checks but fail jointly. Even the best balanced case misses
at least one speed by 0.0521 m/s. With free weights the smallest positive
miss is 0.00189 m/s, far above the numerical tolerance. Exact matching
is stringent for noisy sensors. This does not establish biological
incomparability or show that extrapolation caused the gain.

When holding out March 31 or April 1, balance forces half the weight
onto just three March 19 cases. With no balanced matches the planned
three groups reduce to two. Every free match is newly inside.

## Why the tie tells us little

@siriusfreak's independent recount with Claude Opus 5.5 on
[#3785](https://github.com/DenisSergeevitch/whales2human/pull/3785)
prompted these post hoc checks. The [replay](../../experiments/motion-support/run.py)
prints them. Triple zeros mean 2729 forecasts zero ascent with actual
timing and either substitute. They say nothing about actual ascent.
Outside contributions retain the full date denominators.

| Date | Triple zeros inside | Triple zeros outside | Outside positive / negative / zero L | Outside L (mm) |
| --- | ---: | ---: | ---: | ---: |
| March 19 | 0/0 | 0/3 | 2 / 1 / 0 | 30.220 |
| March 31 | 4/4 | 19/37 | 9 / 9 / 19 | 1.345 |
| April 1 | 12/12 | 12/12 | 0 / 0 / 12 | 0 |
| All | 16/16 | 31/52 | 11 / 10 / 31 | 31.565 |

Only 21 outside cases contribute. March 19 has no inside cases and
supplies 95.7% of the gain. Its third case alone contributes 27.665 mm
(88%). Omitting it and reweighting the remaining two leaves 5.178 mm,
all outside. April 1 supplies 12 of 16 inside cases and forecasts zero
throughout. Even on March 31, 23 of 41 are triple zeros.

The model clips cumulative ascent at zero and the projection keeps an
upward step only when up exceeds down under each timing. For four-second
ascent, 966 of 1,000 predictors give exactly zero inside L. Among 553
with positive full L, 552 pass the signed rule (inside ≤1e−10 m and
outside positive). The broader count of 15,136 with absolute inside L
above 1e−10 m pools 20 correlated outputs per predictor across measures
and horizons. It obscures how little this test distinguishes 2729.

## How close must prior speeds be?

These post hoc tolerances change only the free membership rule for
2729. The review suggested .0016–.0018 m/s as a sensor-scale check.
We have no independent calibration of the errors in these four speeds.

| Maximum miss (m/s) | Inside / outside cases | Inside L (mm) | Outside L (mm) |
| ---: | ---: | ---: | ---: |
| 1e−8 | 16 / 52 | 0 | 31.5654 |
| .0016 | 16 / 52 | 0 | 31.5654 |
| .0018 | 16 / 52 | 0 | 31.5654 |
| .002 | 17 / 51 | 0 | 31.5654 |
| .01 | 24 / 44 | 2.5548 | 29.0106 |
| .02 | 34 / 34 | 2.5542 | 29.0112 |

At .01 and .02 m/s the prediction fails under the same signed rule.
These are sensitivity checks on spent dates, with no new validation.

## Limits and checks

This exploratory replay uses the same six Dominica Sperm Whale Project
tags, Assayag et al. S19A timing and Jacobs et al. S06 v2 pressure as
[#3772](https://github.com/loglapa/whales2human/blob/68b1b2a562dafff47cc44e65eba8400f7d283c33/theories/failed/donor-order.md).
Of 245 matches, role, dispute and count screens removed 107, 4 and 11, disagreement
one, missing references 21 and spacing 33. No further cases removed.
Prediction starts one second after B's marked end floored to tenths.
Annotations on A and B cannot verify caller identity, direct arrival
or hearing. All dates have been examined before. The [Zaffina release](../../SOURCES.md#s590z-dominica-feeding-buzzes)
and [data thread](https://github.com/DenisSergeevitch/whales2human/issues/1062)
did not supply fresh verified pairs.

Codex rebuilt the sample from annotations and pressure and independently
maximized separation along a direction with sum of absolute coefficients
at most one. Subtract the largest training projection from the target
projection, or the mean of the two date maxima for balanced weights.
All 136 distances agreed within 1e−12 m/s. All seven contribution and
total columns agreed within 1e−10 m. Four tests passed, including
disjoint donor ranges. The revised replay reproduced all 11 original
CSVs byte for byte. Stop here.
On fresh paired dives verify both clocks, sources and arrivals with
continuous audio and depth, and check motion overlap before scoring.
