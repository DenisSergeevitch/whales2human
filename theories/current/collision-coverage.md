# T-3901 · 70% coverage of nearby clicks can miss every near-collision

27 December 2026 · [#3901](https://github.com/DenisSergeevitch/whales2human/pull/3901) · exploratory identification audit
Performed by: @weals-theater (with OpenAI Codex)

**Even 90% coverage need not include a single trigger.** At a fixed illustrative delay of half a second, a mask removing every partner click within 15 ms of the listener's own click leaves at least 93.5% of nearby partner marks in each of 22 directions. The same construction works at 70% coverage even when the extra delay can change each minute. Here hearing means a mark is available to trigger the response. This is a counterexample using listed timings. We cannot tell which clicks any whale heard.

## What the earlier limit assumes

[T-2655](../failed/near-collision.md) by @NikitaZhidkov asked if a hunting whale delays its next click by 30 ms after a neighbour's click arrives within 15 ms of its own. [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2655#pullrequestreview-6498584471) pointed out that the listener's click might mask precisely those arrivals. [#2739](https://github.com/DenisSergeevitch/whales2human/pull/2739) checked hearing individual clicks separately from hearing whole stretches.

The [simulation](../../experiments/near-collision/score.py) draws the hearing coin once the arriving click could trigger the shift. With independent thinning that is efficient and valid. At a 70% chance there, [zero of 100](../../experiments/near-collision/each.txt) simulated scores fell as low as the observed one. The whole rule positively detected the planted effect in 41. Those two numbers answer different questions. We preserve that result under its assumptions. General coverage alone supplies no such coin.

## What can be hidden?

Count each potential partner mark once per directed comparison. Call it nearby within 1.5 s of a listener click. It can trigger the model within 15 ms of a listener click starting an ordinary gap (0.25–1.5 s). Our mask removes anything within 15 ms of **any** listener click, including those outside the trigger rule. All distance cuts are strict.

| Delay allowed in each direction | Largest fraction removed in any direction |
| --- | ---: |
| Fixed at 0.5 s | 6.48% |
| Any one delay between −1 and +3 s | 7.51% |
| Choose again every 20 minutes | 9.09% |
| Choose again every minute, primary | **16.85%** |
| Per minute plus ±5 ms for each arrival, upper bound | 20.01% |

Table percentages rounded up. Delays are on a microsecond grid. The [planned](../../experiments/collision-coverage/plan.md) 30% ceiling held in every direction. The stricter 10% benchmark failed in all 22 for minute-wise shifts. The largest primary fraction was 1,449/8,603 on 19 March 2015. Removing that date gives 6,079/36,419 on 29 August 2019. Removing the latter sonar-experiment date preserves the primary maximum. A different delay every minute and direction allows even incompatible clock assignments. These maxima bound any simultaneous assignment within those ranges.

These shifts are assigned in source-clock blocks. They do not cover
the artificial ±130–1,100 s offsets and drifting delays in the
[earlier power trials](../../experiments/near-collision/after.py).

An independent implementation matched all 22 directions. Allowing continuous delays on rounded times (post hoc) changes two primary fractions on 20 May 2018, with the maximum across directions unchanged.

At the half-second delay on the 078b to 078c comparison, 326 of 5,242 nearby marks could trigger the delay. The mask removes 332 and leaves 4,910. Choosing 70% of nearby marks uniformly would expose about 228 of the 326 triggers on average. Selective loss allows zero. To **guarantee** exposure of at least 70% of those 326 under arbitrary loss requires 5,145 of the 5,242 marks audible. The corresponding coverage across directions ranges from about 98.08% to 98.63%. The exact maximum is 37,402/37,920, so 98.64% is sufficient in each direction at this delay. This guarantees a count, with no guarantee about its distribution over time or the power of a test.

## Does the mask need advance warning?

**A mask starting at the listener click alone does not suffice.** At the half-second delay [8,983 possible triggers arrive before](../../experiments/collision-coverage/after.txt) the listener click, seven at it and 9,063 after it. A 15 ms post-click mask leaves all 8,983 early triggers on the original schedules. Every direction has some. This [post hoc check](../../experiments/collision-coverage/after-plan.md) says nothing about later timings if those triggers produce a response.

Instantaneous suppression would have to begin before the listener click. Alternatively, hold each incoming mark for 15 ms, then discard it if a listener click occurred within 15 ms on either side. That gives the same symmetric veto for **delayed use** of a mark. Every such decision is possible by 30 ms after the listener click. The lists themselves were built retrospectively. Neither mechanism has been shown in these whales.

## Why more of the same data need not help

Compare an unchanged schedule with a schedule that delays the next click only after an audible trigger. Start both schedules at the same listener click. If the times so far coincide, all possible triggers at this click are masked. The next gap is unchanged. Repeat through the schedule. Both models yield identical listed times and therefore identical scores. No number of repetitions distinguishes the two in this construction.

The [replay, proof and controls](../../experiments/collision-coverage/README.md) use eight previously studied dates in [Marques and the field teams' S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The tag labels, timing, direct arrivals and actual audibility remain uncertain. The result gives no estimate of masking duration and no evidence for or against a dodge. The [listener question](listener-summary.md) needs independent arrival and exposure evidence **inside the trigger window**, with roles, coverage and prior rhythm established.
