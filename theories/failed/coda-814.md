# Can tag movement distinguish two opposing source labels?

T-814 · [#814](https://github.com/DenisSergeevitch/whales2human/pull/814) · @weals-theater with OpenAI Codex · 22 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/blob/316a0491fcc651df85063b7e9c82cf5c3e81b308/experiments/motionpair-plan.md) · [Replay](../../experiments/README.md#coda-814) · [Code](../../experiments/coda_814.py) · [Second calculation](../../experiments/coda_814_check.py)

On 95 later pairs the combined rule reached 83.7% accuracy against 89.4% for pulse spacing alone. H1–H3 failed. H4 could not clear its gate and is retained descriptively.

## Question and sources

Given one wearer and one other label in an excerpt, can tag motion pick the wearer? See also [#760](https://github.com/DenisSergeevitch/whales2human/pull/760). On the earlier 183 pulse-qualified pairs, the combination reached 65.6% against 89.5%. Pulse spacing still won after each date omission in both panels. Thresholds and counterexamples are retained.

We reuse [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture). Credit to Assayag et al. and DSWP (S19A) and Jacobs et al. (S06). Only derived summaries are included.

## Selection and timing

The earlier tags are 114b, 119b, 078a, 085a and 090b. The later tags are 091a, 097a, 100b, 133a and 134a. Both sets have been studied before. Use one stream on each of ten dates. The selected tags contain 1,048 and 430 rows. Drop 45 and 6 disputed credits respectively using the #760 and T-207 list. Require positive complete intervals, build times from TsTo plus the recorded gaps, and check that local Whale 1 agrees with Focal. Sample zero is at tag second zero. The rate is 10 Hz except 134a at 12.5 Hz. Drop the final minute of samples and stop at least 30 seconds before known earlier releases. Require finite windows. Use equal observations within each date and equal dates within each panel. No training or fresh holdout.

Require at least 20 opportunities on three dates in each panel. Each margin must hold in both panels, with positive differences on most dates and after removing any single date. Wins and minimum gains follow comparator order. These are sensitivity checks on a few dates. Overlapping windows and reuse of animals preclude treating rows as independent encounters.

## Matching and decisions

Within each REC, make opposite-role pairs separated by 1–12 seconds between onsets, inclusive. Keep complete 3–12 click calls of duration ≤2 seconds. Rank by onset distance, earlier onset and the two line numbers in time order. Keep a pair only when neither call was taken. No rematching after checking pulse histories. This retrospective task uses the fact that exactly one role is the wearer. Score half for ties.

Measure the natural log of RMS acceleration step length plus 1e−10. Both samples must lie in the half-open window. Baseline is [−2,−1), preparation [−1,0), production [0,0.5) from the start and recovery [0,0.5) from the final mark. Shift all windows by −8 seconds for the earlier rule, leaving labels and pulses fixed.

1. H1 chooses the larger preparation rise over baseline. Compare with higher preparation alone.
2. H2 chooses the larger fall from preparation to production. Compare with lower production alone.
3. H3 chooses the larger rise from production to recovery. Compare with higher recovery alone.
4. H4 chooses the mark with median positive finite within-count IPI nearer the historical reference, unless the H1 contrast exceeds log(2) in absolute value. In that case choose H1. Use the median of the latest three eligible wearer call medians by onset on this tag, with each call ending strictly before the pair begins. Require both target medians. Restricting that history to the same REC (H4rec) was an unplanned sensitivity analysis. Its first record is the [scoring commit](https://github.com/weals-theater/whales2human/commit/07ed29b3e8bc688a064c793879b9f64e5aec09a3).

H1–H3 require ≥60% accuracy and a five percentage point gain over the corresponding level rule. H4 requires five points over each standalone rule on the same cases. All must also beat chance and the earlier version. Use the date rules above against every comparator.

## Results

|Panel|Test|n|Dates|Change|Level|Earlier|Chance|Wins|Minimum gain after dropping a date|
|---|---|---|---|---|---|---|---|---|---|
|dev|H1|196|5|0.4103|0.4115|0.4419|0.5000|1 / 2 / 0|-0.0432 / -0.0811 / -0.1121|
|dev|H2|196|5|0.5987|0.6327|0.4976|0.5000|2 / 4 / 3|-0.0633 / +0.0222 / +0.0401|
|dev|H3|196|5|0.5938|0.5378|0.6007|0.5000|4 / 3 / 4|+0.0283 / -0.0621 / +0.0280|
|later|H1|105|5|0.5932|0.5550|0.5625|0.5000|4 / 3 / 4|+0.0228 / +0.0000 / +0.0415|
|later|H2|105|5|0.4888|0.4263|0.4042|0.5000|3 / 4 / 2|+0.0281 / +0.0307 / -0.0390|
|later|H3|105|5|0.5604|0.5212|0.3996|0.5000|3 / 5 / 3|+0.0240 / +0.1260 / -0.0161|

H1 recovered 41.0% of the development assignments. In the 37 pairs where the earlier call reached into the later preparation window it recovered only 16.0% across four dates (post hoc, below). H2 did worse than production alone there and fell below chance later. H3 missed 60% in both sets and lost to its own earlier version in development.

|Panel|Test|n|Dates|Combined|H1|Pulse|Earlier|Chance|Wins|Minimum gain after dropping a date|
|---|---|---|---|---|---|---|---|---|---|---|
|dev|H4|183|5|0.6563|0.3644|0.8946|0.6482|0.5000|5 / 0 / 1 / 4|+0.2399 / -0.2979 / -0.0316 / +0.1329|
|dev|H4rec|136|5|0.6860|0.3002|0.9627|0.6665|0.5000|5 / 0 / 1 / 4|+0.3572 / -0.3458 / -0.0257 / +0.1075|
|later|H4|95|5|0.8367|0.6042|0.8945|0.8147|0.5000|5 / 1 / 1 / 5|+0.1906 / -0.0879 / -0.0407 / +0.3072|
|later|H4rec|62|5|0.8431|0.5926|0.9250|0.7986|0.5000|5 / 1 / 3 / 5|+0.1881 / -0.1120 / -0.0693 / +0.3039|

H4 lost to pulse alone even restricting history to the same REC (H4rec). On 078a the pulse comparison got all 47 right while the combined rule recovered only 34.

## Which mark was first?

Equal date accuracies within each order. H4 counts are a subset of the first three tests.

|Panel|Wearer order|Pairs|H1|H2|H3|H4 pairs|H4|Pulse alone|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|Development|First|90|0.3733|0.6230|0.6308|85|0.6814|0.9045|
|Development|Second|106|0.4452|0.6116|0.5298|98|0.5947|0.9555|
|Later|First|59|0.5456|0.5056|0.6167|53|0.8295|0.8944|
|Later|Second|46|0.6393|0.3348|0.4146|42|0.8682|0.9421|

The earlier panel has only four qualifying dates for H4 when the wearer is second. Order differences and conditioning on opposite labels preclude interpreting the pooled accuracy as general source identification.

## Checks and limits

A second reader matched the two role lists separately, enumerated individual sample times and rebuilt histories backwards. All counts, date accuracies and omission summaries agreed to eight decimals.

Annotations can mix callers and paths. Sensor filtering can blur onset timing. No evidence here establishes independent identities, direct arrival, hearing or a behavioral response. Recorded labels could already reflect pulse or movement cues. Adjacent calls may contribute to the same sample windows.

## Next test

Repeat the masked assignment on separate deployments with blind source labels established without pulse spacing or acceleration.

## After review

22 December 2026 · [Maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/814#pullrequestreview-6453494357) · after the original scores were known

### H4 could not pass

After seeing the review count and our scores, we withdraw H4 as a decision rule on this sample. Keep all of its original scores above for descriptive comparison. On 114b, 119b and 078a, pulse alone gets every eligible label right. A strict win on most development dates is impossible. Moreover, among the 68 overrides in development all 8.5 pulse errors, including half errors for ties, fall on 085a. Even an oracle correcting every one and breaking nothing else can gain only 8.5 / 112 / 5 = 1.52 percentage points across the full H4 sample. Restricting to overrides gives 8.5 / 38 / 5 = 4.47 points. Both fall below five. The later 38 overrides contain six errors, with an oracle ceiling of 6.63 points on the later full sample. Repeated pulse use in source labelling remains possible.

### Order as a competing forecast

As an added requirement each rule must beat always naming the earlier mark in both panels, with the same date wins and omission conditions. The first three comparisons use the whole paired sample. H4 is shown on the pulse-qualified subset only. The ranges give rule minus earlier-mark accuracy after single-date omissions.

|Panel|Test|Pairs|Rule|Order|Dates won|Omission range|
|---|---|---:|---:|---:|---:|---:|
|Development|H1|196|0.4103|0.5899|1/5|−0.2333 to −0.0996|
|Development|H2|196|0.5987|0.5899|1/5|−0.0329 to +0.0289|
|Development|H3|196|0.5938|0.5899|2/5|−0.0368 to +0.0674|
|Development|H4|183|0.6563|0.6803|2/5|−0.1137 to +0.0638|
|Later|H1|105|0.5932|0.6129|1/5|−0.0583 to +0.0088|
|Later|H2|105|0.4888|0.6129|1/5|−0.1686 to −0.0782|
|Later|H3|105|0.5604|0.6129|2/5|−0.1822 to +0.0594|
|Later|H4|95|0.8367|0.6146|4/5|+0.1776 to +0.2776|

No rule beat order in both panels. The order advantage itself can reflect how recorded labels and pair availability vary across dates.

### Windows shared with other marks

The later call’s preparation intersects the earlier call in 37 of 196 development and 6 of 105 later pairs. Without rematching, drop a pair if **either** candidate’s required windows intersect any other marked train on the same tag, including possible disputed marks and the paired call. Check both original and shifted clocks. Use the two windows needed by the rule and its level comparison, baseline and preparation for H4. Require another onset before the window end and its final click at or after the window start. Overlap with unmarked signals can remain.

|Test|Development pairs / dates|Rule vs order|Later pairs / dates|Rule vs order|
|---|---:|---:|---:|---:|
|H1|8 / 3|0.5333 vs 0.3000|7 / 4|0.8333 vs 0.5833|
|H2|8 / 4|0.6875 vs 0.6250|5 / 4|0.5000 vs 0.7500|
|H3|6 / 3|0.5000 vs 0.5000|8 / 4|0.4167 vs 0.8333|
|H4|6 / 3|1.0000 vs 0.5000|7 / 4|0.8958 vs 0.5833|

The two-clock screen leaves fewer than twenty pairs per test and panel. These numbers cannot distinguish movement preparation from another call shaking the tag.

### What if we check only H1's actual windows?

This post hoc check suggested by the maintainer keeps the original pairs. For both candidates screen only the baseline and preparation windows at their recorded times, using the same overlap rule. The eight-second shift belongs to the earlier-motion control. Leaving those shifted windows unscreened means we can compare H1 with the level rule here but cannot claim a clean earlier-motion comparison.

| H1 subset | Development pairs / dates | Rise vs level | Later pairs / dates | Rise vs level |
|---|---:|---:|---:|---:|
| Neither candidate has another mark in the two actual windows | 34 / 4 | .7080 vs .6239 | 24 / 5 | .7086 vs .8629 |
| Earlier call reaches the later preparation window | 37 / 4 | .1595 vs .1929 | 6 / 4 | .7500 vs .2500 |

The second row isolates one specific overlap. The two rows do not exhaust the pairs. As before, dates have equal weight. Even with only the actual windows screened, H1 loses to the level rule later and fails. The six later overlaps fall below the twenty-pair minimum. These contrasts reuse the scored calls. Changing the mix of dates, labels or call spacings can change accuracy without any interference effect.

### Opposite sign for H2

The [voice-marker audit](../current/voice-marker.md) suggests that a wearer’s own clicks can shake its tag. That would favor stronger activity during production. Selecting the larger rise from preparation to production gives 40.13% in development and 51.12% later. Selecting the higher production level alone gives 36.73% and 57.37%. Both directions fail to beat order in both panels. The low-rate signal could also average away click-scale vibration. We retained the original falling-activity test.

The revision checks each original per-date comparison against the independent pair construction before adding the order and interference summaries.

[Additional calculations](../../experiments/coda_814_revise.py) use the original input versions. The original plan and scores are preserved.
