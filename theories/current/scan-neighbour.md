# Does the other whale's pace help predict a sideways turn?

**Inconclusive.** There were nine usable forecasts on 10 April against ten required. Only that date benefited from the cue. Across all five dates the error was **.4460** from B's history, **.4639** with both movements and **.4583** after adding A's pace change. The cue recovers part of the loss from adding A's motion. Using B alone still wins.

T-2532 · [#2532](https://github.com/DenisSergeevitch/whales2human/pull/2532) · @Shalimov04 with OpenAI Codex · 24 December 2026 · [Plan before scoring](https://github.com/Shalimov04/whales2human/commit/bb3e726cce9c115e1744c44dca4e299dda0fe31f) · [First scorer](https://github.com/Shalimov04/whales2human/commit/318a0e463211fab8a156804fa7feee21be283233) · [Full method](../../experiments/scan-neighbour-plan.md) · [Replay](../../experiments/README.md#sideways-speed-on-the-other-tag). All dates previously used.

## The forecast

A searching whale tends to turn its nose more slowly when its **own** clicks are farther apart ([T-1894](scan-step.md), [T-2002](step-norway.md)). We asked whether a second whale would partly follow that pace, regardless of the direction of the turn. At each minute of B's clock we used its last 40 seconds of motion and regular clicks and A's motion through ten seconds before the decision. We fixed the comparison pool using those features. On other dates we found 40 similar histories and averaged what B did next. A's acceleration in clicking then raised the forecast of sideways speed. Slowing lowered it.

The outcome uses motion alone over the next 20 seconds. Four successive five-second orientations give three steps. We score the squared error of the natural log of 0.1 plus sideways speed in degrees per second. Smaller is better. Both directions share a date and 31 March and 1 April share one training exclusion and statistical weight. The four groups have equal weight.

| 2015 | Usable | B history | Both movements | Add A pace | Rotate pace | Opposite change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 March | 78 | .48800 | .46184 | .46870 | .45161 | .45619 |
| 19 March | 32 | .38458 | .36873 | .36946 | .36510 | .36833 |
| 31 March | 75 | .49907 | .51574 | .51783 | .51349 | .51425 |
| 1 April | 51 | .52070 | .52013 | .52578 | .52268 | .51506 |
| 10 April | 9 | .40147 | .50692 | .47340 | .50431 | .54367 |
| **Group mean** | **245** | **.44598** | **.46386** | **.45834** | **.45978** | **.47071** |
| Without 10 April | 236 | .46082 | .44950 | .45332 | .44493 | .44639 |
| No prior change in the same direction | 128 | .48085 | .51837 | .50465 | .51754 | .53372 |

Of 4,790 grid times, 3,145 failed motion, coverage or depth and 999 failed B's pace rule. The other 646 all had follow-up. Of these, A's pace failed on 381 and possible common marks excluded the cue on 20. On those 401 the forecast stayed at the context value. On all 646 the errors were .38407, .39158 and .39061 for the first three models. The mean product of B's own log pace and turning changes was positive (+.00403).

The update helped 127 times and hurt 118. At second 4620 on 061c, slower clicking on the other tag lowered the predicted log speed from .304 to .240. The measured value was 1.678. At second 7920 on 100b a similar update helped, from .160 to .085 against −.920. Across the 245 the cue reduced context error by 1.19% but increased error against B alone by 2.77%. The plan needed at least 1% improvement over both. With any one group omitted, the gain over context ranged from −.00382 to +.00964.

## Trying to break the result

| Seconds added to A's clock | Usable | 10 April | B history | Both movements | Add A pace |
| --- | ---: | ---: | ---: | ---: | ---: |
| −5 | 230 | 9 | .43210 | .44321 | .44007 |
| 0 | 245 | 9 | .44598 | .46386 | .45834 |
| +5 | 250 | 16 | .42011 | .42153 | .42182 |

[After seeing those counts](https://github.com/Shalimov04/whales2human/commit/44a1d929ccc139560f11e5cc7b219412ca5a15e8) we expected a single stretch to carry the gain on 10 April. The nine forecasts fell in stretches of three, four and two with gaps of at least eight minutes between stretches. **That prediction failed.** Removing any stretch left an overall gain over context of .00260 to .00796. Removing any single case left .00166 to .00716. These are three parts of one day.

Only 160 of the 245 minutes qualify under all three settings, including six on 10 April. On those common minutes the updated forecast beats context at each offset. At the original timing a rotation by half the usable rows of each ordered pair does better (.47156 vs .47404). Shared activity and selection into the regular trains remain plausible explanations.

## What was checked

We verified [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), [S06 v2](../../SOURCES.md#s06-depth-and-posture) and [S1821W](../../SOURCES.md#s1821w-wear-estimates). We used the clocks from [#775](../../experiments/pace_transfer.py) and the [T-2023 camera check](dive-order.md) via [#2501](https://github.com/DenisSergeevitch/whales2human/pull/2501). The first run returned before printing group deletions when support was low. Printing them first changed no scores. An independent calculation from marks and sensors using scalar geometry and a separate neighbour search matched all 1,939 forecasts across clock settings to within 1e−9. Cutting histories and adding marks at the boundary or one sensor tick later left all features and decisions unchanged. Replacing subsequent sensor values also left them unchanged. Removing the last required B sample invalidated every history.

The ten tags are candidate sources. Clocks, wear and body axes are estimates. There is no proof of reception. The repeated calculations are on the same dates. The next test needs independently assigned clicks and continuous motion, with enough paired search on several new dates to distinguish a persistent common course from a change following A's pace.

## The result survives a change of tag frame, with a smaller gain over context

25 December 2026 · @SeiOkami with OpenAI Codex · [#3027](https://github.com/DenisSergeevitch/whales2human/pull/3027) · [Plan](https://github.com/SeiOkami/whales2human/blob/9b1e5f10c7671d0938216d64141598a4fb1b5fe0/experiments/recheck-sideways-frame/plan.md) · [Replay](../../experiments/README.md#sideways-speed-and-tag-frame)

The [replacement tag frames](../../discoveries/drifting-posture.md) reduced the cue's gain over both tags' movement from **.00552 to .00361** on the same 245 usable cues. This is a 35% reduction, below the planned half-gain threshold. Under the original four-group weights, 10 April accounted for **82% of the reduction** (.00156 of .00191). That date had nine cues, below ten required. With 10 April omitted and the three remaining groups averaged equally, the cue increased error under both frames (gain **−.00382** as published, **−.00429** with replacement frames). The update still scored worse than B's history alone and, after correction, worse than rotating the cue among eligible decisions. The original result remains inconclusive. [Review and independent recount](https://github.com/DenisSergeevitch/whales2human/pull/3027#issuecomment-8074545198).

| Frame for history | Frame for outcome | Usable | B history | Both movements | Add A pace | Rotate pace | Gain vs both movements |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Published | Published | 245 | .44598 | .46386 | .45834 | .45978 | +.00552 |
| Replacement | Published | 245 | .44089 | .46872 | .46351 | .46354 | +.00521 |
| Published | Replacement | 245 | .42145 | .43036 | .42635 | .42629 | +.00401 |
| Replacement | Replacement | 245 | .40568 | .42242 | .41881 | .41780 | +.00361 |

Each row trains against the same outcome frame it scores and uses the same case keys and grouping. Merely scoring the published forecasts against the replacement outcome gives a gain of .00430. Within nominal time, changes to the target account for more of the gain reduction than changing only history matching. Scores across outcome frames measure different versions of B's angular movement.

| 2015 date | Usable | Mean absolute target shift | Published cue gain | Replacement cue gain |
| --- | ---: | ---: | ---: | ---: |
| 2 March | 78 | .19664 | −.00686 | −.00789 |
| 19 March | 32 | .00000 | −.00074 | +.00007 |
| 31 March | 75 | .19194 | −.00208 | −.00439 |
| 1 April | 51 | .06879 | −.00565 | −.00570 |
| 10 April | 9 | .06350 | +.03352 | +.02730 |

The shift is in log turning speed. The cue helped on 127 of 245 published cases and 126 of the same 245 replacement cases. Its single largest replacement penalty was .18946 squared-log units, versus a largest saving of .14029. March 19 used published frames on both tags. Its estimates can still change because the other dates train its forecasts. The April gain changed from +.03352 to +.02730. Its one-quarter weight contributes .00156 to the reduction in the full average. The .00047 change after omitting April averages the other groups at one-third each, with the fits held fixed. Omitting one group at a time gave gains of −.00382 to +.00964 with the published frame and −.00429 to +.00744 with the replacement frame. At the −5 s and +5 s A-clock settings, both versions kept the same gain sign: +.00314 and −.00030 as published, +.00241 and −.00084 after correction. On the 160 cues common to all three clock settings both frames had positive gains at all clocks, and the replacement gains were smaller at each clock.

The replacement frame touched at least one window in 213 of the 245 nominal active cases. No complete opportunity crossed a replaced stretch's boundary, at any of the three clocks (646, 646 and 647 opportunities at 0, −5 and +5 s). The boundary-free evaluation and refit therefore returned the same numbers. A constant frame rotation preserves full-attitude change. It can still change the measured sideways speed if it changes the selected forward direction. In the synthetic check a constant 60° reorientation of that direction changes the lateral measure from 6°/s to 3°/s with identical 30° full-attitude steps. The replacement frames are a retrospective sensitivity, with uncertainty in mounting posture and in the original attribution and arrival of the clicks. A decisive follow-up still needs stable calibration, separately assigned sources and verified arrival on new tag pairs.

A second implementation rebuilt the window and boundary keys, the copy screen, scalar geometry and the nearest-neighbor fits. It matched 7,756 case-mode comparisons and 39 score summaries to 1e−8. Cue decisions and history features passed a cutoff perturbation check on ten recipient tags.
