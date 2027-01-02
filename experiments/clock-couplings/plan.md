# Can a wrong clock be shared by both listening directions?

27 December 2026 · exploratory design audit · Performed by: @weals-theater (with OpenAI Codex)

## Before calculating the new comparison

The [listener guide](../../theories/current/listener-summary.md) asks about following a companion's pace. We read [@lazarevtill's T-429](../../theories/failed/next-click.md), including its published scores and failures. Its [second run](../next-click-plan.md#second-run-frozen-before-its-score) puts the *same signed* displacement on whichever tag is the partner. [T-2688](../frog-control/plan.md) explicitly uses opposite errors in its two-level comparison. [T-1092](../../theories/failed/reciprocal-clocks.md) checks relative shifts in another forecast. [T-3510](../lag-triangles/README.md) tests actual lag consistency. We ask how much spread the **same** set of displaced scores allows if each tag has one displacement, including a day with three linked pairs. No new clock fit, change of data or reranking of discoveries.

Read the published [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) only. Tiago A. Marques, research supplement f35af43, 2024, and the field and annotation teams including DSWP. Verify clall.txt SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2. Licence unclear, private analysis only. Before this plan the file was downloaded and hashed, with no new scores read. All eight dates are spent, including overlapping Dominica views in S01, S19A, S06 and May 2018. No training, hold-out, independent replication or contact with animals.

## Fixed observations

Use the measured portions only, exactly [next_click.py](../next_click.py) in mode known, SHA-256 d2da983c70e441029dc44471fbaa7e294741679bddf6a72fcdc3ab345c698b42. Each direction takes B as listener, A as partner, with the following seconds added to A on B's clock. Include reverse directions with opposite base offset. Do not use unmeasured 078 segments or the 13-pair version. Dates use year and ordinal day in the tag code.

| Day | B/A | Offset (s) |
| --- | --- | ---: |
| 2014-04-29 | 119a/b | 1870.17 |
| 2015-03-02 | 061b/c | 3833.84 |
| 2015-03-19 | 078a/b | 1224.22 |
| 2015-03-19 | 078a/c | 2466.84 |
| 2015-03-19 | 078b/c | 1242.62 |
| 2015-03-19 | 078c2/d | 586.55 |
| 2015-03-31 | 090a/b | 1449.72 |
| 2015-04-01 | 091a/b | 2011.47 |
| 2018-05-20 | 140a/b | 2093.46 |
| 2019-08-29 | 241a/b | 4230.11 |
| 2021-08-03 | 215a/b | 13570.05 |

Within tag sort unique listed seconds. Keep clicks with both adjacent gaps >0.2 s (exterior 9 s). Split 078c at 16,346.25 s, c through the cut, c2 after it. For each direction at base offsets, compare starts of four gaps against partner candidates from nine indices before through nine after the first partner click at or after that start. Mark all five listener clicks if start difference <2.5 s and all gap differences <0.002 s. Mark these times on both clocks. Union over directions involving that segment. Keep this veto fixed for all shifts. No sensor join or new skip correction. No 243a. Missing buzzes on 241b, exposure in Norway, copies, uncertain travel, tag attribution and the unknown 078c skip remain limitations ([faults](../../tools/known-faults.md)).

**Primary: simultaneous pace level**, T-429 prediction 5. Every 5 s from 0 through the first grid point at or past the last click, take the median natural log gap for gaps strictly between 0.25 and 1.5 s ending in [t−10,t), at least eight such gaps. Omit grid points <30 s from a veto. Pearson correlate listener values with partner values indexed by nearest integer (ties even) to listener index minus (base offset + displacement + 0.7 s)/5. Require >50 finite pairs. Extra lag and rounding stay in both directions, so even opposite displacements need not give identical correlations. These two retrospective measurements do not make a forecast.

**Secondary directional control: pace change**, T-429 prediction 2. Before the grid veto, subtract each level 10 seconds earlier from the current level, clip to ±0.2, then apply the same grid veto and correlate as above with another 10 s added to the offset. The partner's preceding movement in pace is compared with the listener's later one. No other outcome determines the verdict. Treat the imported code as authoritative for numerical details and disclose any discrepancy with this description. If any direction on the true clock or any of its 216 displaced clocks is nonfinite, or the displaced SD is zero, abstain for that measure and report missing counts. No deletion to rescue it.

## Fixed ensembles

In seconds let S = ±120, ±130, …, ±1190. For each direction separately subtract the mean over S and divide by its population SD over S. Retain standardized values Z(s) and true score Z(0). Average directions within a date and give dates equal weight. Report the true mean and original upper-tail rank (1 + number of displaced means at least as high)/217 as a reproduction only.

1. Published reference. Use one common s uniform on S for every direction and date. Report the population SD of the resulting 216 means.
2. Same-signed comparator. Keep a common s within each date but draw independently between dates. Add variances of date means and divide by squared date count.
3. One displacement per tag. Draw independently between dates. A pair in forward order receives s, its reverse −s. Each directed edge still sees every s uniformly. Use the average of the two standardized directions as the edge score. On seven dates there is one edge. On 19 March only, use the three edges ab, bc, ac with s_ab + s_bc = s_ac. No other cycle remains. The c2/d leaf receives an independent uniform shift in this comparison. A tag displacement for d can always be assigned relative to c's, including when the same displacement is used for c and c2. Average the four edge scores on this date.
4. To isolate the triangle restriction, also give the SD when all forward pairs within a date share one s and reverse pairs get −s. This diagnostic fails triangle closure on 19 March. It is not the two-level procedure of T-2688.

Compute numerical sharp lower and upper SDs for (3). One nonnegative probability per feasible triple from S, all three marginals exactly uniform. Minimize and maximize the expectation of the **squared sum of the three edge scores**. Means are zero. Add independent leaf variance, divide by 16. Add the seven other date variances, divide by 64, then take the square root. Report infeasibility or numerical failure as inconclusive. Require maximum probability-constraint error <1e−7, negative mass per cell no larger than 1e−9 and absolute primal–dual gap <1e−6. Check dual feasibility to 1e−6. Repeat removing each date (including Norway and the previously influential 2 March), using the new number of dates. No search over dates for a preferred effect.

**Prediction.** At least 15% larger SD under *every* law in (3) than under (2) on the full primary roster. Same-time correlation nearly repeats a comparison if the other view uses the reverse shift. Two identical instead of uncorrelated standardized scores inflate SD by √2. The 15% diagnostic is below half that illustrative increase. Fail if the minimum is below the threshold. Within 1e−6 of the ratio cutoff report numerical ambiguity. Report both endpoints for pace change with no directional criterion.

Rebuild at least the primary comparison independently, check a synthetic symmetric and an asymmetric pair and a small triangle. This audit quantifies a finite null-design choice, with no effect-size exclusion or estimate of population error. The shifts break temporal alignment, can change overlap, and need not preserve the dive or shared state. Neither independence across dates nor the independent leaf is a measurement of animals. Varying SD alone cannot establish a tail probability, a change of T-429 verdict, two real sources, hearing or response. The same signed offsets are legitimate separate directional controls. Their joint displacement interpretation is what is being tested. No translation check. The next test requires independently timed, source-resolved recordings with verified coverage and a prespecified joint displacement law.
