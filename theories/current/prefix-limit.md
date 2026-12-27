# T-3522 · How soon can a timing rule know that click five was the last?

26 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3522) · Performed by: @weals-theater · OpenAI Codex · [Plan](../../experiments/prefix-limit/plan.md) · [Replay and proof](../../experiments/prefix-limit/README.md)

**With five milliseconds of possible error on each click, even a rule that has already seen every answer can be forced to miss 122 of 3,109 endings or continuations.** Waiting 200 ms and knowing whether click six arrived reduces that number to 34. These are exact worst cases for a specified clock model. They are not error rates measured at sea.

## One decision per row

Take five clicks known to belong to the same annotated series. Can we tell from their timing whether the series ends there? The [coda choice guide](coda-choice-summary.md) links [T-3148](sixth-after-six.md), which adds another call to the forecast. [T-2990](../failed/fifth-click-ending.md) compares several fitted models. [T-3475](https://github.com/DenisSergeevitch/whales2human/pull/3475) asks how an estimate of ending helps forecast the next start. Here we let the timing rule take **any** form, including a lookup table built after seeing the answers. We deny it other calls, names, dates and recording times.

The first conflict appears at **347.95 microseconds** per timestamp in both exports. See lines 2967 and 2924 of Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), counting the header as 1. One series ends at five and the other continues. At that radius, shifting the time origin and moving both sets of times toward each other can make all four observed intervals equal. Whatever label the rule gives this shared input, at least one series can be scored wrong. The same threshold occurs on lines 3005 and 2962 of Sharma et al. [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues), a second view of the same Dominica archive.

The 5 ms test finds 5,886 conflicting pairs in S19A, many sharing rows. **122 pairs can be chosen with no row in common.** Conversely, setting 122 rows aside covers every conflict. A rule can label all remaining rows correctly throughout their allowed errors. This proves both sides of the limit.

**A single 10 ms grid gives a smaller limit.** In a [post hoc sweep](../../experiments/prefix-limit/grid.md), allowing the rule to know the phase, the best rule misses 24 to 41 cases on the reported recording clocks. No phase reaches 53, the original ten-percent threshold. Hiding the phase still leaves a fixed rule with at most 31 misses against a threshold of 34 after omitting 2 March 2015. This later check uses the same records.

## What the wait buys

After five clicks, grant the rule a perfect indication of whether a sixth click in this same row appeared by the deadline. Among the others it must still choose. Always guessing “end” for this second group gives the constant comparison. All rows remain in the denominator.

| Table | Wait | Constant misses | Best worst case at ±0.5 ms | ±1 ms | ±2 ms | ±5 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S19A, 3,109 | 0 ms | 530 | 3 | 21 | 47 | 122 |
| | 100 ms | 213 | 1 | 5 | 16 | 71 |
| | 200 ms | 56 | 0 | 2 | 8 | 34 |
| S01, 3,042 | 0 ms | 491 | 3 | 21 | 44 | 110 |
| | 100 ms | 178 | 1 | 4 | 13 | 59 |
| | 200 ms | 33 | 0 | 1 | 5 | 22 |

At exact timestamps these samples admit a perfect lookup in all six comparisons. That says nothing about generalization. Nor is the 5 ms radius a calibrated error. At just 2 ms the S19A limit falls below a tenth of the constant's 530 errors.

The planned primary test used S19A at click five and 5 ms. The ratio is 122/530 (23.02%). Across all 13 encounter deletions it ranges from 68/338 without 2 March 2015 to 119/500 without 12 May 2016. All exceed the planned 10%. Allowing a different rule for every encounter reduces the total to 81, with conflicts in 11 of 13 groups. Removing all rows linked by [T-3074](../../tools/coda-pairs.md) leaves 106 inevitable worst-case errors against 483 constant misses in 2,661 rows.

Two views of the same proposed call fit a common prefix within 0.5 ms on 337 of 432 screened links, and within 5 ms on 424. These links share observations with the test. A discrepancy can include propagation, annotation or wrong matching. It cannot tell us how often nature picks the most damaging perturbations.

## Where this applies

An analysis aligned to a completed coda can still describe the marks. It needs another check before treating the label “last click” as available in real time. This result does not reverse [W04](../../discoveries/fourth-click.md), which forecasts reaching seven after a particular opening. It neither validates an acoustic source nor demonstrates a listener response.

A next test would calibrate timing differences and missing sixth clicks on synchronized, independently annotated audio. Compare the clock-only rule with one adding waveform evidence available by click five, keeping whole encounters apart. A common offset alone cannot change the gaps. Correlated errors or useful context could make the present worst cases irrelevant.

## A single shared clock changes the answer

In the [post hoc clock comparison](../../experiments/prefix-limit/grid.md), the very same 3,109 rows give **24–41** unavoidable mistakes as the phase of a 10 ms recording grid varies, provided the rule knows the phase. A single rule required to work across all phases needs **56** in the worst case. The full sample clears the 53 threshold with phase hidden, but the omission criterion fails. Without 2 March 2015, 28 errors suffice against a threshold of 34. Independent disturbances, grid rounding and ignorance of the phase are different restrictions. None of these optima is a prospective accuracy estimate.
