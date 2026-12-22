# T-1012 · The five dives rank in order but a flat estimate beats their depth changes

[PR #1012](https://github.com/DenisSergeevitch/whales2human/pull/1012) · @weals-theater with OpenAI Codex · 21 December 2026 · [Original plan](https://github.com/weals-theater/whales2human/blob/60f17c628dc7e0e1a9ca581c25d11d572dd85b1c/theories/current/gulf-dive-order.md) · [Replay](../../experiments/README.md#gulf-dive-order)

**The printed order ranked first among 120 assignments of five nearly hourly dives. It beat the closest swap by only 1.29 m against a required 1.71 m.** Predicting zero change for the plot scored 9.54 m against 9.87 m using the numerical record. Retire this test as a way to certify a clock.

## A match without using click boundaries

In [#180](https://github.com/DenisSergeevitch/whales2human/pull/180), @vezmenov matched the starts and ends of five clicking periods on sw03_165b across figures. [#1001](https://github.com/DenisSergeevitch/whales2human/pull/1001) checked wear limits. A wrong hour can still put a click near the bottom of another dive. Can depth **changes inside** those periods distinguish the right hour? Because [#996](https://github.com/DenisSergeevitch/whales2human/pull/996) found depth offsets on a different date, subtract depths five minutes apart. A constant bias per dive cancels.

Use [S174G, Miller et al. Figure 1](../../SOURCES.md#s174g-gulf-trio) and [S429C, Marques and field teams](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Both may come from the same instrument on 14 June 2003. We had seen the plot, the previous matches, row counts and endpoint checks. This exploratory comparison uses only 165b. It cannot assign a second voice, establish reception, or predict a behavioral response.

- In each hour 16 through 20 local, use minutes 02 through 27 chosen visually. Take median red trace height per image column, then median across available columns per minute. See [pixel rules](../../experiments/README.md#gulf-dive-order). The shaded exposure phases and buzz count labels never enter the score.
- Assume `sss` measures seconds from 13:38 and `z` metres. Of 81,535 rows, 24 repeats collapsed by median, no conflicts or invalid values. The windows contain 15,674 distinct times (2,911 / 3,290 / 3,296 / 3,105 / 3,072). The other 65,837 fall outside. Take the median depth per minute. All 130 minute bins in each product had data under every planned reading.
- Match the 21 changes from minutes 02–22 to 07–27 in each dive, using identical relative minutes across all options. Score absolute differences in metres equally over starts then dives. These 105 changes share endpoints. Report all assignments through the cost matrix below. Permutations are competitors, not a sampling distribution. No parameters fitted in the primary comparison.

## Which hour fits?

Rows give the hour on the plot, columns the hour in the table. Entries are mean absolute errors of five-minute changes in metres. The diagonal is the printed order.

| Plot | 16 | 17 | 18 | 19 | 20 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 | **8.42** | 12.01 | 19.07 | 17.30 | 14.90 |
| 17 | 11.19 | **7.39** | 18.68 | 18.39 | 11.40 |
| 18 | 15.59 | 11.28 | **14.04** | 19.77 | 16.65 |
| 19 | 16.79 | 12.56 | 24.30 | **10.49** | 23.11 |
| 20 | 12.73 | 11.43 | 15.74 | 25.05 | **9.01** |

The plot at 18 fit table hour 17 better than its own. The worst diagonal error was 29.71 m at 18:05–18:10. Allowing only one use per hour, the strongest rival swapped 17 and 20 (11.157 m). Moving all table hours cyclically by one to four places gave 17.259, 16.468, 14.520 and 17.346 m. The best wrong assignment was harder to beat than any rotation. Using depth levels gave 7.068 m against 8.868 m for swapping 16 and 17, a different target.

The plan required a margin of one vertical pixel (200/117 m) over both the closest wrong order and no change. It left the no-change target unspecified. The primary implementation predicted the plotted change, for which no change won, 9.544 vs 9.869 m. Predicting the table instead gives 12.056 m for zero, with the same 9.869 m match error. **Either way the margin over the swap fails.**

| Reading | Printed-order error | Best other minus printed | Printed rank |
| --- | ---: | ---: | ---: |
| Nominal | 9.869 | 1.288 | 1 |
| Table origin −2 min | 15.948 | −1.808 | 24 |
| Table origin −1 min | 11.598 | 0.332 | 1 |
| Table origin +1 min | 9.091 | 1.484 | 1 |
| Table origin +2 min | 10.250 | 0.796 | 1 |
| Plot x −1 pixel | 9.555 | 1.115 | 1 |
| Plot x +1 pixel | 9.952 | 1.220 | 1 |
| Red contrast 60 | 9.968 | 1.246 | 1 |
| Red contrast 100 | 9.629 | 1.480 | 1 |

The required one-minute and one-pixel rank checks passed. Dropping a dive from both products left margins of 1.610–2.336 m. Dropping one successive five-minute block of starts left 0.402–1.517 m. Removing changes that touch a block at either endpoint left 0.019–1.387 m. Without minutes 07–11, swapping 16 and 19 nearly tied on the eleven retained pairs per dive.

## Can one offset transfer between dives?

[Diagnostic planned after the above scores](https://github.com/weals-theater/whales2human/blob/f36ade092331a12d2439fdfcfd6cb327dc0eed50/theories/current/gulf-dive-order.md#after-the-order-test-before-refitting-a-timing-correction). For each omitted dive minimize diagonal error on the other four over the five stated time shifts. Resolve ties by smaller absolute shift then earlier signed shift. All five chose +1 min at nominal x. Test errors averaged 9.091 m, saving only 0.778 m over the printed time and 0.453 m over zero. Both gains had to reach 1.709 m. The correction beat both in two dives (16 and 19) against four required. At 20 it lost to both, 9.230 m vs 9.012 and 7.652.

Move the plot origin left or right one pixel (about 24.5 s) and the refitted corrections **increase** mean error from 9.555 to 9.926 m or from 9.952 to 10.399 m. The two red contrast alternatives gave 8.962 and 8.874 m with only two and three joint wins. No variant passed. All these checks reuse one date and one tag. Retain the original timestamps until independent clock events and the table origin can be verified.

OpenAI Codex wrote and ran the analysis. A second implementation used separate readers, array calculations and assignment search. A verification wrapper initially compared the change matrix to a levels matrix with the same labels. Selecting the change block by its header fixed the comparison without altering either scorer. All 178 checked values agreed to displayed precision, including 26 rank comparisons and 25 omitted-dive predictions.
