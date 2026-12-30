# Does one click still move the decision after calibration?

T-2648 · @ivanbaluta · 29 December 2026 · exploratory measurement audit

[The untrained check, #4628](https://github.com/ivanbaluta/whales2human/blob/ff1b229aa15dea746b5fcf61a36240ed76bf629f/experiments/one-click-shift/README.md) found more changes with separate than common reversals on seven dates (13.79% vs 8.59%). We share its dates and the nine [T-2648 order-study dates](../click-imprint/order-plan.md). More switches even with the **trained** rule would show that this sensitivity survives calibration. A stable aggregate preference can coexist with unstable individual choices. A reproducible acceleration pattern could keep both comparisons stable, while a change of reference times could move many scores even on the magnetometer.

The [published output](../click-imprint/order.txt), #4628 pairs and position exclusions, [#4268](../matched-search-rhythm/plan.md), [#4282](../within-sample/README.md), [#4614](https://github.com/ivanbaluta/whales2human/blob/e687c56bdfbdd0a53b6b17712c6b5ced4b529ec3/experiments/rhythm-transfer/plan.md) and both April examples are known. No new trained pair scores inspected. All groups are [reused](../../SOURCES.md#which-recordings-overlap), including their other tags, photos and annotations. This is offline after the windows and controls. The target is preference for listed times over a reversal. Wearers may hear neighbours, reflections or mount vibration. No per-click attribution, listener forecast, new encounter, transfer of weights between animals or progress claim.

## Inputs and dates

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3, one BLAS thread. Follow [order.inputs and record](../click-imprint/order.py) and their original pins. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt via Marques and field teams f35af43, [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 A, M and fs with sample zero at tag second zero, [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear and [bout labels](../behaviour-labels/README.md) by @yesetsissenov. Check deployments.csv and bouts.csv with LF line endings, the latter against bouts.sha256. Native axes and times. No depth correction. All prh10 at 10 Hz except 134a, S429C sw16_134ad and prh13 at 12.5 Hz.

| Date | Tag, inclusive wear seconds, wearer ID |
| --- | --- |
| 2014-04-16 | 106a 9925-30598 5720, 106b 0-32117 5719 |
| 2014-04-24 | 114a 3050-27988 5979, 114b 0-23339 5987 |
| 2015-03-26 | 085a 0-34153 5151 |
| 2015-04-07 | 097a 0-23060 5759 |
| 2015-04-10 | 100a 0-20510 5981, 100b 0-33917 5979 (parent and broad audit only) |
| 2016-04-12 | 103a 0-22118 unknown |
| 2016-04-24 | 115b 0-2908 5712 |
| 2016-05-12 | 133a 0-22222 5987 |
| 2016-05-13 | 134a 0-13194 5981 |

Verify identities independently of sensor scores with Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Tag swDDDx, one nonempty Name and exactly the listed IDN after dropping 0 and 9999, except 103a with UNID and no usable ID. The two 10 April wearers are 5981 and 5979. Exclude both IDs on every date and 103a from the **other wearers** comparison. Combine both tags of 5987. Separately restrict to the four other wearers with [T-2858 NAMED agreement](../tag-names/names.txt) on those deployments, 106a, 085a, 097a and 133a.

## Reproduce the parent before testing the shift

Use binary64 and the [original code](../click-imprint/order.py). Split each full sorted unique sss list at gaps outside [0.25, 1.5] s. Take nonoverlapping 48-mark blocks starting with the first in each stretch. Discard tails, then blocks outside [on+48, off-48]. For mid = (on+off)/2, use only blocks ending strictly before mid-60 for training and only blocks starting strictly after mid+60 for evaluation. Discard the rest. Require at least 20 early and 20 late blocks per tag, else abstain for that tag. Retain all early training blocks under that rule regardless of position labels.

Fit each tag and each sensor separately, A for acceleration and M for magnetic comparison. Use [score.vector and template](../click-imprint/score.py). Take second differences on each axis. With i = floor(fs*t) and f = fs*t - i, interpolate (1-f)d[i+j-1] + f*d[i+j] for j = -2 through 2. Normalize each 15-vector to unit length, leaving zeros. Average over 48 marks. Per early block subtract the mean of the vectors for the same block at -17 and +17 s from the actual block vector to obtain x. Add 0.1 times trace(C)/15 to each diagonal of population covariance C of x. Solve the regularized system against mean x and normalize the weights to unit variance under the regularized matrix. Freeze for both starts and all controls. Stop for bad pins, rates or IDs, singular calibration, missing or nonfinite sensor samples.

For original X and reversed R take the dot product of each block vector with the weights. Give X one point if strictly higher, half on an exact tie, else zero. Reverse the gaps keeping endpoints by reflecting each interior time around their midpoint. Repeat at -17 and +17 seconds, shifting **both** X and R. These are separate background comparisons. No requirement to beat the two shifts in a single window. Average within tag, then equally over eligible tags on a date, then equally over dates.

Require the published 2,445 late blocks on nine dates and pooled credits at 0, -17, +17 s of A [1610,1193,1232] and M [1431,1246,1209]. Equal-date means must agree within 1e-8 with A [0.65258311,0.49369676,0.50335085] and M [0.63505153,0.52291161,0.49303170]. Stop on disagreement.

## Paired audit

1. **Primary.** Exclude both 10 April tags. In each maximal regular stretch take only its first 49 marks, once. Require marks 1-48 to be a parent late block and mark 49 <= off-48. No sliding to replace an ineligible start. Require clear position throughout [first-17.4, mark49+17.4] s inclusive. Use consecutive [start_s,end_s) bouts with tag_position=ok. Repeat without this position filter. The 115b positions are all unknown. Require padded test and training intervals on each tag to be disjoint. Verify every first-window vote against the original replay for both sensors and all shifts.
2. **Broad audit of the 65% result.** Separately use all nine dates and every original late block with an immediate next mark on the original list within [0.25, 1.5] s of its end and within the same wear margin. No position filter here, as in the parent. Count unshiftable blocks and report how many switches and how much net change on this matched subset alone. Never substitute a different successor or treat missing cases as losses. Adjacent pairs can share a mark. These results cannot replace the primary.
3. For each pair score marks 1-48 and 2-49. Compare **separate** reversals R of each window with a **common** reversal F of all 49 (same formula). For start 1 use the last 48 of F, for start 2 its first 48. The same 47 reflected marks persist, at the cost of per-window endpoint alignment. Hold X, weights and shift fixed across alternatives. Score both sensors at all three shifts.
4. Count strict wins gained and lost (0 to 1 and 1 to 0), ties, and whether each pair switches with both alternatives, separate only, common only or neither. Define a switch as a strict change between 0 and 1. Include ties in the credit means and denominators, never as a switch. Report examples of both directions for A with R, first in table and list order. Show credit for each start and changes in both directions to distinguish changes of decision from changes of average credit. Average the two shifted summaries for the background.

## Decision

Primary is A at zero shift. Compare the fraction of switches under R minus F in percentage points on exactly the same pairs. Weight as in the parent. For other wearers replace date by ID, averaging tags equally for repeated 5987. Empty tags or groups abstain. Require at least five dates and four other IDs, positive gaps in a strict majority of each and positive means after every one-group omission in both. Otherwise the prediction fails or lacks groups. Report each group, omission ranges, the fraction of all group sign flips reaching the observed mean (1e-12 slack in proportions, exchangeability sensitivity only), joining 12 and 13 May 2016 as one date and the four photo matches separately. Do not combine evidence across overlapping groupings. Similar gaps for M or time shifts favour a general property of the comparison.

As a separate check on the broad subset, apply the [parent criteria](../click-imprint/order-plan.md) to A with R at each start. Require at least six dates, mean credit >=55% and >=5 points above the shifted mean overall and after each single date omission, and a positive margin over shifts on at least three quarters of dates. Also show whether A exceeds M by >=5 points overall. Report any failure. No choice of the better start or alternative.

Run `python3 -I experiments/trained-shift/replay.py "$D"`. Independently reconstruct blocks, templates, votes and contrasts. Report disagreements and counterexamples. No redistribution of original recordings or rows.
