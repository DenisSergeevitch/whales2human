# W01 · Does the next marked gap return to the earlier pace?

**The immediate-return forecast failed on reused Pacific annotations.**
When a W01 long gap had another mark in the same row, predicting a
halfway return to the earlier pace had lower error on all 28 scored
dates. Repeating the long gap itself had the lowest mean error. The
catalogue ended at the trigger in 195 of 285 cases, so this comparison
describes marked continuations.

[PR #1356](https://github.com/DenisSergeevitch/whales2human/pull/1356) ·
@SeiOkami with OpenAI Codex · 22 December 2026 · [W01](../../discoveries/closing.md) ·
[frozen plan](../../experiments/w01-pause-recovery-plan.md) at
`6519203e55da9f210027295e0111e14da64a5234`. A pre-score encoding correction
restored the minus sign in the failure gate. Codex wrote the replay and
checked every decision with a second implementation using Decimal
arithmetic and exact averaging by date.

## Forecast and coverage

At the first W01 gap of at least 100 ms ending on click nine or later,
predict the next interval among marks already assigned to the same
annotation. **Return** uses the median of the three gaps before the
trigger gap. **Halfway return** uses the geometric mean of that median
and the trigger gap. **Repeat** carries the trigger gap forward as a
descriptive check. All forecasts stay fixed when the suffix is erased.
The target is available only after the next mark, while every forecast
is available at the trigger on the recorder clock.

Use Taylor A. Hersh and the Pacific field teams' [S02 v2](../../SOURCES.md#s02-pacific-codas).
Of 24,237 rows, exclude 37 incomplete or year-disagreeing dates and
22,133 short rows. Another 1,713 fail the W01 opening, leaving 354
eligible annotations. Of these, 69 give no trigger, 195 have a trigger
with no next mark, and 90 have a trigger with a next mark. Of the 90,
66 have one remaining mark, seven have two and 17 have three or more.
The data reuse the W01 encounters. Each date votes once and can contain
several recordings of an encounter. Repeated animals and overlap
across dates remain possible.

## Same marks, three forecasts

| Forecast | Equal-date mean absolute log timing error |
| --- | ---: |
| Return | 0.828296 |
| Halfway return | 0.573701 |
| Repeat | 0.325855 |

Halfway return minus return is **-0.254595**, below the planned -0.05
gate. The 95% date-resampling interval is **[-0.311113, -0.205584]**,
and the range after omitting any date is [-0.263248, -0.234526].
The largest date contributes 13 rows (11 February 2013). Without
it the difference is -0.255164. When the earlier median is below 100 ms,
84 rows on 28 dates give -0.256270. The resampling interval describes
stability across the recorded dates under date exchangeability.

Halfway return has lower error on 85 of 90 individual rows. The five
exceptions are rows 4447, 20485, 20639, 22226 and 22245 in the verified
S02 CSV (header counts as row 1). In row 20485, the trigger at click nine
follows a 113 ms gap. The prior median and the next gap both measure
56 ms. That row has 13 marks after the trigger and is also a W01 miss.
[The replay](../../experiments/README.md#w01-next-gap-persistence) generates
the complete row audit locally, including abstentions and all errors.

## What remains open

The forecasts describe timing in the annotated train, with caller
identity and direct acoustic paths unverified. The 195 annotations
that ended at the trigger provide no next-gap target. Recording
coverage, omitted marks, same-source continuation and a listener's
receipt or behavior are unmeasured. An annotator's decision to keep
later slow gaps in a row could contribute to the observed pattern.
The W01 count forecast and the T03 boundary question retain their
existing status.

Test the same forecasts with blind, source-resolved click marks and
verified coverage after the trigger on new continuous recordings.
Record every trigger before deciding whether the same caller continues.
