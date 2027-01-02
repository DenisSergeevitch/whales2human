# Does the trained score switch more often on the same windows?

T-2648 · @ivanbaluta · 29 December 2026 · exploratory paired measurement audit

[The trained comparison, #4639](https://github.com/ivanbaluta/whales2human/blob/77e3d09c7a0b401d383be208dceeb7d285a6a3b4/experiments/trained-shift/README.md) changed its decision on 25.50% of pairs under separate reversals with equal date weights. [The untrained study, #4628](https://github.com/ivanbaluta/whales2human/blob/ff1b229aa15dea746b5fcf61a36240ed76bf629f/experiments/one-click-shift/README.md) reported 13.79%, using a different rule and a larger sample. We share their recordings. A positive trained minus untrained difference on the **same** late windows with the **same** rule would distinguish a difference between scores from an explanation entirely due to selection and the pass rule.

We have seen both studies, including many component scores, [T-2648](../../discoveries/click-imprint.md), [#4268](../matched-search-rhythm/plan.md), [#4282](../within-sample/README.md) and [#4614](https://github.com/ivanbaluta/whales2human/blob/e687c56bdfbdd0a53b6b17712c6b5ced4b529ec3/experiments/rhythm-transfer/plan.md), which compared scores on a different task. No new matched comparison inspected. All dates, including other tags and annotations, are [reused](../../SOURCES.md#which-recordings-overlap). Offline after both windows and controls, no listener forecast or progress claim. A score may reflect a neighbour, echoes or mount motion. No per-click identity follows from the wearer.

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

## Original training and checks

Use binary64 and the [original code](../click-imprint/order.py). Split each full sorted unique sss list at gaps outside [0.25, 1.5] s. Take nonoverlapping 48-mark blocks starting with the first in each stretch. Discard tails, then blocks outside [on+48, off-48]. For mid = (on+off)/2, use only blocks ending strictly before mid-60 for training and only blocks starting strictly after mid+60 for evaluation. Discard the rest. Require at least 20 early and 20 late blocks per tag, else abstain for that tag. Retain all early training blocks under that rule regardless of position labels.

Fit each tag and each sensor separately, A for acceleration and M for magnetic comparison. Use [score.vector and template](../click-imprint/score.py). Take second differences on each axis. With i = floor(fs*t) and f = fs*t - i, interpolate (1-f)d[i+j-1] + f*d[i+j] for j = -2 through 2. Normalize each 15-vector to unit length, leaving zeros. Average over 48 marks. Per early block subtract the mean of the vectors for the same block at -17 and +17 s from the actual block vector to obtain x. Add 0.1 times trace(C)/15 to each diagonal of population covariance C of x. Solve the regularized system against mean x and normalize the weights to unit variance under the regularized matrix. Freeze for both starts and all controls. Stop for bad pins, rates or IDs, singular calibration, missing or nonfinite sensor samples.

For original X and reversed R take the dot product of each block vector with the weights. Give X one point if strictly higher, half on an exact tie, else zero. Reverse the gaps keeping endpoints by reflecting each interior time around their midpoint. Repeat at -17 and +17 seconds, shifting **both** X and R. These are separate background comparisons. No requirement to beat the two shifts in a single window. Average within tag, then equally over eligible tags on a date, then equally over dates.

Require the published 2,445 late blocks on nine dates and pooled credits at 0, -17, +17 s of A [1610,1193,1232] and M [1431,1246,1209]. Equal-date means must agree within 1e-8 with A [0.65258311,0.49369676,0.50335085] and M [0.63505153,0.52291161,0.49303170]. Stop on disagreement.

## Match the opportunities

Use the [#4639 selection](https://github.com/ivanbaluta/whales2human/blob/77e3d09c7a0b401d383be208dceeb7d285a6a3b4/experiments/trained-shift/plan.md) unchanged.

- Broad audit - all nine dates. Append the immediate next mark on the full list to each original late block only if the gap is within [0.25, 1.5] s and that mark <= off-48. No position filter. Adjacent pairs can share a mark. Match on full tag and one-based starting rank, once per pair. Verify padded early and late ranges (17.4 s on each side) are disjoint on each tag, and each trained first vote against the parent on both sensors and all shifts.
- Primary - among those pairs exclude both 10 April tags. Keep only ranks that start a maximal regular stretch (first mark of the list or preceding gap outside [0.25, 1.5] s). No sliding to become eligible. Require tag_position=ok throughout [first-17.4, mark49+17.4] s inclusive. Bouts are half-open [start_s,end_s), adjacent clear bouts allowed. Also repeat without this position screen. The 115b positions are all unknown. Require 2,426 broad, 940 outside April 10 at stretch starts before the screen, 784 primary and 545 primary on the other wearers.
- Reproduce #4628 separately without a late restriction outside 10 April, taking only the first 49 per maximal regular stretch of length >=49 with first >= on+48 and mark49 <= off-48 and the same position screen. Require 1,466 pairs and 195 separate, 126 common acceleration switches under its pass rule. Check every primary rank against that sample. For #4639 require 191 separate and 79 common primary acceleration switches, 515 and 220 broad. Stop for any disagreement.

## Cross the scores and decision rules

1. Compare marks 1-48 then 2-49. Reuse the same input vectors v described above, same time origin, same sensors, same shifts. The trained score T is the dot product with the frozen early weights. Untrained U is the squared norm of v, with no fitted parameters. For each window score the original X, its own reversal R and the common reversal F. Reverse all 49 once for F, retaining endpoints, then use the last 48 reflected times for start 1 and first 48 for start 2. This keeps 47 reflected times common at the cost of per-window endpoint matching.
2. Primary rule - direct T-2648 choice of X against R at zero shift, same for both methods. Also report F. Repeat at -17 and +17 s moving both rivals and average these two background summaries. Additional #4628 rule for both scores - at zero require X strictly greater than its rival (R or F) and X at both -17 and +17 s. Give 1 for a pass, 0 for any loss or tie here. This extra rule changes the decision threshold, never the weights.
3. Count a switch only for a strict 0 to 1 or 1 to 0 transition. Report both directions, tie counts and credits by start. Include half-credit direct ties in denominators. Cross-tabulate switches for T and U on the same pairs. Report the first example of each exclusive direction (only T switches or only U switches) in table and list order for the primary comparison. Compare T minus U switch rates under both rules and both reversals. For R report the change in that gap under the extra rule. For direct choice report the R gap minus the F gap. Show how selection, rule and score change the two earlier rates along one explicit path. Do not treat this decomposition as unique.
4. **Projection control.** The methods differ in both fitting and score form. For the primary direct comparison also compute the expected switch rate for the same untrained, uniformly random unit direction used for both starts in place of the fitted weights. With d1 and d2 the two vector differences v(X)-v(R), report the mean of arccos(clip(cosine(d1,d2),-1,1))/pi. Set the probability to zero if either difference is zero (tie). This is the fraction of directions giving opposite signs by rotational symmetry in the span of d1,d2. It is an analytic diagnostic, no draws or choice of axes. If the trained score switches less than this reference, increased switching versus U alone cannot be attributed to fitting. This control does not isolate a causal effect of training.

## Decision

Primary contrast is the paired switch rate T minus U in percentage points for A, direct rule, separate reversals at zero, in the 784 primary pairs. Average within tag then equally over eligible tags within date and over dates. For other wearers replace date by ID. Empty groups abstain. Predict more trained switches. Require >=5 dates and >=4 other IDs, a strictly positive difference in a strict majority of each and positive means after every single omission in **both** groupings. Otherwise unsupported or insufficient groups. Show each group, omission ranges and fraction of sign assignments to group differences reaching the observed mean (1e-12 slack in proportions, exchangeability sensitivity only). Do not pool the two groupings as independent evidence. Join 12-13 May 2016 as one date and restrict to the four photo agreements separately as checks. M, background, rule, reversal, other selections and projection checks cannot rescue a miss.

Run `python3 -I experiments/score-pairs/compare.py "$D"`. Independently verify selection, both scores, paired counts and group means. Report contrary results, unresolved assumptions and any changes. No raw data redistribution or contact.
