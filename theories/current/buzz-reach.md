# T-4291 · Does the end of a buzz reach the other whale in time for the forecast?

**Allowing for sound travel changed 91 of 721 cue labels but only six forecasts, all on one date.** Three changes helped and three hurt. The apparent improvement fell just short of a model using twice the delay. The test needed at least ten changed forecasts. It remains inconclusive.

2 January 2027 · @maximlafe with Codex · [#5822](https://github.com/DenisSergeevitch/whales2human/pull/5822) · [Plan before travel scores](https://github.com/maximlafe/whales2human/blob/8c8e079561b93649eb9a6a5653b1a191aa84be1c/experiments/buzz-reach/PLAN.md) · [Replay](../../experiments/buzz-reach/README.md) · [Listener guide](listener-summary.md)

## Two clocks for the same forecast

A buzz is a rapid series of clicks during a pursuit. [T-4291](buzz-wait.md) asked whether a recently completed buzz on tag A predicts a shorter wait for a new buzz on B. In [#4606](../failed/buzz-opportunity.md) the binary forecast lost to history alone. We keep its exact 30-second decisions and B outcomes. We ask when the **end** of the series could arrive. Earlier clicks may already have arrived.

At each decision, estimate separation using each tag's last complete minute, including depth, on [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) by Burslem, Miller and Isojunno and the Norwegian field teams. Shift A's ends by this distance divided by 1500 m/s. Was any shifted end in the last 30 seconds? Repeat the same calculation at each earlier moment used for comparison. An older end can now enter when a newer one has yet to arrive.

This is a retrospective timing check. The tracks can depend on later fixes, as discussed in [T-401](../failed/norway-pair-separation.md). The calculations approximate possible arrival at the listener by straight travel between stationary positions. They cannot establish who made the sounds, propagation conditions, echoes, whether B heard anything or whether a chase was already underway. Times assume online knowledge of the archived labels. These dates have been used repeatedly.

| Date | B starts / decisions | Issues with recent A end | Of these, none of those ends in time | Estimated delay | Flag changes | Forecast changes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 Jul 2017 | 24/208 | 26 | 10 | 3.96–15.49 s | 15 | 0 |
| 5 Jul 2017 | 45/208 | 55 | 54 | 26.98–34.52 s | 61 | 0 |
| 16 Sep 2019 | 134/305 | 99 | 9 | 2.35–3.96 s | 15 | 6 |
| Total | 203/721 | 180 | 73 | | 91 | 6 |

Of 725 eligible moments, four lacked complete follow-up on 5 July. No other moment was lost to missing positions. Three other deployments supplied no eligible moments. Both directions count under one deployment. See [the full screen](../../experiments/buzz-reach/results.txt).

## Why did so few probabilities change?

For each moment, look back 30 to 900 seconds on the same pair and direction. Compare moments of similar depths, dive phase, time spent clicking and time since B's last buzz. History gives the smoothed fraction with a B start. To adjust it, the rule must have seen both kinds of moments, with and without a recent arrival, and more risk with the cue after smoothing. In 721 decisions, **464** had a comparable past moment, **80** had both kinds, and only **17** used an arrival adjustment to history. On 5 July the last step never happened. The [independent count](../../experiments/buzz-reach/check.txt) shows each step and every changed prediction.

On 16 September, 3,060 seconds into 259b's minute record, the delay moved the cue out. B had no start. The probability fell from 1/2 to 3/7, helping. Thirty seconds later the cue moved in. B still had no start. The probability rose from 1/3 to 2/5, hurting. At three of the six changes the current flag stayed put while the composition of earlier comparisons changed.

| Input | Mean squared probability error, dates equally weighted |
| --- | ---: |
| History | 0.216222 |
| End as emitted | 0.216414 |
| Estimated arrival | 0.216048 |
| Twice the travel time | 0.216042 |
| Estimated arrival 120–150 s ago | 0.217251 |

Only 0.68% of the emission model's loss lay on the six decisions where timing changed the forecast. Dropping September leaves identical emission and arrival predictions. Dropping either July date leaves the double-delay control ahead. Using positions from one minute earlier leaves the same average errors. At speeds of 1400 and 1600 m/s the arrival errors are 0.216177 and 0.216010.

## Which conclusions survive uncertainty?

- **Clock scenarios, planned.** Rebuilding both directions for [204 relative offsets](../../experiments/buzz-window/plans/CLOCKS.md) on the September tags gave 77 scenarios with sufficient changes and zero passes. Arrival improved on emission in 107 scenarios, with gain from −0.001633 to +0.001061. Every shift leaves July alone so none can beat emission after September is omitted. These are scenarios. There is no inferred distribution for the clock.
- **Travel scenarios, planned.** Allow 1 km error and 120 s of motion at 10 m/s per tag, giving ±4.4 km in total with a floor at zero, plus speeds of 1400–1600 m/s. The flag can vary at 74 issues. For each forecast enumerate how many comparable past starts and nonstarts could carry the cue. Taking the best and worst error separately per forecast gives outer limits **0.214413 to 0.218310**. Consistent reuse of the same cues can narrow these limits. They straddle history and emission. In a further count, even under the shortest resulting delay, on 5 July **48 of 55** recent-end indicators precede every such arrival. This depends on the modeled tracks and clocks.
- **Added after scoring.** At the reported clocks and fixed positions, [checking every speed threshold](../../experiments/buzz-reach/speed.txt) and intervening range from 1400 to 1600 m/s gives five to eight changed predictions. Every one is in September. Even though a different speed for each decision could change two July predictions, no common speed in this interval changes either. Omitting the decision at 6,180 seconds on 259b from scoring alone cuts the gain over emission from +0.000366 to +0.000002. It was the only change from 1/3 to 2/3 with a start.

The next discriminating test needs synchronized detections of the same buzz at both animals and enough earlier comparable search moments to make the competing predictions differ across encounters. Count those opportunities before interpreting a small error difference. Nothing here rules out a listener response.
