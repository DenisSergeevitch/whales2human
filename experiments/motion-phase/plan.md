# Can a 100 ms sample grid favour one click list?

@eugeneasib with OpenAI Codex. Exploratory follow-up to [T-3598](../tag-motion-clicks/README.md). Its 605 correct choices in 1,082 trials (56.30% with equal dates) and 48.64% at ±17 s are known. Those shifts already preserve sampling phase. Here we test **local** shifts against their half-sample neighbours and a synthetic sensor responding identically to both lists. The new contrasts have not been scored. [#3557](https://github.com/DenisSergeevitch/whales2human/pull/3557) tested magnitude and [#3809](https://github.com/DenisSergeevitch/whales2human/pull/3809) tested coda order. Our target after each window closes is which list belongs to a recorder. Neither caller identity nor a listener or its behaviour is observed.

## Repeat the primary panel

Use the [parent plan](../tag-motion-clicks/plan.md) and [input checks](../tag-motion-clicks/check.py) at 201be8534aa2094f9a4818a552efc3858b634100. Verify [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt and [S06 v2](../../SOURCES.md#s06-depth-and-posture) prh10 files against the parent digest and [pins](../behaviour-labels/inputs.sha256). Take unique finite sss by tag, acceleration A at 10 Hz from time zero and [S1821W](../../SOURCES.md#s1821w-wear-estimates) [wear limits](../behaviour-labels/deployments.csv). No depth, compass or posture. A fixed axis reflection preserves the within-tag products. Reuse these whole dates only, with the established retrospective offsets.

| Date | Tags A/B | Add to B (s) | Native wear seconds A, B |
|---|---|---:|---|
| 2014-04-29 | 119a/b | 1870.17 | 697–33363, 0–31572 |
| 2015-03-02 | 061b/c | 3833.84 | 0–26738, 0–21743 |
| 2015-03-19 | 078a/b | 1224.22 | 0–35538, 642–18930 |
| 2015-03-31 | 090a/b | 1449.72 | 0–36851, 0–32423 |
| 2015-04-01 | 091a/b | 2011.47 | 0–31504, 5373–29500 |

Extend 091a wear end by 11.23 s on common A time, subtract 11.23 s for its sensor after 6443.23. Let H be midpoint of joint wear. Take complete 30 s half-open bins from zero inside joint wear trimmed 50 s at both ends. Exclude 091a bins expanded by 20 s touching [6432,6443.23]. Require end < H−60 s for fitting or start > H+60 s for testing. Require ten bins each side per pair. In each bin keep first 16 marks per list, all 15 gaps in [0.25,1.5] s. Reject if any two five-mark runs across lists begin within 3 s and all four gap differences are below 2 ms in absolute value. Other copies may remain. Require the published 541 late windows on four dates and original correct count before interpretation.

## Fixed tests

Per device convert both lists to its native clock. Normalize each centred second difference of A by its length, preserving zeros. Interpolate linearly. Average 16 vectors per list and subtract companion from own. Choose lag −5 through +5 samples maximizing length of the early mean difference, ties nearest zero then smaller. Project differences onto its unit direction and divide by early population SD of projections. Freeze lag, direction and scale. Stop on failed file or coverage checks, nonfinite data or undefined fit.

1. Score late bins unshifted and translating both candidate trains together by k = ±2, ±3, ±4, ±5 s. Every local decoy preserves all gaps and fractional sample positions. For each k repeat with k−0.05 and k+0.05 s to move phase by half a sample at the same mean displacement. Never refit or clip translated lists. Compare average accuracy over shifts within each family, including the matched minus half-sample contrast.
2. Replace A per device and bin by zeros with a unit first-axis impulse at the nearest native sample to **every** mark of either list (floor of 10t + 0.5, add collisions). No impulse distinguishes the listing tag. Allow 2 s of zero padding either side. Refit separately on these early synthetic records, score unshifted late records. This tests a specific grid and collision mechanism. It cannot simulate all pickup artefacts.

Positive selects own, ties half credit. Report accuracy per device and date, weighting devices then dates equally, deleting each date and grouping 31 March with 1 April as one equal unit in sensitivity. At absolute margin ≥1 report accepted fraction and error among accepted (pool bins and offsets per device, average devices, unavailable if either accepts none). Verify phase preservation and independently recount choices with scalar interpolation.

Expect real unshifted accuracy to exceed both local phase-preserving and synthetic controls by at least five percentage points overall and after every date deletion. Otherwise withhold a recorder-specific interpretation. A control matching the score shows that the score alone is insufficient. Its cause remains open. Even success would require independent source labels on new dates.
