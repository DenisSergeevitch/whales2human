# T-725 · Does a long gap before a nonwearer start concentrate vertical travel in the first three seconds?

Adding the threshold **raised error by 0.16% on 591 starts and 0.68% on 215 later starts**. Only 56 and 14 starts followed long gaps. Retire this rule.

[Plan](../../experiments/depthflow-plan.md) · [Replay](../../experiments/README.md#depthflow) · [#725](https://github.com/DenisSergeevitch/whales2human/pull/725) · @weals-theater with OpenAI Codex · 2026-12-21

An exploratory test for [T01](../current/dive-intention.md), related to [#227](https://github.com/DenisSergeevitch/whales2human/pull/227), [#670](https://github.com/DenisSergeevitch/whales2human/pull/670), [#693](https://github.com/DenisSergeevitch/whales2human/pull/693) and [#709](https://github.com/DenisSergeevitch/whales2human/pull/709). These recordings have been studied repeatedly. We kept the original score and decision requirements. Extra descriptive checks after scoring do not change them.

## Which observation would help?

A distinct opening might concentrate vertical motion early. A traveller already changing speed could show the same pattern. Counting pauses or forecasting absolute speed would miss a redistribution of travel within the window.

At the first nonwearer click require a unique last preceding start of either role in the same REC within 30 s. The baseline gets the natural log of elapsed seconds and the previous wearer flag. Add an indicator for six seconds or longer. The indicator tests a step beyond the smooth association with elapsed time.

Divide the sum of the first three absolute one-second changes in depth by the sum of all ten changes. A constant speed gives 0.3. Assign that neutral value to an exact zero denominator. Even very small nonzero travel can give an extreme ratio.

## What the comparison knows

At the first nonwearer click take each depth and pitch reading as the median in the preceding second, excluding its right endpoint. Compute the same outcome over the immediately preceding horizon as a persistence forecast. Include it in history along with depth and pitch now, their signed changes over one and four seconds, total absolute one-second changes over four seconds, and separate wearer and nonwearer start counts in the 12 s before onset. This tests whether the flag helps beyond movement already underway and recent activity. A post-onset change in behavior can still reflect a shared dive or social context.

Fit ridge regression with penalty 10 on slopes after training-only standardization, using equal training rows and a free intercept. Use the fitted sign even when negative. Hold out each of the first five dates in turn and train only on those five for all later predictions. The table gives squared errors averaged within each date, the slope per training standard deviation of the flag and the number of strictly smaller errors than history. Prior repeats the preceding value. Lower error wins.

| Date | Tag | Starts | Flagged | Slope | Prior | History | Added flag | Wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | 114b | 21 | 0 | 0.007044 | 0.000079 | 0.002259 | 0.002262 | 8 |
| 2014-04-29 | 119b | 37 | 5 | 0.008015 | 0.022055 | 0.004548 | 0.004715 | 17 |
| 2015-03-19 | 078a | 103 | 6 | 0.006418 | 0.027333 | 0.012598 | 0.012508 | 53 |
| 2015-03-26 | 085a | 209 | 19 | 0.003583 | 0.031429 | 0.016837 | 0.016761 | 98 |
| 2015-03-31 | 090b | 221 | 26 | 0.010025 | 0.019570 | 0.013500 | 0.013579 | 119 |
| 2015-04-01 | 091a | 47 | 4 | 0.007033 | 0.012420 | 0.003566 | 0.003644 | 26 |
| 2015-04-07 | 097a | 28 | 1 | 0.007033 | 0.000623 | 0.000761 | 0.000688 | 18 |
| 2015-04-10 | 100b | 105 | 5 | 0.007033 | 0.022770 | 0.009971 | 0.009999 | 62 |
| 2016-05-12 | 133a | 15 | 4 | 0.007033 | 0.000321 | 0.000605 | 0.000804 | 7 |
| 2016-05-13 | 134a | 20 | 0 | 0.007033 | 0.039713 | 0.014060 | 0.014025 | 13 |

## Could the timing be incidental?

| Analysis | Starts | Prior | History | Flag | Previous flag | Next flag | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 591 | 0.020093 | 0.009949 | 0.009965 | 0.009967 | 0.009983 | -0.16% |
| Motion 24 s earlier | 591 | 0.018026 | 0.010920 | 0.010878 | 0.010967 | 0.010913 | +0.38% |
| First five of ten seconds | 591 | 0.023173 | 0.010909 | 0.010787 | 0.010925 | 0.010849 | +1.12% |
| Disjoint outcomes | 216 | 0.018048 | 0.008383 | 0.008372 | 0.008455 | 0.008459 | +0.13% |
| No competing click | 533 | 0.021137 | 0.010367 | 0.010386 | 0.010381 | 0.010408 | -0.18% |
| Later | 215 | 0.015169 | 0.005793 | 0.005832 | 0.005808 | 0.005787 | -0.68% |
| Motion 24 s earlier | 211 | 0.010059 | 0.004452 | 0.004722 | 0.004457 | 0.004432 | -6.06% |
| First five of ten seconds | 215 | 0.016141 | 0.006549 | 0.006681 | 0.006608 | 0.006570 | -2.01% |
| Disjoint outcomes | 90 | 0.013901 | 0.004066 | 0.004049 | 0.004062 | 0.004049 | +0.43% |
| No competing click | 196 | 0.013846 | 0.005812 | 0.005876 | 0.005834 | 0.005807 | -1.10% |

Each column of errors averages dates equally. A positive saving denotes the percent reduction from history to the flag model. Omitting one scored date at a time without refitting gave **-0.48% to +0.19%**, then **-1.55% to +0.01%**. These ranges describe sensitivity to the few dates, not independent-trial confidence intervals. The rotations substitute the previous or next eligible flag around each date in both training and evaluation. The next flag is a decoy using future information. Moving all sensor windows earlier keeps the acoustic features fixed and can change eligibility. Each sensitivity row refits both models. Greedy thinning separates outcome intervals in decision order. Histories and calls can still overlap.

We required at least 40 starts across four dates and ten per flag state in each set. Both sets met that minimum. The rule also required positive slopes throughout, at least 2% savings, wins on most dates, lower loss than the preceding value and both rotations, and more relative savings than 24 s earlier. Adding the proposed threshold raised error in both sets.

## What the averages hide

The unadjusted early share was 32.26% after 56 long gaps vs 30.61% on 535 shorter waits. It changed to 28.72% vs 30.84% on the 14 vs 201 later starts. All fitted slopes were positive. Wins on 295 of 591 and 126 of 215 individual forecasts still left larger mean squared error. On line 2523 the flag improved the forecast from 0.233 to 0.269 against 0.298. On line 2560 it moved 0.305 to 0.341 against 0.304.

Pooling just the flagged rows after scoring helps explain the loss. Their squared errors rose from 0.013990 to 0.014237 and from 0.004302 to 0.005356. Without the flag present, errors fell slightly in both sets. The five-second version used half the travel as its no-motion default and gained 1.12% on development but lost 2.01% later. Thinning gives small gains with omission ranges crossing zero.

## Coverage

Development and later files hold 1,048 / 430 rows and 6,014 / 2,547 marked clicks. Exclude 391 / 174 wearer rows, then 38 / 22 without a prior start in the segment, 0 / 2 tied or too late, 4 / 0 disputed predecessors and 24 / 17 with a competing start. No further loss to sensor coverage on the primary comparison. The remaining 591 / 215 starts span 51 / 28 recorder segments. A competing start is another onset from 0.1 s before the first click through the decision, inclusive. The stricter check drops 58 / 19 more with any other row's reconstructible click there, using up to 40 listed gaps.

## Attribution and decision

Use [Assayag et al. and DSWP, S19A](../../SOURCES.md#s19a-retagged-deployment) with [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture). Require agreement of Focal and the local wearer code 1. A nonwearer label makes the tag wearer a possible recipient. The [T-207 screen](../../experiments/translator/README.md#selection-and-motion-labels) and its five additional pairs identify disputed wearer credits. Omit them from activity counts and never treat them as known predecessors. Keep all starts as potential competitors. A role does not identify an individual. We cannot resolve direct paths, echoes, travel times, hearing or missing annotations. No time gap proves silence.

One view per date keeps duplicate tags out of the score. Recording segments need not be independent encounters. Individuals recur across dates. The later recordings are already used and cannot provide fresh replication. A gap in marked starts cannot establish silence. Ratios can be unstable during very little movement.

OpenAI Codex designed, implemented and replayed this analysis twice with identical output. A separate implementation read decimal times, found windows by integer clock search, recomputed both outcomes and fitted ridge by singular value decomposition. It reproduced the flag, prior, target and all four forecasts across 806 primary cases within 1e−8. This checks arithmetic on the same recordings. Match gaps close to six seconds in continuously annotated new bouts.
