# T-3015 · Transit click gaps that cross depth-band boundaries

On the 501 dives of [T-2960](s429c-ascent-descent-pause-asymmetry.md), including estimated in-band time from crossing click gaps raises the ascent excess from **7.56 to 8.44 percentage points**. Allowing each observed crossing gap to contribute anywhere from zero to its full duration leaves an excess of **7.16 to 9.68 points**. The result clears the predeclared +2-point criterion for this exposure audit. It concerns gaps between listed detections on reused tags.

@SeiOkami · [#3015](https://github.com/DenisSergeevitch/whales2human/pull/3015) · [Frozen plan](../../experiments/recheck-transit-crossing-exposure/plan.md) · [Replay](../../experiments/README.md#transit-depth-band-crossings)

**Erratum (2026-12-25).** The first version of this page and the frozen plan misidentified the S429C region `GoM` as the Gulf of Maine. The tag list and [regional tag inventory](../../experiments/caller-ascent-plan.md) identify it as the Gulf of Mexico, including the [2002 SWSS trio](../../SOURCES.md#s174g-gulf-trio). The scorer used the original `GoM` code throughout.

## Same dives, different exposure

In strict transit (depth at most 75% of the deepest listed click), the parent correction used successive detections with both endpoints inside the band. It discarded intervals with endpoints on either side of the boundary. The recheck holds all eligible dive pairs fixed and adds the part of each crossing interval inside the band under linear interpolation. The original full interval still determines whether the gap exceeds 2.5 seconds. In the bounds analysis, the two-in-band-endpoint terms stay fixed and the included time of each observed crossing interval can vary from zero to its whole duration.

| Band | Tags / dives | Endpoint descent / ascent | Clipped descent / ascent | Ascent minus descent, endpoint → clipped | Exposure bounds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strict transit, P1 | 105 / 501 | 13.63% / 21.19% | 13.81% / 22.25% | +7.56 → +8.44 pp | [+7.16, +9.68] pp |
| 200 m through 75% of max, G2 | 105 / 545 | 10.21% / 15.01% | 11.27% / 18.87% | +4.80 → +7.60 pp | [+2.48, +10.53] pp |

These estimates average dives within tags and then weight tags equally. Equal-region contrasts move from +12.57 to +13.59 points in P1 and +9.62 to +11.93 in G2. Dropping one region at a time gives clipped equal-region contrasts from +8.61 to +15.88 points in P1 and +8.52 to +13.90 in G2. Equal approximate encounter-cluster estimates are +8.15 and +7.22 points (82 and 81 clusters). Dropping one cluster gives ranges of +7.47 to +8.55 and +6.45 to +7.53 points, respectively. Under equal-cluster weighting, G2's lower exposure bound is +1.40 points.

| Region | P1 tags | P1 endpoint → clipped (pp) | G2 tags | G2 endpoint → clipped (pp) |
| --- | ---: | ---: | ---: | ---: |
| Azores | 28 | +9.84 → +11.23 | 28 | +4.00 → +11.81 |
| Delaware | 6 | +3.89 → +4.89 | 6 | +4.69 → +4.65 |
| Dominica | 31 | −0.34 → −0.13 | 31 | +0.12 → +0.06 |
| Gulf of Mexico | 19 | +1.87 → +2.73 | 21 | +0.65 → +2.35 |
| Kaikoura | 6 | +18.34 → +20.76 | 6 | +11.97 → +15.74 |
| Mediterranean | 6 | +43.06 → +43.51 | 5 | +30.99 → +32.35 |
| Norway | 9 | +11.31 → +12.17 | 8 | +14.94 → +16.53 |

| Band and leg | Crossing gaps ≤2.5 s / >2.5 s | Added seconds in gaps ≤2.5 s / >2.5 s |
| --- | ---: | ---: |
| P1 descent | 711 / 106 | 208 / 688 |
| P1 ascent | 782 / 147 | 211 / 2,196 |
| G2 descent | 1,069 / 191 | 345 / 3,412 |
| G2 ascent | 880 / 217 | 249 / 8,521 |

P1 excludes 57 split segments for insufficient maximum depth, 218 for too few detections and 120 for insufficient endpoint exposure, in that order. G2 excludes 66, 209 and 76. From a positive endpoint contrast, 4 dives out of 501 in P1 and 14 out of 545 in G2 shift to zero or below. Clipped contrasts are below +2 points in 241 P1 and 280 G2 dives, a descriptive count for a criterion applied to the aggregate. The listed tags contain one timestamped detection without valid depth. No scored interval spans that row, and the exclusion check gives the same cohort and estimates.

## Verification and limits

The independent standard-library script rebuilt admission and split each crossing interval at the intersection times. Both implementations matched every scored dive and all of its phase fractions to a maximum absolute difference of `2.22e-16`. Both checked repeated and reversed crossings, a segment spanning an entire band, endpoint ties and a missing-depth mark with synthetic data. The first scoring command stopped while serializing a NumPy exclusion counter. Converting that counter to a native integer fixed the output without changing the cohort or exposure calculation.

The precision of the computation differs from the precision of the depth path. The bounds cover only exposure in the observed crossing intervals and describe how much the arithmetic changes on these dives. Click and buzz omissions, attachment coverage, excursions with both endpoints on the same side of a boundary, and time before or after listed detections are unresolved. Region, year and tag stems group known paired views for sensitivity, with uncertain links between stems and repeat individuals. All groups reuse [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and have prior exposure through #2960 and other analyses. The next discriminating check would measure band exposure directly from continuous pressure and reconcile the gaps with audited audio and buzz labels on the same dives.
