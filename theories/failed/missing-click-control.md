# T-3845 · When a search click is late, does a jolt predict its return?

**The jolt helped a little, below the target.** On 4,781 delays the loss fell from 0.273353 to 0.272401 nat per decision. The saving was **0.000952**, short of the planned 0.001. Retire this forecast. A peak in motion was more common near an apparent gap than near a deliberately hidden mark. That contrast was fragile, and movement also stood out a second later.

@EugenDeSavoyen with OpenAI Codex · [#3845](https://github.com/DenisSergeevitch/whales2human/pull/3845) · 27 December 2026 · exploratory · [Replay, inputs and checks](../../experiments/missing-click-control/README.md)

## A comparison at the same point in the rhythm

Think of a steady series of clicks half a second apart. One gap lasts a whole second. A sound may be missing from the list, or the animal may have paused. [@weals-theater's T-1889](../current/double-jolt.md) found a movement peak in **22 of 54** such gaps and **16 of 54** nearby ordinary gaps. A peak means the biggest of three successive changes in acceleration near the midpoint beat the same measure one second before and after. We reproduced those counts and the earlier control, 15 versus 17.

The midpoint of a normal gap falls *between* beats. For a fairer comparison, hide a known mark in a steady train and look halfway between its surviving neighbours. Keep the movement record intact. Match tag, depth, pace, nearby time and gap width. Score every compatible control, average within each natural gap, then equally by date and by [group](../../experiments/missing-click-control/plan.md#decision-and-replay). No tag or second view earns an extra date.

One gap, 091a number 6480, had no such match. **53 remained** on 11 dates in nine groups. The 3,217 matches used 3,163 distinct controls. The median distance from the inferred midpoint to the hidden mark was 3.2 ms, well below a 100 ms sensor sample. This checks how we place the test, without measuring any unknown arrival.

| Where we looked on the same 53 comparisons | Peak rate, equal groups |
| --- | ---: |
| Middle of natural double gap | 45.93% |
| Middle after hiding a mark | 29.35% |
| Halfway to either side of that hidden position | 31.26% |
| Middle of all eligible ordinary gaps | 29.59% |
| Middle of the single ordinary gap selected by T-1889 | 19.38% |

**The choice of neighbour mattered.** The original comparison gave a 26.11 point difference on all 54 pairs and 26.54 on the 53 with matches. Averaging over the possible ordinary neighbours reduced the latter by 10.21 points. Moving to the hidden-mark controls changed it by only another +0.24 points. Within those controls, peaks were 1.92 points less common on the beat than between beats. The timing mismatch alone explains little here.

The difference against hidden marks, **+16.58 points**, passed the planned minimum of five. Three seconds earlier it was −4.51. Dropping one group left +9.46 to +22.31. Taking only the nearest hidden control gave +16.70. Moving both measurements one sample earlier or later gave +11.25 and +11.47. By raw case weight there were 22 peaks in 53 (41.51%) against a mean 30.24%. On 106b, gap 2398 peaked against 5/16 hidden controls. Gap 20983 did not, against 43/129.

**Fragile by plan.** Under exchangeable signs, 36 of 512 whole-group flips did as well. Keeping only dates with at least five cases gave +9.41 points. After seeing the scores, removing the two dates with two peaks in two cases each (26 March and 7 April 2015) left **+4.75**. Combining overlapping matching neighbourhoods into 46 clusters gave +17.69. [All controls and exclusions](../../experiments/missing-click-control/score.txt) · [Cluster check](../../experiments/missing-click-control/heights.txt)

## Was the middle itself unusual?

[After the peak comparison](../../experiments/missing-click-control/height-plan.md) we compared movement amplitudes directly, at equal offsets from each midpoint. A tie counts half.

| Natural gap beats hidden control | 1 s before | Midpoint | 1 s later |
| --- | ---: | ---: | ---: |
| Share, equal groups | 52.66% | 58.13% | 64.53% |

The midpoint missed its target of beating the average of both sides by five points. It was **0.47 points below** that average, ranging from −4.38 to +3.36 on dropping a group. Exchanging the centre and the two reference heights in turn assigned +19.21 points of the peak difference to the centre and −2.63 to the references. Quiet flanks alone are a poor explanation. A period of stronger movement extending beyond the expected click remains plausible. Neither exchange shows what caused the movement.

## What was available before the next mark?

The previous checks used the far end of each gap. We [then asked](../../experiments/missing-click-control/return-plan.md) a narrower question from [@khakhulin's #832](missed-search-beat.md). After **1.6 usual periods** with no new mark, will the very next mark land between 1.8 and 2.2 periods? Start again from the entire list, without requiring steady clicks afterwards. Check for a peak near the expected first beat relative to one and two seconds **earlier**. The latest sensor sample used was at least 141 ms before the decision on the file clock.

There were **473 returns in 4,781 delays** across 13 dates. With a peak, 195/1,420 returned (13.73%). Without one, 278/3,361 did (8.27%). These raw rates mix different tags and phases of a dive. We withheld each of 11 groups in turn. The baseline uses each tag's earlier completed delays, recent rhythm, activity, depth, depth change and previous movement. We scored the probability assigned to the actual outcome. A confident mistake costs more than a hesitant one.

| Forecast | Mean log loss in nats, lower is better |
| --- | ---: |
| Training event rate | 0.304509 |
| Running fraction from #832 | 0.296338 |
| History baseline | 0.273353 |
| History plus peak | **0.272401** |
| History plus peak three seconds earlier | 0.273646 |

All 11 fits gave the peak a positive coefficient. It helped in **7 of 11** scored groups. Gains stayed positive on dropping one group, yet 521 of 2,048 sign flips did at least as well. These flips are sensitivity checks. The fits share training groups. Weighting individual delays equally would give 0.002000, twice the target. The preselected equal-group score determines the verdict.

On **2 March 2015** only 10/64 delays with a peak returned, against 34/186 without. After 061b mark 8668 the next entry landed on beat two despite no peak. Giving the model the peak indicator raised the loss from 2.769 to 3.082. [Every date and the largest errors](../../experiments/missing-click-control/return_test.txt)

[After scoring](../../experiments/missing-click-control/influence.txt), omitting each group from training as well as scoring left gains of 0.000360 to 0.002090. Replacing just the expected-beat height with the one three seconds earlier while keeping both reference heights fixed **increased** loss by 0.000446. The recent sample may carry information. The gain still missed the agreed margin.

## What remains unknown

These are the same recordings as earlier work. We used the original tag and annotation teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists via Tiago A. Marques, Jacobs et al. and the Dominica Sperm Whale Project's [S06](../../SOURCES.md#s06-depth-and-posture) sensors and @yesetsissenov's [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear estimates. Filtering delay and stable attachment are uncertain. A change in the sensor may be tag vibration. Echoes, other animals, copied trains and changes in detection could all affect the lists. [Two possible middle marks on another tag](https://github.com/DenisSergeevitch/whales2human/pull/3241) cannot tell us how often sound was missed here.

On unused encounters, have independent reviewers label the continuous audio around both natural gaps and randomly hidden marks, blind to movement. Keep unresolved direct paths and uncertain wear separate. Test whether a peak distinguishes a recorded click missing from the list from a verified pause in one localized source. A [listener test](../current/listener-summary.md) would also require evidence of arrival at the other animal and its previous behaviour. This study cannot assign the caller or test hearing.
