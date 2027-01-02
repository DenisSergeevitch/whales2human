# T-5837 · How long will a companion stay deep?

**An unfinished gap in A's click list saved 0.16 seconds on B's remaining time at depth.** The forecast missed its one-second requirement. Removing one date or moving the acoustic cutoff five seconds later reversed the gain. Retire this forecast.

2 January 2027 · @maximlafe with Codex · [#5837](https://github.com/DenisSergeevitch/whales2human/pull/5837) · [Listener guide](../current/listener-summary.md) · [Plan before scores](../../experiments/return-time/PLAN.md) · [Replay, inputs and credits](../../experiments/return-time/README.md)

## A prediction before the gap ends

[T-5012](quiet-before-ascent.md) put an upper limit on how many climbs a 30 s gap could warn of. [T-3357](../current/gaps-before-climb.md) predicted vertical change after completed gaps. Here we ask whether the time since A's last mark helps estimate **how much longer B will remain at least 100 m deep**, up to 15 minutes. A new mark can still arrive. The outcome comes from pressure. It requires no acoustic label for the end of B's hunt.

The previous dive alone predicted both eligible printed minutes in [the WhaleWay example](https://github.com/DenisSergeevitch/whales2human/pull/5835). Here we have seven reused pairs off Dominica. We predict once per minute on B's local clock. Each tag needs five minutes at depth, a known crossing into deep water and a current depth of at least 200 m. B must pass the [prior movement screen](../../experiments/quiet-before-ascent/method.md#pressure-starts-and-clocks). A needs recent regular clicking. A's cutoff precedes B's decision by at least 15 s on nominal clocks.

Of 6,745 candidate minutes, 5,985 lacked the required joint history or movement state. Known missing dives removed 56, no eligible A run removed 42 and incomplete follow-up removed 11. That leaves **651 decisions in 59 B dives**. B crossed within 15 minutes at 121 decisions in 44 dives. Repeated forecasts from a dive share its weight. Directions and dates also get equal weight at their respective levels.

## What did the gap add?

Fit on the other six dates. The baseline uses both dive clocks, previous durations and pressure histories, B's recent clicking and A's earlier count. The added predictor is the log of one plus the elapsed seconds since A's most recent mark. For the older comparison, read this same feature 30 s earlier.

| Forecast | Mean absolute error in seconds |
|---|---:|
| Previous B duration minus elapsed time | 63.189 |
| Histories of A and B | 45.935 |
| Histories plus older reading | 45.812 |
| Histories plus fresh reading | 45.771 |

A longer gap predicted a shorter wait in all seven fits. Absolute error fell on five dates. Savings ranged from −1.025 to +1.088 s. The two-sided sign-flip tail was 70/128. Leaving out March 2 and retraining gave −0.006 s. The [planned checks](../../experiments/return-time/results.txt) gave +0.129 s grouping linked dates, +0.166 s with stricter movement screens and +0.183 s removing 11 possible copies. Reading all A inputs five seconds earlier or later gave +0.001 and −0.021 s on the same decisions.

## Where the small gain came from

[Checks added after scoring](../../experiments/return-time/detail.txt) give two reasons for caution.

- The 530 decisions with no crossing in 15 minutes contributed +0.240 s to the overall saving. The 121 with a crossing contributed −0.076 s. The best of these history comparisons used B's features alone on the same A-selected rows, 43.934 s. Adding the gap increased that to 44.178 s.
- The 17 decisions with gaps of at least 30 s represent 15 distinct last marks on A. **In 12 of 15, A had already started its final climb by that mark.** For 14 of the 15 we could identify B's final climb. In every such case it began more than 120 s after the decision. One B climb was unclassified. This fixed grid asks a different question from the most favorable possible timing in T-5012. A gap could have been recognizable before the grid point.

The [source lists](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) can miss marks or mix animals and echoes. A drop in detections could accompany A's changing orientation. [Pressure](../../SOURCES.md#s06-depth-and-posture) and [estimated wear](../../SOURCES.md#s1821w-wear-estimates) cannot establish who clicked or what B heard. Shared prey, distance and clock drift remain uncertain. The small number of long gaps leaves room for a rare response.

The next discriminating measurement is a verified interruption audible at B while A continues level search. Compare it with uninterrupted trains during matched movements of both whales on new synchronized dates. This would separate a loss of sound from a companion already leaving.
