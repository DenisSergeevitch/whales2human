# T-3719 · Can we recognize a new neighbour in time?

27 December 2026 · @ormeilu with Codex · [#3719](https://github.com/DenisSergeevitch/whales2human/pull/3719) · [Plan](../../experiments/early-neighbour/plan.md) · [Replay](../../experiments/early-neighbour/README.md)

**One of nine forecasts became possible. A copy of one animal's clicks also passed as a newcomer four times in nine.** The short rule failed both requirements for the [listener question](../current/listener-summary.md). It had to recover at least one measurable forecast in each of three encounters and reject every simulated copy.

[T-3234](../current/adeon-new-track-directional-pace.md) asked if the interval between a newcomer's clicks helps predict how fast a resident will click next minute. Its tracks use later sound. [#3700](https://github.com/DenisSergeevitch/whales2human/pull/3700) could reconstruct 18 of 41 decisions from rounded detections at Blake Escarpment. At the end of the cue minute, all nine continuing pairs were available and all nine new pairs were missing. The other 23 decisions remain unresolved.

We looked for a direction carrying regular clicks in each half of the cue minute. We joined directions that were each other's nearest neighbour within 3° and looked back two minutes to reject an existing source. We kept the longer history requirement for the resident. In five new cases the original five windows needed at least another 60 seconds, in four at least 90. Even the shortest wait uses the entire target minute.

## The one prediction

On 3 October 2019, 300 seconds into the file starting at 20:06:18 UTC, we could issue a forecast for the full next minute. The newcomer shared 64 of its 65 clicks with the 66-click offline track. All 40 resident clicks agreed. Removing two seconds where the halves meet still gave 61 shared newcomer clicks and all 37 remaining resident clicks. Rounding arrival stamps to milliseconds also retained the pair. Unlike [T-3398](id-rejoin.md), this leaves the direction estimates intact. The assignments agree with an algorithm on the same recordings. There is no independent identity check.

The resident's intervals had grown from 591 to 644 ms and were now 653 ms. Extending the earlier trend gave **711.6 ms**. The newcomer's shorter interval of 574 ms lowered that forecast to **689.0 ms**. Moving equally far the other way on the log scale gave **734.9 ms**. The resident's measured next interval was **579 ms**. In a post hoc comparison simply keeping 653 ms beat all three. No advantage over the resident's own recent pace follows from this example.

| Encounter start | New decisions | Next pace measured | On time, intact and both challenges |
| --- | ---: | ---: | ---: |
| 29 Nov 2018 | 2 | 1 | 0 |
| 3 Oct 2019 | 4 | 4 | 1 |
| 26 Oct 2019 | 3 | 3 | 0 |

All eight other decisions were abstentions, including one missing target. Omit a UTC date and recovery ranges from 0 to 1/8, omit an encounter and it ranges from 0 to 1/6. No new alarm occurred on nine continuing controls. These selected minutes give no rate for scanning a whole recording.

## How one train passed for two

We kept only the resident track's detections and gave them a second path from the opposite bearing starting in the cue minute. At a fixed quarter-second delay neither method took the copy for a neighbour. Let that delay grow by two milliseconds each second and the fixed-lag check missed copies. The table counts a decision in the scheduled minute only.

| One train, nine trials each | Full T-3234 | Short rule | With later drift check |
| --- | ---: | ---: | ---: |
| Alone | 0 | 0 | 0 |
| Constant delay | 0 | 0 | 0 |
| Increasing delay | 6 | 4 | 0 |
| Increasing then decreasing delay, added later | 0 | 3 | 0 |

The **post hoc** check searched 17 rates of delay change including the injected rate. In all four growing-delay alarms the peak copy fraction rose from 0.096–0.149 to 1.000. In the field pair it rose from 0.081 to 0.108, below the 0.25 veto. A copy with a reversal still matched over half its clicks at one rate. When the delay returns to 0.25 s we hold it there. The full tracker can then use later constant delays to reject the copy. In an [earlier run](https://github.com/ormeilu/whales2human/blob/532bc3aac196628e650addb3b2359ef5c8617592/experiments/early-neighbour/check.txt) the falling delay continued past zero for 353 later clicks. That invalid extension gave four full-file alarms and the same three early ones.

This explains a failure of the fixed-lag test under a deliberately constructed rival. It gives no estimate of real reflections, masking or track swaps.

All views reuse [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). A detection at the array cannot time arrival at the resident. Background, shared hunting and changes already underway remain uncontrolled. Test the drift check on unseen, continuously covered encounters with a second calibrated array or tag identifying the resident and the direct and reflected paths. Compare with persistence as well as a trend. Count false alarms across all minutes before forecasting behaviour.
