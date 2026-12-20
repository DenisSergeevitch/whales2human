# T-60 · Does a change inside the clicks predict a larger turn?

**The forecast failed on a separate recording day.** Adding the change to a forecast based on movement, click rhythm and activity made 14 of 26 predictions closer and 12 worse. The larger misses outweighed the small wins. Mean squared error rose **0.75%**. One miss accounts for the direction of that difference. Even the most favorable single deletion falls short of the planned 2% improvement.

Each click contains smaller pulses. We compared the spacing of those pulses across two incoming calls and asked how far the whale carrying the recorder would turn in the next three seconds. Imagine turning left and then turning back. That counts as little net change here. The concurrent [#59](https://github.com/DenisSergeevitch/whales2human/pull/59) measures cumulative turning on overlapping recordings. We chose a binary change and held out repeated wearers together. We also used a different recorder on 31 March. These are related analyses of many of the same animals.

## One miss worth checking

Source rows include the header as row 1 in [Assayag et al. (S60A)](../../SOURCES.md#s60a-retagged-dominica-annotations). Angles come from [Jacobs et al. (S06)](../../SOURCES.md#s06-depth-and-posture).

| 12 April 2016 · sw103a | Turn in 3 s before onset | Forecast without change | With change | Actual net turn |
| --- | ---: | ---: | ---: | ---: |
| Rows 3113 → 3114 | 6.35° | 3.31° | 3.63° | 12.08° |
| Rows 3222 → 3223 | 0.87° | 3.22° | 3.71° | 1.32° |
| Rows 3223 → 3224 | 4.95° | 11.44° | 11.89° | 2.13° |

All three pairs crossed the pulse threshold. In the first, the update helped a little. In the last, even the baseline expected a much larger turn. Raising it added **8.58 deg²** of error, more than the net **5.02 deg²** added across the whole date.

After seeing this miss we dropped each forecast in turn, keeping the models fixed. The best deletion, row 3224, gave **0.61%** improvement. Dropping each of seven local runs in turn gave **−2.19% to +0.99%**. Only omitting the last run reversed the loss. These are influence checks within one recording, not independent encounters. The failure to clear 2% is more robust than the sign.

## What the forecasts knew

The [first commit](https://github.com/laruss/whales2human/blob/f4b5eb3470cbeb44e559170499c925aa2594a8ee/experiments/pulse-turn-plan.md) fixed the comparison before outcome measurement. The [decision log](../../experiments/net-turn-plan.md) records the development result, additional checks and [transfer lock](https://github.com/laruss/whales2human/commit/261fadff7b27325b14f0806fe07a0f9845119b80). This is exploratory. Earlier work includes [F02](descent-command.md), [#13](https://github.com/DenisSergeevitch/whales2human/pull/13) and [#39](https://github.com/DenisSergeevitch/whales2human/pull/39).

1. Take consecutive non-focal starts on one recorder 1–15 s apart. Use the first three clicks of each. The first triple must finish before the second starts. Each inter-pulse interval (IPI) must be 1–7 ms, spanning at most 0.20 ms within a triple. Flag a change if the two median IPIs differ by at least 0.20 ms. The hypothesis predicts **more** turning.
2. Issue at the first 10 Hz tick at least 100 ms after the third arrival. Use file seconds on the same tag, with tick zero at sample zero. The target is the angle between forward directions from pitch and heading now and 30 ticks later. Require finite depth and orientation throughout the window, including six seconds of history. Apply [W02](../../discoveries/dive.md) release limits. Keep the earliest eligible issue, then require ≥3 s between issues.
3. Predict from the wearer's net turns over 1, 3 and 6 s, pitch, depth and 3 s depth change. Include marked focal and other starts over 15 s, time between the two calls, a local role switch and their four opening gaps. Fit again adding only the change flag. Both use ridge regression with training-only scaling, penalty 10 and a free intercept. Predictions stay between 0° and 180°.
4. Give each date equal weight after averaging squared errors within it. Hold out whole dates, grouping 19 and 26 March by the same named wearer. Train on all seven for sw103a, which has no reliable wearer name. The six [F04](dive-state.md) dates play no part. The 2016 date was known from other work and is now spent for this forecast.

## Where the advantage went

Lower mean squared error (deg²) is better. The control moves each flag to the following forecast, wrapping within consecutive runs with at most 60 s between issues, and refits. This keeps local activity and change counts but breaks exact alignment where possible. It alters 122 development and 10 transfer labels. One shift is a diagnostic, not a null distribution.

| Recording date | Changed / scored | Baseline | With change | Shifted |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2/14 | 12.888 | 12.586 | 11.639 |
| 2014-04-24 | 0/19 | 6.939 | 6.989 | 7.060 |
| 2014-04-29 | 0/32 | 7.394 | 7.370 | 7.444 |
| 2015-03-02 | 69/310 | 18.220 | 18.334 | 18.005 |
| 2015-03-19 | 8/44 | 156.829 | 156.797 | 156.140 |
| 2015-03-26 | 19/119 | 16.210 | 16.153 | 16.425 |
| 2015-03-31 | 4/103 | 40.095 | 40.103 | 39.858 |
| **Development** | **102/641** | **36.939** | **36.905** | **36.653** |
| **2016-04-12 transfer** | **9/26** | **25.840** | **26.033** | **27.091** |

Development was **inconclusive**. Only four of six wearer groups had both labels, below the planned five. The fitted increase was 0.47°. Refitting can change predictions even on dates without the flag. The gain of 0.094% trailed the shifted 0.775%. Reversing whole wearer contributions gave 22/64 arrangements at least as favorable, above the 0.05 limit. These correlated folds offer limited precision. Excluding 2 March and refitting turned the development gain into a 0.43% loss and worsened the transfer loss to 3.04%. Transfer cleared the three-per-class support rule and failed the direction test.

- **Movement already underway.** Across development cases the tagged whale had already turned 6.52° on average before changed openings versus 5.75° before the others. The following turns averaged 6.34° and 5.88°. Keeping only cases with ≤5° in the three seconds ending strictly before onset gave losses of 0.04% (344 cases) and 8.39% (11 transfer cases).
- **Ambiguity.** Excluding both-gap lookalikes on other recorders that day, regardless of clock offset or role, left 505 development forecasts with 0.41% gain versus 1.10% shifted. There is no second view to apply this screen on transfer.
- **Additional checks after development.** Requiring all opening gaps ≥20 ms left 630 development cases with 0.094% gain and all transfer cases. Restricting to the same local role gave +0.15% in 529 and −5.55% in 18. With absolute error, less sensitive to the 89° turn at row 1415, development went from 3.128° to 3.123° and transfer from 3.732° to 3.744°.

## What counted as another whale?

We required non-focal labels, local role >1 and IDN 0. The wearer supplies the movement trace. Another row's mark within 2 ms of either triple or a possible copy within 1 s matching both gaps to 2 ms disqualifies the pair. Reconstruct marks only through the first invalid gap and use only arrivals through issue. This cannot resolve unmarked echoes. [Sharma et al. (S01)](../../SOURCES.md#s01-dominica-dialogues) describe using pulse intervals among the cues for attribution. Labels could depend on the very feature tested. They are retrospective annotations. See also the [role conflict](https://github.com/DenisSergeevitch/whales2human/pull/21) and [IPI variability](../../SOURCES.md#s60b-pulse-variability).

| Selection in order | Development | Transfer |
| --- | ---: | ---: |
| All marked calls on chosen tags | 2,462 | 134 |
| Non-focal starts | 1,507 | 87 |
| First start without predecessor | −7 | −1 |
| Outside time window | −281 | −14 |
| Invalid opening or pulse spread | −485 | −45 |
| Earlier triple still in progress | 0 | 0 |
| Competing mark or copy | −36 | 0 |
| Insufficient sensor coverage or release cutoff | −16 | 0 |
| Overlapping forecast window | −41 | −1 |
| **Forecasts / local runs** | **641 / 59** | **26 / 7** |

The pairs reuse earlier calls. They involve 912 and 38 distinct openings respectively (2,736 and 114 annotated clicks). There are only eight recording dates. Missing marks cannot establish silence. The tag measures arrivals. Delay to the animal, acoustic paths, the sender's motion and the wearer's perception are unresolved. The contrast could reflect recording angle or shared activity. It cannot establish a new caller, hearing or intent.

**Retire this forecast.** A stronger test needs independently localized callers on new dates with synchronized tracks of both animals. Compare changes from a single known caller with genuine caller switches at similar relative bearings and prior motion.

[Run the analysis and list every miss](../../experiments/README.md#net-turns-after-a-change-in-pulse-spacing) · [Log](../../LOG.md#contributions) · [PR #60](https://github.com/DenisSergeevitch/whales2human/pull/60)
