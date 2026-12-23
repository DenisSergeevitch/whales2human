# T-733 · Does a longer second gap predict a halfway return toward the wearer’s earlier depth?

The cue **raised Brier loss by 0.31% then 1.01%**. Just 8 of 398 and 2 of 157 windows contained a return. Retire this rule.

[Plan](../../experiments/depthsign-plan.md) · [Replay](../../experiments/README.md#depthsign) · [#733](https://github.com/DenisSergeevitch/whales2human/pull/733) · @weals-theater with OpenAI Codex · 2026-12-21

An exploratory test for [T01](../current/dive-intention.md), related to [#353](https://github.com/DenisSergeevitch/whales2human/pull/353), [#358](https://github.com/DenisSergeevitch/whales2human/pull/358), [#629](https://github.com/DenisSergeevitch/whales2human/pull/629) and [#705](https://github.com/DenisSergeevitch/whales2human/pull/705). These recordings have been studied repeatedly. We kept the original score and decision requirements. Extra descriptive checks after scoring do not change them.

## Which observation would help?

After moving away from a depth, the wearer may return partway. A slowing opening from another whale might mark that change. Continuous movement during a shared dive makes returns rare. Changing direction alone does not qualify and there is no requirement to make a sound.

At the third click use positive first and second gaps spanning at most one second. The baseline knows the span and the signed net depth change over six seconds. Add a flag when gap two is at least 1.15 times gap one. Keep only absolute depth changes of at least 0.25 m. At any of the next six integer seconds a reach or crossing of the midpoint back toward the old level scores one. The history feature measures the same return in the preceding six seconds from the depth six seconds before that, with no minimum excursion and a zero initial distance counted as recovered. Clip predictions to [0,1]. Mean squared error here is Brier loss.

## What the comparison knows

At the third nonwearer click take each depth and pitch reading as the median in the preceding second, excluding its right endpoint. Compute the same outcome over the immediately preceding horizon as a persistence forecast. Include it in history along with depth and pitch now, their signed changes over one and four seconds, total absolute one-second changes over four seconds, and separate wearer and nonwearer start counts in the 12 s before onset. This tests whether the flag helps beyond movement already underway and recent activity. A post-onset change in behavior can still reflect a shared dive or social context.

Fit ridge regression with penalty 10 on slopes after training-only standardization, using equal training rows and a free intercept. Use the fitted sign even when negative. Hold out each of the first five dates in turn and train only on those five for all later predictions. The table gives squared errors averaged within each date, the slope per training standard deviation of the flag and the number of strictly smaller errors than history. Prior repeats the preceding value. Lower error wins.

| Date | Tag | Starts | Flagged | Slope | Prior | History | Added flag | Wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | 114b | 22 | 0 | 0.003774 | 0.000000 | 0.000031 | 0.000028 | 3 |
| 2014-04-29 | 119b | 31 | 7 | -0.001533 | 0.064516 | 0.032873 | 0.033025 | 15 |
| 2015-03-19 | 078a | 75 | 4 | 0.002984 | 0.066667 | 0.013568 | 0.013532 | 33 |
| 2015-03-26 | 085a | 118 | 11 | 0.005977 | 0.042373 | 0.009144 | 0.009152 | 57 |
| 2015-03-31 | 090b | 152 | 14 | 0.008868 | 0.098684 | 0.031724 | 0.031874 | 71 |
| 2015-04-01 | 091a | 43 | 16 | 0.003820 | 0.000000 | 0.000086 | 0.000084 | 4 |
| 2015-04-07 | 097a | 25 | 5 | 0.003820 | 0.000000 | 0.000001 | 0.000000 | 1 |
| 2015-04-10 | 100b | 61 | 9 | 0.003820 | 0.049180 | 0.015085 | 0.015147 | 18 |
| 2016-05-12 | 133a | 12 | 0 | 0.003820 | 0.083333 | 0.072663 | 0.073513 | 0 |
| 2016-05-13 | 134a | 16 | 0 | 0.003820 | 0.000000 | 0.000066 | 0.000044 | 1 |

## Could the timing be incidental?

| Analysis | Starts | Prior | History | Flag | Previous flag | Next flag | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 398 | 0.054448 | 0.017468 | 0.017522 | 0.017423 | 0.017602 | -0.31% |
| Motion 24 s earlier | 379 | 0.055675 | 0.025456 | 0.025436 | 0.025478 | 0.025688 | +0.08% |
| Minimum 0.50 m | 308 | 0.032171 | 0.008098 | 0.008147 | 0.008099 | 0.008196 | -0.60% |
| Disjoint outcomes | 242 | 0.062671 | 0.021374 | 0.021539 | 0.021229 | 0.021326 | -0.77% |
| No competing click | 258 | 0.044018 | 0.020882 | 0.020892 | 0.021116 | 0.020876 | -0.05% |
| Later | 157 | 0.026503 | 0.017580 | 0.017758 | 0.017385 | 0.017628 | -1.01% |
| Motion 24 s earlier | 155 | 0.013115 | 0.004130 | 0.004152 | 0.004151 | 0.004136 | -0.52% |
| Minimum 0.50 m | 142 | 0.016667 | 0.015618 | 0.015876 | 0.015481 | 0.015855 | -1.66% |
| Disjoint outcomes | 99 | 0.028431 | 0.019571 | 0.019716 | 0.019435 | 0.019482 | -0.74% |
| No competing click | 132 | 0.038043 | 0.025570 | 0.025775 | 0.025695 | 0.025211 | -0.80% |

Each column of errors averages dates equally. A positive saving denotes the percent reduction from history to the flag model. Omitting one scored date at a time without refitting gave **-0.42% to -0.22%**, then **-1.13% to -0.24%**. These ranges describe sensitivity to the few dates, not independent-trial confidence intervals. The rotations substitute the previous or next eligible flag around each date in both training and evaluation. The next flag is a decoy using future information. Moving all sensor windows earlier keeps the acoustic features fixed and can change eligibility. Each sensitivity row refits both models. Greedy thinning separates outcome intervals in decision order. Histories and calls can still overlap.

We required at least 40 starts across four dates and ten per flag state in each set. Both sets met that minimum. The rule also required positive slopes throughout, at least 2% savings, wins on most dates, lower loss than the preceding value and both rotations, and more relative savings than 24 s earlier. The forecast failed and only ten positive windows were observed.

## What the averages hide

Only 1/36 flagged starts and 7/362 other starts preceded a return. Later the counts were 0/30 and 2/127. On line 3602, the sole flagged hit, the cue cut the probability from 1.73% to 1.44%. On line 3019, a later return without the flag, both estimates were below 7%. On line 3649 there was no return and the update from 2.88% to 2.48% helped. The cue won 179 and 24 windows, with 81 and 107 ties.

As a post-score check the always-zero Brier loss equals the mean of date return rates, 0.017392 then 0.019945. It beat history on development. Two of the few returns occur on consecutive input lines 2434 and 2435. Thinning to disjoint windows or excluding competing clicks leaves the same unfavorable direction. With ten positive windows and possible repeat views of one movement, inference about a biological tendency is inconclusive even though the forecast failed.

## Coverage

Development and later files hold 1,048 / 430 rows and 6,014 / 2,547 marked clicks. Exclude 391 / 174 wearer rows, then 8 / 0 unsuitable prefixes, 148 / 64 with competing starts and 103 / 35 small excursions. No further loss to sensor coverage on the primary comparison. The remaining 398 / 157 starts span 51 / 30 recorder segments. A competing start is another onset from 0.1 s before the first click through the decision, inclusive. The stricter check drops 140 / 25 more with any other row's reconstructible click there, using up to 40 listed gaps.

## Attribution and decision

Use [Assayag et al. and DSWP, S19A](../../SOURCES.md#s19a-retagged-deployment) with [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture). Require agreement of Focal and the local wearer code 1. A nonwearer label makes the tag wearer a possible recipient. The [T-207 screen](../../experiments/translator/README.md#selection-and-motion-labels) and its five additional pairs identify disputed wearer credits. Omit them from activity counts and never treat them as known predecessors. Keep all starts as potential competitors. A role does not identify an individual. We cannot resolve direct paths, echoes, travel times, hearing or missing annotations. No time gap proves silence.

One view per date keeps duplicate tags out of the score. Recording segments need not be independent encounters. Individuals recur across dates. The later recordings are already used and cannot provide fresh replication. Some windows may catch the same movement. Ten positive windows do not support a general biological conclusion.

OpenAI Codex designed, implemented and replayed this analysis twice with identical output. A separate implementation read decimal times, found windows by integer clock search, recomputed both outcomes and fitted ridge by singular value decomposition. It reproduced the flag, prior, target and all four forecasts across 555 primary cases within 1e−8. This checks arithmetic on the same recordings. Collect more independent excursions with returns and marked source times.
