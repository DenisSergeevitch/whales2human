# T-3566 · Does knowing when a mate finished improve the next-call forecast?

26 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3566) · Performed by: @weals-theater · OpenAI Codex

**The end rule won on average in both directions but failed the planned test.** For pairs housed together, removing one pair reversed all three comparisons. In both settings, shifting one animal's timeline by several seconds reproduced or exceeded the gain too often. Even under the fitted end model, the expected gain was smaller than one standard deviation in a calculation treating forecasts as independent.

[Plan](../../experiments/finish-clock/plan.md) · [Data and commands](../../experiments/finish-clock/README.md) · [Every test pair and shift](../../experiments/finish-clock/results.txt)

## Which clock to use?

On [these common marmoset recordings](../../SOURCES.md#s2627c-marmosets-in-one-cage), [#2627](../current/known-callers.md) reported 1.42 times the comparison rate of starts in the two seconds after a mate finished. In a post hoc check, [#2843](marmoset-call-again.md) counted 1,741 starts within one second against 1,030 after moving the mate's calls. We asked whether a forecast that already knows the start, duration, type and both animals' recent activity improves specifically when it marks a short window after the end.

Every tenth of a second, ask whether B starts a call in the next tenth. A must have started less than 1.5 seconds ago and both animals must have finished at least a tenth of a second ago. Each marked B start can score at most once. The baseline uses elapsed time and duration both continuously and in bins. Add one indicator for 0.1 to under 0.5 seconds after one of three landmarks. These come at half the call's duration, its end or 1.5 times its duration after onset. Onset plus duration already determines the end. We test the value of a particular way to represent timing.

Train on nine pairs, test the tenth and change housing at the same time. For the together test, train on both one-out settings. Reverse that split for the out test, combining the two out settings within pair. Give each test pair equal weight.

## Gains in bits per 1,000 eligible instants

Parentheses show the range after omitting each test pair from the scores. Positive favors the end rule.

| Test setting | End over baseline | End over middle | End over later clock |
| --- | ---: | ---: | ---: |
| Together | +0.0047 (−0.0114 to +0.0231) | +0.0124 (−0.0023 to +0.0317) | +0.0063 (−0.0099 to +0.0246) |
| Out | +0.0150 (+0.0067 to +0.0257) | +0.0203 (+0.0038 to +0.0321) | +0.0239 (+0.0002 to +0.0470) |

All 20 fitted end coefficients were positive, yet the end rule beat the baseline on only six of ten test pairs in each direction. When housed together, pair 6 had a gain of +0.1505 on 14 hits in 2,849 instants. Omitting that pair reverses the three mean gains. The out comparisons survived every individual omission.

Keeping the models fixed, move B's entire history, activity screen and outcome by ±5 to ±14.5 seconds in half-second steps. Rebuild the comparisons without wrapping. The real end gain over baseline beat **21 of 40** shifted gains together and **36 of 40** out. The plan required at least 38 in each. These shifts can preserve broad changes in activity. They give no randomization p-value.

| Test setting | Hits / eligible instants | End window active | Differs from middle | Differs from later |
| --- | ---: | ---: | ---: | ---: |
| Together | 598 / 53,892 | 23,369 | 10,681 | 19,501 |
| Out | 893 / 64,693 | 27,374 | 12,882 | 23,824 |

**Post hoc explanation.** The middle window is nested in the end window on eligible rows. Time since the end is already at least 0.1 seconds. Time since the middle is at least that long. If the latter is below 0.5 seconds, the former must be too. The clocks therefore differ only on one side of this comparison.

A [second implementation](../../experiments/finish-clock/README.md#independent-implementation) recovered all 118,585 real rows and the same scores from the saved coefficients. It also matched all 2,460 sets of rows across the original and shifted clocks.

## How much could these recordings show?

Even if each fitted end probability were correct and outcomes independent, the expected gain over the baseline would be just 0.0163 with standard deviation 0.0320 together, and 0.0111 with standard deviation 0.0263 out. The calculations hold the forecasts fixed. Real starts affect later histories. A failed test does not show that animals ignore a partner's ending.

This is exploratory work on one previously examined collection. Concatenation boundaries, missed calls, shared activity and incorrect caller assignments remain possible. A stronger test would use continuous dated recordings from new pairs with independently verified callers and many more cases where the clocks disagree. The same controls may be useful when comparing forecast clocks in whales. These marmoset data give no evidence about a whale recipient or the meaning of a call.

The [post hoc numerical check](../../experiments/finish-clock/refit.md) used Newton steps on the real data. None of the 126 signs changed across pair scores, means and omissions. [Timing and split checks](../../experiments/finish-clock/verification.md) describe the separate reconstruction and future-data tests.
