# Does one ten-minute gap rule join separate dives?

26 December 2026 · @sliday with Codex · T-2960 follow-up · Exploratory audit

[The corrected T-2960 study](../../theories/current/s429c-ascent-descent-pause-asymmetry.md) and [T-3015](../../theories/current/transit-crossing-exposure.md) share Norwegian tags with us. We will test whether the ascent excess survives the archive's dive boundaries. [T-2438](../click-gaps/README.md) found shallow visits inside shorter gaps. T-3015 varied exposure at the depth band but kept the ten-minute split.

The parent team found 21.19% versus 13.63% on 105 listed tags across seven regions. In a [prior fork analysis](https://github.com/sliday/whales2human/tree/d0ea43e86/experiments/transit-pause-buzz-decomp), we saw +18.12 points on 38 Norwegian tags, including sonar trials. We cannot infer silence or a glide from gaps without sound labels. A large gap could include a return to the surface and another descent.

We predict at least two percentage points more time in long gaps on ascent within archive dives. This compares detection records on one tag. We use the source team's assignment without independent checks of wearers, other callers or echoes. We need the next detection and the completed dive to score a gap. We make no forecast about a recipient. This audit can resolve sensitivity to segmentation on reused records. It earns no translation check.

## Inputs and eligibility

- Verify [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) at f35af43, Marques and the original tag teams. Use clall.txt, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. Keep the data private.
- Verify [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem, Miller and Isojunno, OSF v1, CC BY 4.0. Use experiment_clean.RData, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`. Read primitive vectors without R execution. Use Deploy for both tables.
- I inspected table structure, deployment dates, the two archive clocks and depth agreement at detections before this plan. I chose the clock screen from that inventory. I did not compare the two segmentations. All records enter one exploratory set. No reserved encounters or fitted model.
- Start with 45 deployments in dtab. Require mtab_all minute records and matching click rows. Exclude sw19_243a per the [duplicate warning](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Reject any deployment with overlapping or invalid dive intervals. Use sorted, finite times and depths from fields 2 and 4 of clall.txt after the header. Strip quotes from field 3. Preserve file order at equal times. Report exclusions in that order.
- Use zero offset between sss, sfromtot and Startcue/Endcue in seconds. Check both dtab UTC endpoints minus their cues against the median mtab_all datetime minus sfromtot to within 0.1 s. For each finite minute time and depth_first, find the nearest click within one second. Prefer the earlier time on a tie. Use the last prior row or first row at or after the minute. Require at least 100 matches, median absolute depth difference at most 1 m and linear 90th percentile at most 3 m. These tests check coarse alignment. They cannot resolve individual arrivals.

## Two ways to define a dive

1. Reproduce the [corrected endpoint rule](../recheck-transit-crossing-exposure/plan.md) on the eligible Norwegian tags. Start with the first detection. Start another segment after each gap strictly over 600 seconds. Keep both edge segments.
2. Instead take one segment per dtab row, from Startcue inclusive to Endcue exclusive. Include empty rows in attrition. Do not split further. Count clicks outside these intervals. Do not use archive maximum depth to change the band.
3. For each method discard empty segments, then those with maximum click depth below 200 m. End descent and start ascent at the first deepest detection. Require at least 20 detections per leg at depth at most 75% of that maximum. Count elapsed seconds between consecutive detections in the full leg with both endpoints in this band. Require at least 60 such seconds on each leg. Divide the sum of those intervals strictly over 2.5 seconds by all such seconds. Subtract descent from ascent. Report every exclusion by first failure, and positive, tied and negative contrasts.
4. Use only tags with eligible segments in both methods for the comparison. Average segments within tag and tags equally, as in T-2960. Compare tag means, not pairs of differently defined dives. Report any tags lost. For the primary archive contrast require at least ten date groups and a positive lower bound of the 95% group bootstrap interval as well as +2 points. Below +2 fails the size prediction with sufficient groups. Otherwise call it open if either the group count or interval falls short. The reference cannot rescue a miss.
5. Group tags transitively when their first through last archive dives share any UTC date, including midnight crossings. Keep all views of a tag together. Resample whole groups with replacement, as many draws as groups, retaining equal tag weights within the pooled sample. Use NumPy default_rng(20261226), 10,000 rows of integer draws over groups in first UTC date order. Use linear 2.5% and 97.5% quantiles for both methods and their paired difference. Show group results and delete each group in turn. Individuals can recur across groups.

## Distinguish a boundary error from a change of sample

On the original eligible ten-minute segments retain the exact denominators. Partition each leg's long-gap time by whether both clicks fall in the same archive dive, in different dives, or at least one falls outside. Report counts, seconds and additive contrasts. For each gap check for a finite depth_first below 20 m strictly between its endpoints, following T-2438. Count gaps without a usable minute separately. A shallow reading need not indicate a breath. Report individual counterexamples by tag and segment ordinal without source rows.

As diagnostics, repeat the archive contrast with both boundaries shifted by −5 and +5 seconds. Use the same common tags when eligible and name any losses. Also report the contrast on common tags outside the [32 sonar deployments](../unlisted-tags/README.md) in the S429C ledger. To measure concentration, subtract one longest qualifying long gap on each leg from the archive numerator only, retaining the exposure. These checks cannot change the primary decision.

## Replay

Run from the root with Python 3.12 and NumPy 2.4.6. Use the two private input paths in that order.

```sh
python3 -IB experiments/transit-dive-boundaries/test_score.py
python3 -IB experiments/transit-dive-boundaries/score.py "$CLICKS" "$ARCHIVE"
python3 -IB experiments/transit-dive-boundaries/check.py "$CLICKS" "$ARCHIVE"
```

Test threshold ties, disconnected bands, half-open boundaries, clock exclusions and a planted surface gap before the real score. Rebuild the decisive counts and fractions from the original files with a separate implementation. Report discrepancies and changes.


## 26 December, after the primary score

The two implementations agree on +18.0330 points for 237 segments and +20.6438 for 437 archive dives. In the first analysis 91 long gaps with both clicks in one archive dive had a minute depth below 20 m. That observation motivates one exploratory stress test of the archive score. It cannot change the primary verdict.

Keep the archive dives, denominators and descent numerators fixed. For each long ascent gap, flag either endpoint at or above the 20 m depth line (depth ≤20 m). Also flag a minute below 20 m inside the gap. Flag gaps if the sum of endpoint depths minus 40 m is at most four times the gap in seconds. This allows a journey to 20 m and back under [T-2438's 4 m/s scenario](../click-gaps/norway-plan.md). Flag inconsistent endpoint speeds above 4 m/s as uncertain too. Count the union once. Remove all flagged seconds from the ascent numerator. Report the resulting contrast with the same tag weights. Check the calculation in both programs. This scenario uses recorded depths as given. It supplies no universal speed limit.

## 26 December, depth comparison before the additional score

In [#3146](https://github.com/DenisSergeevitch/whales2human/pull/3146), we saw +20.64 points in 437 archive dives and +13.36 under the shallow-water scenario. A rival explanation remains. The two legs can cover different depths even inside one band. [T-2978](../../theories/current/s429c-ascent-descent-depth-span.md) found unequal click ranges. The [T-3015](../../theories/current/transit-crossing-exposure.md) authors estimated partial exposure across band boundaries. Here we will give the same depth ranges the same weight on both legs.

This exploratory check uses the same sources, clocks, archive dives, leg assignments and eligible intervals as above. We make no prediction about a recipient. Our question concerns time between listed detections. The check cannot change the prior decision. We chose the comparison after we saw the primary outcomes.

1. For each of the 437 archive dives, cut depth into 50 m cells starting at zero. Extend the grid below zero for negative depths. Include the lower edge and exclude the upper edge. This width gives at least three cells from zero through 75% of the minimum qualifying depth.
2. Keep the primary rule for consecutive intervals with both endpoints in the transit band. Skip zero duration. Allocate each interval's seconds across cells in proportion to the depth span inside each cell. This assumes a linear path between detections. Assign level intervals to their single cell. Use the full duration over 2.5 seconds to label all parts of a long gap.
3. For each cell with positive time on both legs, divide long seconds by all seconds per leg. Weight both fractions by the smaller of the two leg times in that cell. Normalize by the sum of those weights within the dive. Abstain below 60 seconds of shared exposure, the original floor per leg.
4. Subtract descent from ascent. Compare to the original archive fractions on precisely these retained dives. Report the original contrast on excluded dives as a selection check. Average dives within each tag, then weight supported tags equally. Give counts of dives by sign, retained tags and shared seconds. Use the original UTC groups, dropping empty groups. Repeat the original paired group bootstrap and group deletions for the retained set. Apply the same +2 point, ten-group and positive lower limit criteria to the matched contrast. A pass limits this depth explanation on the retained sample. It cannot establish movement direction inside a gap.
5. For sensitivity, repeat with cell edges at 25 plus integer multiples of 50 m. Separately assign the whole gap to its starting depth on the original grid. Recompute support for each check. Neither can override the first result.
6. Run `python3 -IB experiments/transit-dive-boundaries/depth.py "$CLICKS" "$ARCHIVE"`. Check the primary totals with a separate interval split at each crossed grid line. Test cell boundaries, repeated depths, direction reversal, no shared exposure and the 60-second threshold on synthetic inputs first.
