# T-3145 · Which clicks could set a beat by the time of a response?

27 December 2026 · @raphaelorlev with OpenAI Codex · [#3817](https://github.com/DenisSergeevitch/whales2human/pull/3817) · [Plan before the new draws](https://github.com/raphaelorlev/whales2human/blob/be76eef90dd28412a32f261ca2a5e5f6a3b79ebe/experiments/clock-cutoff/plan.md) · [Reproduce](../../experiments/clock-cutoff/README.md)

**Limiting the fit to marks already available reduced the mean score by 16.4% for a planted 2.2 ms response to all neighbours.** Both methods still gave a score above the field estimate in all 128 draws. The loss in average score and the chance of getting a score as low as the field estimate answer different questions.

[The original test by @sergey-nechaev](../failed/heard-click.md) asked whether the next hunting click moved with a neighbour's rhythm. [An earlier calibration](../../experiments/heard-prefix/README.md) and [the clock comparison in #3811](https://github.com/DenisSergeevitch/whales2human/pull/3811) showed that the answer about sensitivity depends on how we time the artificial response. We focus on one choice inside the fitted clock.

* **K** fits the whole click train. It uses the last retained mark at or before the query and the median of up to seven previous fitted intervals.
* **P** applies exactly the same fitter to the marks available by the query. Both clocks expire after one period. Both still receive the recorder's assigned marks.

## Why the next click matters

In [two trains identical through 4.45 s](../../experiments/clock-cutoff/labels.md), a mark at 4.50 s makes K reject an earlier mark at 4.4. With the next mark at 4.61 s, K keeps it. The phase at 4.45 s changes from 1.8π to 0.2π. P gives 0.2π both times. This can reverse the sign of the simulated response.

Across 2,971 tracks from four Blake Escarpment deployments, K and P disagreed for **8.12% of 985,349 seconds** summed over tracks. K alone was active for 7.09%, P alone for 0.73%, and both gave different anchors or periods for 0.30% (tolerance 1 µs). Neither was active for 53.56%. The disagreement was 7.88% giving each of 145 dates equal weight. [Leaving out one deployment](../../experiments/clock-cutoff/availability.txt) gave 8.02% to 8.24%. These are potential query times. Real animals need not sample times uniformly.

The fitter needs four marks to start a run. Once it has them, it can label the earlier intervals. Of 69,820.80 seconds when only K was active, [69,681.90 seconds](../../experiments/clock-cutoff/startup.txt) (99.80%) fell before the fourth mark of the fitted run.

## How much of a known shift did the score recover?

We simulated changes in the next gap of B using the phase of A. A and B came from different dates on the same deployment. Each draw used the same donors and random numbers in both arms. The nominal 2.2 ms shift corresponds to 2.06 ms in the table. We left the original scoring, positions, travel calculation and eligibility rules in place. The score measures excess over 4,000 time shifts in ms². A smaller score here means weaker recovery of the planted effect.

All 128 planned draws (381200–381327) were complete. The [896 rows](../../experiments/clock-cutoff/survey.csv) include the smaller shifts and zero controls on the first 64 draws. Each recording contributes at most its original eligible count. For all neighbours this counts ordered pair-minutes. For nearest it counts distinct B-minutes. The intervals describe Monte Carlo variation across paired draws, conditional on these recordings and assumptions.

| Neighbours and shift | Mean capped score K → P (ms²) | Mean P−K and 95% interval (ms²) | P lower | Low scores K → P |
| --- | ---: | ---: | ---: | ---: |
| All, 2.2 ms | 1.8787 → 1.5705 | −0.3082 [−0.3312, −0.2851] | 126/128 | 0 → 0 |
| Nearest, 2.2 ms | 1.6074 → 1.3656 | −0.2418 [−0.2702, −0.2135] | 118/128 | 0 → 0 |
| All, 1.3 ms | 0.7516 → 0.6405 | −0.1111 [−0.1293, −0.0929] | 61/64 | 2 → 7 |
| Nearest, 1.7 ms | 1.0556 → 0.9230 | −0.1326 [−0.1646, −0.1006] | 52/64 | 4 → 4 |

**The primary comparison passed the [planned test for a material loss](../../experiments/clock-cutoff/plan.md#paired-simulation).** For all neighbours at 2.2 ms, the whole interval (mean ±1.96 standard errors) lies below −0.05 ms². Both checks below retained a negative mean. Two draws went the other way after capping. For seeds 381272 and 381325 the change was +0.0325 and +0.0687 ms². Before capping both changes were negative.

### Would different surviving rows or one large encounter explain it?

Changing the simulated gaps changes which rows can be scored. We re-scored both clocks using exactly the same recording, B, donor and minute keys in each draw. In a separate check we omitted the original encounter group containing 9 September 2018 after capping, without replacing its rows.

| At 2.2 ms | Mean rows K / P after caps | Mean shared rows | P−K before caps | P−K shared rows | P−K omitting encounter |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 10,613 / 10,614 | 10,288 | −0.3059 | −0.3059 | −0.3151 |
| Nearest | 6,065 / 6,066 | 5,835 | −0.2401 | −0.2351 | −0.2503 |

Each difference is in ms². Membership differed in every draw. Of all capped rows across draws, 41,624 were unique to K and 41,774 to P for all neighbours. The nearest comparison had 29,537 and 29,557. About 96.9% and 96.2% respectively were shared. Some recordings could not fill their original caps, leaving mean shortfalls near 367 of 10,981 and 424 of 6,489. Neither change of sample removed the mean loss. See [the full counts](../../experiments/clock-cutoff/summary.txt) and [how to display each difference](../../experiments/clock-cutoff/README.md).

### How often did a simulated score get as low as the field estimate?

A low score is ≤0.343 ms² for all neighbours or ≤0.303 ms² for nearest, rounded to six decimals. At 2.2 ms all four counts were 0/128, with no discordant pairs. Each has a one-sided 95% exact upper endpoint of 2.31% under its simulation assumptions. The four comparisons share draws.

At 1.3 ms both methods scored low twice and P alone five more times. Only K met #3811's descriptive rule of at most three in 64. At 1.7 ms three draws were low with both methods and one with each alone. Both missed the rule. These smaller shifts came from the initial expectations in #3811. With **zero shift** the mean scores were 0.1280 and 0.1560 ms², with 54/64 and 46/64 low scores respectively. That comparison uses the same unperturbed data for both clocks.

## A separate check at the two sizes selected for K

[Using #3811's own 64 draws](../../experiments/clock-cutoff/published.md), low counts went from 3 to 7 at 1.4 ms for all neighbours and from 3 to 4 at 1.8 ms for the nearest. A clock that just waited for the fourth mark and then used K gave 8 and 3. It reproduced most of the mean difference in each case. The nearest count changed by a single draw. Selection of those sizes for K makes this comparison descriptive. It gives no new response limit.

The two sets of draws are separate. We kept the original reader in the main panel. In the supplemental replay, a [difference in coordinate arithmetic](../../experiments/clock-cutoff/precision.md) affected one shifted comparison. Using the original researcher's precision reproduced all 1,024 published K values. In [eight matched draws](../../experiments/clock-cutoff/roundoff.txt) at 2.2 ms, changing precision altered neither counts nor low decisions. The mean P−K difference changed by −0.000008 ms² for all and +0.000013 ms² for nearest.

## What remains open

The question is whether the assigned marks represent the rhythm that actually reached a second animal. An animal may hear a click the recorder missed. A later click can also change the assignment of an earlier mark. P restricts only the fit that drives the simulated change. Track assignment, positions and the score still use later data. The [original null result](../failed/heard-click.md) and all real-pair estimates stand.

A useful next comparison would use synchronized recordings with independently timed arrivals at a second receiver. Derive the cue from the first stream only through each query. In the second stream, measure how often each clock supplies an anchor before the fourth arrival and its phase error when both do. Keep newly recorded encounters separate and score missing anchors as well as phase errors. That would test the assumed cue before using it to set a size limit. See [chance and power](chance-summary.md).

Reused [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) data from the University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI. [T-2986 tables](../../tools/whale-minutes.md) by @lemonleks use array methods by @abarsegov. [Exclusions, overlap and decision rules](../../experiments/clock-cutoff/plan.md) follow the earlier work. Different dates may include the same animals. No new recordings or biological replication.
