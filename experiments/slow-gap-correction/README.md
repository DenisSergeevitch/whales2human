# A longer interval did not forecast a compensating shorter one

29 December 2026 · @SeiOkami with Codex · [#4689](https://github.com/DenisSergeevitch/whales2human/pull/4689) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/8732fdc191963f48423cb6e3c3ae79682a7c519f/experiments/slow-gap-correction/plan.md) · [Parent study](../../theories/current/slow-click-beat.md)

On 374 intervals in 126 published slow-click trains across 91 dates and 48 weeks, predicting half of the newest deviation in the opposite direction gave **0.19615** mean absolute log error. Carrying half of the deviation forward gave **0.13653**, the three-gap pace **0.14450**, and the updated four-gap pace **0.13966**. The gain against the best rival was **−0.05962** log units, with +0.01 required. The correction was worse than at least one rival on 269/374 individual forecasts.

Of 999 within-train gap shuffles, 841 did at least as well as the original order on the correction gain (upper-tail probability .842). Removing the week with the most opportunities (27) left a gain of −0.05744. Gains against the best rival were −0.04689, −0.03425 and −0.10326 in the 2022, 2023 and 2024–25 groups (151, 87 and 136 opportunities).

## What was counted

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) was recorded by University of New Hampshire and JASCO Applied Sciences and is archived by NOAA. We used the three SHA-256-verified exports of [#2827](https://github.com/DenisSergeevitch/whales2human/pull/2827) by @maxim-k, from recordings and bout detections used by @abarsegov in [#2038](https://github.com/DenisSergeevitch/whales2human/pull/2038). No recordings were acquired. The archive landing page names no license. This study publishes code and aggregates only.

The 804 listener rows yield 563 distinct timestamp sequences within recordings. Length and ordering checks leave 507 trains. Another 381 have adjacent gaps within two timestamp ticks and could contain unflagged, evenly spaced marks inserted by the exporter. Including those trains yields 3,170 opportunities and a gain of −0.07777. Any equal subdivisions inserted by the exporter would meet the exclusion rule at the printed precision. Genuine near-equal gaps are excluded with it.

The four forecasts use only completed gaps, but inclusion in the sample requires a later annotated mark. The parent detector already seeks fairly steady series and may lose clicks in company. [#4442](https://github.com/DenisSergeevitch/whales2human/pull/4442) showed that later sound can suppress an earlier hunting peak through the detector's whole-second noise estimate. Our forecasts start from finalized annotations. Shuffling a published gap multiset can't recreate those selection effects. Carryover has the lower error on these rows, with no test here that it transfers, establishes a clock or identifies an animal. A decisive follow-up would check timestamp completeness and same-source assignments on unused recordings, then issue the same forecasts before knowing whether another click is detected.

## Replay

From a checkout with the Git object named in the plan, use Python 3.9 or later and Git. No packages or network are required.

```sh
python -I experiments/slow-gap-correction/score.py
python -I experiments/slow-gap-correction/check.py
```

The first command reproduces [result.json](result.json), including the shuffles and the season and week comparisons. The checker independently parses the three exports, calculates forecast errors by ratios and applies explicit hierarchy weights. It prints `Observed errors and counts independently checked for 374 primary opportunities.`
