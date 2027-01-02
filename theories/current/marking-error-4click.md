# T-3616 · Marking error on top of a fixed percentage can reach our fixed-ms score, but it puts the scatter in the wrong gaps

**Suppose a whale errs by a fixed percentage of each gap, and every click is also marked with an error of the same typical size. In the Mediterranean 4-click codas this mix reaches our published fixed-ms score at 8 ms per click, or 6 ms if very short gaps are allowed. But then the last of the three gaps holds 39 to 40% of the squared error. In the real calls it holds 53%.** The Pacific calls miss too, mostly in the middle gap. So this simple mix does not describe the calls at any tested level that reaches the score. The assumed marking error of 2.8 ms does not even reach the score. A pure fixed-ms error also puts the scatter in the wrong gaps.

The look at single gaps was added after scoring. More complex mixes stay open (see [Limits](#limits)).

2026-12-27 · exploratory · @lebedevilya, with an AI agent · [#3616](https://github.com/DenisSergeevitch/whales2human/pull/3616) · follow-up to [T-2124](weber-mediterranean.md) and [T-1427](weber.md) · [Plan](../../experiments/marking-error-4click/plan.md) frozen in `15f6fb3bae` and [one rule changed](../../experiments/marking-error-4click/plan-note.md) in `77dff34872`, both before any surrogate score was seen · [Results](../../experiments/marking-error-4click/results.json) · [Replay](../../experiments/README.md#t-3616--marking-error-in-4-click-codas)

## What we did

We built calls whose true error is a fixed percentage of each gap, added an error to the time of every click, and ran the published scoring unchanged. A late click makes one gap longer and the next shorter. If a made-up gap came out too short, all errors of that call were drawn again. Too short means under 15 ms, the shortest gap our filter keeps, or under the intended gap if that is itself below 15 ms. This concerns 22 of the 8,460 Mediterranean gaps, which may stay under 15 ms, and none in the Pacific. It is the [changed rule](../../experiments/marking-error-4click/plan-note.md), not the one in the plan. Rhythms, call lengths, groups and dates are the real ones. The percentage was set so that the total scatter matches the real one. Each level has 1,000 made-up tables. The score is the loss under fixed percent minus the loss under fixed ms, in nats per gap, so above 0 favours fixed ms.

Marking error is per click. [T-1374](inner-clock.md) gives 2.8 ms from candidate matches on two Dominica tags, or 7.4 ms with the worst 5% of gaps included. The [pairing audit](mark-pair-audit.md) shows why both are assumptions here. Nobody has measured the marks of the Mediterranean catalogue. For the Pacific one a part is known: the rows left out in the last line of the first table below are timed in steps of 12.5 ms, then rounded to 5 ms, as @sergey-nechaev found in [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399), which is still open. If each click sits on that grid, the step alone gives an error of about 3.6 ms per click (12.5 divided by √12).

## Answer

The smallest marking error at which the published score falls inside the 95% range:

| Table | Published score | As planned | Share of the scatter from marks | Short gaps allowed (added after scoring) |
| --- | ---: | ---: | ---: | ---: |
| **Mediterranean** ([S782M](../../SOURCES.md#s782m-mediterranean-dialects), decides) | +0.348 | **8 ms** | 43% | 6 ms |
| Without 2006-08-09 | +0.271 | 7 ms | 33% | 5 ms |
| Pacific ([S02](../../SOURCES.md#s02-pacific-codas), [4-click audit](weber-4click-audit.md), [#3184](https://github.com/DenisSergeevitch/whales2human/pull/3184)) | +0.227 | 11 ms | 50% | 10 ms |
| Pacific without coarsely timed rows | +0.256 | 12 ms | 61% | 10 ms |

Scores as planned, middle value and 95% range:

| Marking error per click | Mediterranean | Pacific |
| ---: | ---: | ---: |
| 0, true percent | −0.265 (−0.285 to −0.243) | −0.166 (−0.186 to −0.146) |
| 2.8 ms | −0.077 (−0.103 to −0.045) | −0.126 (−0.148 to −0.105) |
| 5 ms | +0.128 (+0.098 to +0.161) | −0.052 (−0.077 to −0.026) |
| 7.4 ms | +0.305 (+0.271 to +0.337) | +0.048 (+0.020 to +0.079) |
| 8 ms | **+0.343 (+0.311 to +0.374)** | +0.072 (+0.043 to +0.105) |
| 11 ms | +0.517 (+0.483 to +0.550), scatter missed | **+0.196 (+0.163 to +0.232)** |
| Marks alone: 12.2 and 15.6 ms | +0.578 (+0.544 to +0.609), scatter missed | +0.358 (+0.327 to +0.395) |
| True fixed ms, no marks | +0.577 (+0.550 to +0.609), scatter missed | +0.357 (+0.326 to +0.392) |

Both controls pass on all four tables: a true percentage scores below 0 and a true fixed-ms error above 0. The first and last 500 made-up tables give the same answers. The real scores and counts were reproduced first, and a second program repeats every number.

## The answer depends on very short gaps

**Added after scoring.** With the rule that ran, calls with a too short gap are drawn again. At 8 ms this happens to about 205 of the 2,820 Mediterranean calls. The last column of the first table allows any gap above 0 instead, with the same random seeds as the planned run. Then 6 ms is enough, or 5 ms without 2006-08-09. By the plan's table the reading would change from "more than either Dominica figure is needed" to "marks as poor as the worst Dominica figure are needed". We do not rely on the planned reading for this reason.

## The scatter sits in the wrong gaps

**Added after scoring, 2026-12-27, after a review.** Reaching the score is not enough. A made-up table should also spread its squared error over the three gaps like the real one. We compared this split at every tested level that reaches the score, at 0 and 2.8 ms, and for the true fixed-ms control. Each line uses the first 100 of the 1,000 made-up tables and shows the middle value.

| First / middle / last gap, % | Mediterranean | Without 2006-08-09 | Pacific | Pacific without coarse rows |
| --- | ---: | ---: | ---: | ---: |
| **Real calls** | **23 / 24 / 53** | **23 / 24 / 53** | **32 / 28 / 40** | **33 / 27 / 41** |
| Fixed percent, no marking error | 28 / 28 / 44 | 28 / 28 / 44 | 29 / 35 / 36 | 28 / 35 / 36 |
| With 2.8 ms | 28 / 29 / 43 | 28 / 29 / 43 | 29 / 35 / 36 | 28 / 35 / 36 |
| With the answer, as planned | 29 / 33 / 39 (8 ms) | 28 / 32 / 40 (7 ms) | 29 / 38 / 33 (11 ms) | 29 / 39 / 32 (12 ms) |
| With the answer, short gaps allowed | 29 / 31 / 40 (6 ms) | 29 / 30 / 42 (5 ms) | 29 / 38 / 33 (10 ms) | 29 / 38 / 33 (10 ms) |
| True fixed ms, no marks | 31 / 32 / 37 | 31 / 32 / 37 | 33 / 33 / 34 | 32 / 33 / 34 |

- **Mediterranean.** Drawing the dates again 2,000 times (seed `20261227|TABLE|dates`) gives 51 to 56% for the real last gap and 22 to 26% for the middle one. The made-up tables give 37 to 40% and 31 to 34% at 8 ms, and 39 to 42% and 29 to 32% at 6 ms with short gaps allowed. These ranges do not meet.
- **Pacific.** The real last gap holds 36 to 43% and the middle one 24 to 34%. At 11 ms the made-up tables give 31 to 34% and 37 to 39%.
- **More marking error makes it worse.** With no marks at all the last Mediterranean gap holds 44%, already too little. Marks move it further down. A misplaced first or last click also changes the length of the call, and our prediction follows that length. So more of the marking error is left in the middle gap.

All levels and ranges are in [gap_split.json](../../experiments/marking-error-4click/gap_split.json).

## What it means

- **Up to 4 ms per click, marks of this kind are ruled out as the only cause.** No version on any table reaches the published score there. At 2.8 ms every version still comes out on the fixed-percent side. The Dominica figure with the worst 5% of gaps, 7.4 ms, does reach the score as planned without 2006-08-09 (+0.270 to +0.339 against +0.271), but also with the scatter in the wrong gaps.
- **In the Mediterranean the score is first reached at 8 ms as planned, 6 ms with short gaps allowed (7 and 5 ms without 2006-08-09).** On the full Mediterranean table 5 ms is too small: it gives at most +0.161, or +0.279 with short gaps allowed, against +0.348. The Pacific needs 11 ms as planned, 10 ms with short gaps allowed (12 and 10 ms without the coarsely timed rows). That is 41 to 61% of its squared scatter.
- **But at every tested level that reaches the score, the scatter is in the wrong gaps.** One fixed percentage plus equal marking errors does not describe these calls there.
- **A pure fixed-ms error does not fit either.** That control scores +0.577 in the Mediterranean and +0.357 in the Pacific, or +0.798 and +0.442 with short gaps allowed. The published +0.348 and +0.227 are well below. In the Mediterranean the control has a little less scatter than the real calls (19.1 against 20.5 ms, or 19.8 with short gaps allowed), so that comparison is not at equal scatter. It also gives the last gap too little of the error.
- **In the Pacific the score alone does not speak against pure fixed ms.** Without the coarsely timed rows the published date interval, +0.152 to +0.375, contains the planned control (+0.370). With them it runs from +0.131 to +0.356 and overlaps the range of the control, +0.326 to +0.392. So the Pacific case against a pure fixed-ms error rests on the last gap: 36 to 43% in the real calls, 33 to 36% in the control. That was added after scoring, and the two ranges nearly touch.
- The published scores lie between the two pure rules, as the fitted exponents of 0.36 and 0.27 already suggested.

## Limits

- "Ruled out" holds for the tested levels and this shape only: independent, Gaussian, the same size for every click, one percentage for all calls.
- **Still open:** percentages that differ by the position of the gap or between groups, errors that are mostly small with a few large misses, several rhythms under one type label, and marking error that depends on the gap. Any of them might reach the score with a smaller typical marking error, or put the scatter in the right gaps. None was tested. The 7.4 ms figure itself comes from a few large misses, so a Gaussian error of that size is a rough stand-in.
- The made-up tables vary less than real dates do. The published date intervals, +0.217 to +0.537 for the Mediterranean and +0.131 to +0.356 for the Pacific, are far wider than any range above. The levels show where the published value is met. They do not estimate the marking error.
- From 10 ms up, drawing calls again cuts the Mediterranean scatter by more than the 3% allowed. Those levels are shown but could not be the answer. The fixed-ms control misses it too (19.1 instead of 20.5 ms).
- Both catalogues were scored before. This adds no new recordings and says nothing about listeners.

**Next test.** Mark 100 Mediterranean 4-click codas twice, blind, from the sound. Give the error for each of the four clicks, large misses included. That shows how much of the scatter comes from the marks, and whether they can fill the last gap.

**Corrected 2026-12-27, after a review.** The first version of this page was titled "5 to 8 ms would do it". It said that marks of that size "could be the cause in the Mediterranean" and that the rival "stays open". 5 ms reaches the score only without 2006-08-09 and with short gaps allowed, and we had compared the score alone, not where the scatter sits. The page also described the planned rule for short gaps, not the one that ran, and said the fixed-ms control has the same scatter as the real calls. The scores themselves did not change. Two lines of the frozen plan are out of date: #3184 is merged now, and for part of the Pacific rows the time step is known (#3399).
