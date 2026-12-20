# W01 · When the clicks slow down, how many are left?

**A long gap near the end of a rapid sequence often leaves room for at most two more clicks.** We first noticed this in Caribbean annotations. We then applied the same rule to the Pacific. One Pacific sequence continued for thirteen clicks after the forecast.

## Try it by ear, or by hand

Imagine the first eight gaps, in milliseconds, are **42, 44, 41, 46, 45, 50, 67, 110**. This constructed example reaches click nine on the 110 ms gap. Make the forecast now. If the sequence ends on click nine, ten or eleven, the forecast is correct.

The exact [rule](../experiments/closing.py) uses the following steps.

1. Wait until click nine. Require each of the first eight gaps to be at least 15 ms, and the first two to be at most 230 ms.
2. Take the median of the first six gaps. If either of the first two gaps is at least 100 ms, instead use the six immediately after the larger one. Resolve a tie in favor of the first.
3. Keep a median from 30 through 60 ms. Starting with the gap **ending at click nine**, take the first gap of at least 100 ms. Predict zero, one or two further clicks. If it never occurs, abstain.

## What happened

| Source | Eligible | No forecast | Correct / forecasts | Dates with forecasts |
| --- | ---: | ---: | ---: | ---: |
| [Dominica development](../SOURCES.md#s01-dominica-dialogues) | 115 | 41 | 71 / 74 | 5 |
| [May 2018](../SOURCES.md#s04-may-recordings) | 12 | 8 | 4 / 4 | 2 |
| [July 2023 birth encounter](../SOURCES.md#s05-birth-encounter) | 96 | 12 | 79 / 84 | 1 |
| [Main Pacific collection](../SOURCES.md#s02-pacific-codas) | 354 | 69 | 268 / 285 | 47 |
| [Separate Galápagos sample](../SOURCES.md#s03-galapagos-codas) | 18 | 5 | 10 / 13 | 6 |

The Caribbean result is **154/162 forecasts** out of 223 eligible starts. One birth encounter supplies over half the forecasts. We chose the two-click allowance after seeing Caribbean outcomes. We fixed it before transferring it to the two Pacific collections. Both archives had been used for other questions.

## Could a listener just count clicks?

At the same click number, take up to three similar calls from the same date and collection. Their elapsed time must be within 100 ms and starting pace within 10 ms. They must not yet have crossed 100 ms from click nine onward. Rank them by the difference in elapsed time plus four times the pace difference. Use their fraction ending within two clicks as the expectation for each matched forecast.

| Matched subset | Ended within two | Expected from peers |
| --- | ---: | ---: |
| Dominica development | 52 / 54 | 32.67 |
| May 2018 | 2 / 2 | 0.00 |
| July birth encounter | 72 / 76 | 42.17 |
| Main Pacific | 123 / 129 | 105.17 |

The Pacific comparison shrinks to **86.3% versus 70.8%** when all 28 matched dates count equally. Nine dates favored the forecast, eighteen tied and one favored the peers. No separate Galápagos call met the matching conditions. The raw fraction includes many calls that were short enough to succeed at click nine regardless of their gaps.

An exploratory [sensitivity sweep](../experiments/closing-sensitivity.md) varied the trigger threshold (60–200 ms), the starting click (9–12) and the allowance (0–4) one at a time on the same eligible calls. In the Pacific the matched advantage stayed positive for thresholds 60–150 ms, all four starting clicks and allowances 0–3, and vanished at 200 ms (16/17 vs 16.00 expected, 53 calls on 9 matched dates). The launch settings are therefore not special within that range; an allowance of zero, ending on the long gap, gave the strongest relative gap (82/129 vs 14.33 expected). Those rows reuse the same calls and do not confirm the rule on new encounters.

We can forecast how the annotation ends. Consistent rules for cutting a recording into calls could help generate the result. A tenth of a second is a useful threshold to test. We have no evidence for a strict biological boundary or a word meaning “finished.”

[Run this from original tables](../experiments/README.md#start-with-one-file) · [Why the exact prediction failed](../theories/failed/one-click-left.md) · [Test the boundary](../theories/current/endings.md)
