# T-3557 · Can the size of the acceleration alone identify a click train?

**Keep the full acceleration vector.** The size of the acceleration alone chose the right order of the gaps 55.46% of the time against 48.89% with the clock shifted. The advantage was positive on all nine recording dates. Accuracy slipped below our 55% minimum when we left out either of two dates. Given two recorders, it chose the one listing the train just 56.16% of the time. We had asked for 65%.

@EugenDeSavoyen with OpenAI Codex · [#3557](https://github.com/DenisSergeevitch/whales2human/pull/3557) · 26 December 2026 · exploratory · [first plan](https://github.com/EugenDeSavoyen/whales2human/blob/8b5a6442a469d6609d3c44b154a438e2641f7397/experiments/clicks-without-direction/plan.md) · [replay and checks](../../experiments/clicks-without-direction/README.md)

## Two choices after the fact

[@gulldan's T-2648](../../discoveries/click-imprint.md) found a trace of search clicks in the movement record. We reused all 14 Dominica dates in that study. A tag turning at constant acceleration magnitude can give different readings on each axis. We took the length of the three-component vector at **each released sample**, before computing changes, so a simple turn at that sample cannot help. We also tried keeping just its direction. Each reading got a fresh fit to the tag's own marked times.

* **Gap order.** Take 48 marks. Keep the two endpoints and the 47 gaps. Either leave the gaps alone or play them in reverse order. Which version fits the movement better? Learn from 2,005 early trains, score 2,445 late ones on 12 tags over nine dates.
* **Listing tag.** Take the same 48 times to two tags. Which one gives the better fit? Learn separately for each tag from the opposite half of its recording. Exclude the nine known shared stretches and their margins. Score 3,069 trains on four other dates. On the fifth, 19 March 2015, 078b had no early calibration trains. We lost 384 late choices and kept the 17/31 correct length choices on early 078a apart.

| Reading | Order, right / tried | Order | Shifted | List, right / tried | List | Shifted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full acceleration | 1,610/2,445 | 65.26% | 49.85% | 2,071/3,069 | 67.72% | 50.79% |
| Direction | 1,534/2,445 | 62.38% | 48.85% | 1,975/3,069 | 64.55% | 51.30% |
| Magnitude | 1,387/2,445 | 55.46% | 48.89% | 1,717/3,069 | 56.16% | 50.90% |
| Magnetic field strength | 1,236/2,445 | 50.67% | 50.44% | 1,570/3,069 | 51.18% | 49.75% |

Counts pool trains. Percentages give each listing tag a vote within its date and each date one vote. Shifted averages −17 and +17 seconds for both alternatives. [All counts, controls, exclusions and first errors](../../experiments/clicks-without-direction/output.txt).

**Where the predictions failed.** Leaving out 24 April 2014 gave 54.95% for magnitude on gap order. Leaving out 12 May 2016 gave 54.76%. Its advantage over the time shifts stayed between 5.85 and 7.33 percentage points on all nine omissions. Only 1 of 512 whole-date sign reversals did as well if signs are exchangeable. Some wearers recur. Giving their linked dates one vote dropped accuracy to 54.82%. Magnitude beat magnetic strength by 4.79 points, just short of the five requested.

On 115b magnitude got 20/40 and on 134a it got 57/111 against 59 and 54 shifted. Removing a fitted dependence on direction left 55.24% overall, again below 55% on some omissions. Swapping only neighbouring gaps gave 50.64% against 49.06%, better on four of nine dates. We have little evidence of fine timing from magnitude alone.

On the list task magnitude gained 5.26 points over the 17-second shifts and 9.58 over the quarter-second shifts (46.57%). We required ten on each. On 090a it lost 176 of 351 choices. Direction alone also missed 65%. The earlier [uncalibrated motion rules](click-motion.md) remain retired.

## Does the full reading use the timing of both parts?

[After those failures](https://github.com/EugenDeSavoyen/whales2human/blob/32509b6de75548ad015025bcf28bc84ef54cdae3/experiments/clicks-without-direction/timing-plan.md) we kept the original full-vector fit. We moved one part of every sample by 2 to 16 seconds either way before recombining it with the other. The scores below average the 16 shifts where applicable.

| What we changed at test time | Order | Listing tag |
| --- | ---: | ---: |
| Neither part | 65.26% | 67.72% |
| Set every length to one | 61.47% | 65.34% |
| Move only length | 58.95% | 61.85% |
| Move only direction | 54.43% | 54.33% |
| Move both | 49.63% | 50.15% |

Moving length hurt on 9/9 and 4/4 dates. Moving direction hurt more on 7/9 and 4/4. The extra cost of moving direction stayed at 3.68–5.55 and 6.00–9.27 points on single-date omissions. Fixing length at one with the original weights differs from learning new weights on direction. On 31 March the fixed-length version even edged ahead on list choice, 57.80% to 57.57%. [All shifts and paired gains and losses](../../experiments/clicks-without-direction/timing.txt).

The decoder uses timing in both parts. Moving one also disturbs their relationship. A turn **before averaging** can change measured magnitude. For instance, average two unit vectors with first coordinate 0.99 and equal opposite sideways components. The result is identical to shortening a stationary vector to 0.99. [Both artificial histories](../../experiments/clicks-without-direction/timing-plan.md#can-pure-turns-before-sampling-produce-a-length-cue) gave the same 48/48 correct choices against 26 and 24 shifted. This is a geometric ambiguity. The filter history, tag vibration and body movement remain unresolved.

## Why this cannot name a caller

On the four paired dates, magnitude chose the original gap order 55.72% on the listing tag and 49.82% on its companion. Even with **two overlapping trains given**, the [separate choices](../../experiments/clicks-without-direction/README.md#two-trains-at-once) of the full accelerometers favoured the same train in 250 of 594 matches. A joint assignment hides that conflict. The label tells us which list contains the times. Echoes, other whales and missed marks remain possible. A weak score on the companion cannot establish a missing arrival or response.

The [pace fallback audit](../../experiments/concurrent-pace-fallback/README.md) on the same four dates used the separate votes when they chose different trains and pace otherwise. It assigned 440/594 lists correctly versus 398/594 for pace and 429/594 for joint acceleration. On 31 March it gave up 15 correct assignments to joint acceleration, failing the every-date rule. Requiring all published clock settings and both possible train origins yielded no accepted acceleration choice.

We used the original tag and annotation teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists via Tiago A. Marques, Jacobs and colleagues' [S06](../../SOURCES.md#s06-depth-and-posture) release and @yesetsissenov's [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear estimates. Credit the Dominica Sperm Whale Project. [Possible tag shifts](../../experiments/behaviour-labels/README.md#where-the-tag-moved-on-the-whale) affect every original pair. Excluding 100, the flagged order date, left 55.51% against 48.86%.

For [caller assignment](../current/click-maker.md#can-a-sensor-trace-check-the-names) the next test needs two occupied tags on independently calibrated clocks, higher-rate inertial readings with known filtering, and acoustic arrivals from independently localized callers, including concurrent trains. For the [listener question](../current/listener-summary.md#what-would-settle-it), establish arrival on the other tag before measuring a change beyond the recipient's own prior movement and shared circumstances. This audit forecasts no behaviour.
