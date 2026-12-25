# T-120 · A longer pulse spacing did not justify delaying the next click forecast

**Retire this timing rule.** With a 1.5–4.5 ms phase IPI filter, shifting
the forecast according to an intervening click raised mean absolute error
from **331.393 to 337.026 ms** across 23 scored dates. The adjustment helped
on 8 dates and hurt on 15. We cannot tell whether the clicks came from two
different animals.

[Plan before scoring](https://github.com/SeiOkami/whales2human/blob/6621a007b74911f87604c167290a7221f039fbba/experiments/pulse-order-plan.md)
· [Replay](../../experiments/README.md#pulse-spacing-and-return-time)
· [Source S120](../../SOURCES.md#s120-dominica-pulse-intervals)
· [PR #120](https://github.com/DenisSergeevitch/whales2human/pull/120)

## Two different clocks

A sperm whale click can contain several pulses, milliseconds apart.
The spacing **within** the click is the inter-pulse interval (IPI). The
time **between** successive clicks is often hundreds of milliseconds.
[Mevorach et al.](../../SOURCES.md#s120-dominica-pulse-intervals) used IPI
distributions to distinguish social units off Dominica. Here we ask if
the difference between two individual IPI measurements tells us which
way the next arrival will shift. [The Norway study](../current/array-pace.md)
tested a second train's change of pace. Our cue needs only one intervening
click. Both studies bear on [T02](../current/shared-rhythm.md).

Take a regular series B and an intervening click A whose phase IPI differs
from B's last by at least 0.40 ms. At the recorder, 20 ms after A, predict
the first subsequent mark within 0.20 ms of B's last IPI, up to two
seconds from B. Use only earlier information to form the forecast.
For B's last two consecutive gaps u and v, baseline time from B is
**p = v + 0.5(v − u)**. This allows for an ongoing pace change. Predict
**1.05p** for a longer IPI in A and **0.95p** for a shorter one. The
[plan](../../experiments/pulse-order-plan.md) specifies every window.

## What changed with the phase IPI cutoff

The primary replay uses the 1.5–4.5 ms range that Mevorach et al. used to
screen out potentially echo-related IPI measurements. The original plan
used 1.5–5.5 ms, which remains available as a sensitivity run. We made
this change in review after seeing the 2022 and 2023 outcomes. Both runs
use the same 20 ms isolation rule before applying the phase IPI filter.
That rule screens nearby arrival marks. It cannot validate the pulse
spacing measured within a click. [Mevorach et al., IPI distribution](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594971/)

The workbook contains seven 2023 F&U phase values above 4.5 and at most
5.5 ms before exclusions, all from first-click recording `CETI23-057`.
We compared sheet, recording and row locators for the two history marks,
B, A and the eligible return, along with the cue sign and estimator
agreement. All 2022 forecasts matched. In 2023 systematic recordings, one
additional mark failed the phase filter, but all 796 forecasts matched,
including all 537 distinct return rows and all **259 missing returns**.
The gains and losses were identical. The July 28 cue in F&U `CETI23-340`
(row 21663, arrival time 35.55977 s, phase IPI 3.33 ms) remained eligible
under both caps and still had no qualifying return.

In 2023 first-click recordings the 4.5 ms cap removed one shorter-IPI
forecast with a missing return. In A `CETI23-198`, it excluded history
row 37019 (phase IPI 4.667 ms) from the original forecast with B at
37021 and A at 37022. The forecast count fell from 138 to 137 and the
missing count from 36 to 35. The 102 scored forecasts matched in both
runs, including their histories, cue signs, targets and errors. The
signed rule won 26 and lost 76 of these cases under each cap.

## Where the prediction went wrong

On **March 4**, both marks passed the extra estimator check. In sheet A,
recording `CETI23-111`, rows 17834–17836 give gaps of 670.208 and 687.500 ms.
The intervening mark (17818) had a longer IPI. The forecast moved from
696.146 to 730.953 ms. Row 17837 came **earlier**, at 684.729 ms from B.
The miss grew from 11.417 to 46.224 ms. Sort by arrival time, as row
numbers can run backwards.

The opposite happened on **February 27**. In F&U, `CETI23-043`, use
13469, 13479, 13486, then the shorter-IPI cue at 13470. Moving 427.375
to 406.006 ms brought the prediction closer to 398.208 ms (13480).
Both examples are illustrations chosen after scoring.

## What survived the controls

Each column below averages absolute errors in ms within date, then
averages dates equally. A date contributes only if scored in that row.

| Sample | Dates | Scored / forecast | Own clock | Signed | Reversed | Always late | Always early | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2022 development | 8 | 130 / 206 | 293.318 | 306.316 | 289.633 | 294.930 | 301.019 | 301.940 |
| 2023 reserved | 23 | 537 / 796 | 331.393 | 337.026 | 334.718 | 330.026 | 341.717 | 333.834 |
| 2023 extra IPI agreement | 19 | 55 / 72 | 438.366 | 442.390 | 442.026 | 435.283 | 449.133 | 442.416 |
| 2023 first clicks | 18 | 102 / 137 | 198.969 | 210.179 | 209.159 | 215.356 | 203.982 | 209.583 |

- The 2023 systematic test cleared the planned floors of 10 dates, 100
  returns and 20 of each sign. There were returns for 258 of 391 longer
  cues and 279 of 405 shorter ones. The signed rule won 211 times, lost
  326 and tied zero. All 537
  targets were distinct rows. These are correlated forecasts in 94 files.
- The gain was **−5.633 ms** under both caps. Dropping July 9 (64 scores)
  left **−5.458 ms**. The 8 wins and 15 losses give a nominal two-sided
  sign test **p = .210** under a null of independent date signs with an
  equal chance of either sign. Dates may share animals, so treat the sign
  test as descriptive. Nonpositive gain retires this rule under the plan.
- Rotating signs among scored cases within recording and half-ms bins of
  B's IPI kept the same clock, activity and targets. Only 200 cases could
  switch sign. The actual pairing lost to that control. Reversing the rule
  looked better than baseline in development and lost on reserve.
- Requiring cepstrum or autocorrelation within 0.10 ms of phase on
  **both** A and B left 55 scores. The rule still lost by 4.024 ms.
  Only two cases could change sign under those rotations.
- In recordings aimed at a single diving whale, the procedure found
  137 apparent interruptions in 33 files at 4.5 ms. Even with estimator
  agreement there were 21 returns in eight files (170.683 vs 188.724 ms).
  Targeting a singleton does not exclude other whales underwater. These
  detections warn against treating IPI contrast as proof of two animals.

## Reserved systematic dates in 2023

Win counts cases with smaller signed error. Both errors are in ms.
The replay prints all dates for development and each control as well.

| Month-day | Forecast | Missing | Scored | Wins | Own | Signed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 02-26 | 29 | 10 | 19 | 9 | 432.861 | 431.767 |
| 02-27 | 31 | 9 | 22 | 9 | 362.693 | 367.694 |
| 03-01 | 27 | 12 | 15 | 5 | 193.175 | 207.410 |
| 03-02 | 71 | 24 | 47 | 18 | 342.345 | 351.560 |
| 03-04 | 56 | 10 | 46 | 16 | 306.205 | 315.755 |
| 03-05 | 43 | 17 | 26 | 9 | 309.095 | 315.343 |
| 03-06 | 8 | 2 | 6 | 2 | 649.594 | 661.238 |
| 03-07 | 34 | 16 | 18 | 7 | 343.044 | 355.412 |
| 03-09 | 35 | 17 | 18 | 5 | 311.278 | 330.287 |
| 03-10 | 33 | 15 | 18 | 11 | 362.760 | 362.165 |
| 03-11 | 21 | 7 | 14 | 4 | 232.288 | 240.118 |
| 03-13 | 54 | 18 | 36 | 18 | 332.945 | 330.968 |
| 03-15 | 49 | 13 | 36 | 10 | 298.566 | 311.856 |
| 03-17 | 20 | 6 | 14 | 8 | 362.334 | 354.458 |
| 07-03 | 18 | 7 | 11 | 5 | 259.464 | 267.107 |
| 07-04 | 15 | 6 | 9 | 3 | 395.372 | 418.058 |
| 07-05 | 55 | 11 | 44 | 18 | 331.941 | 335.700 |
| 07-06 | 8 | 3 | 5 | 4 | 358.400 | 332.092 |
| 07-09 | 79 | 15 | 64 | 18 | 197.167 | 206.645 |
| 07-23 | 17 | 7 | 10 | 2 | 305.827 | 330.717 |
| 07-26 | 19 | 6 | 13 | 7 | 294.796 | 292.929 |
| 07-28 | 1 | 1 | 0 | – | – | – |
| 08-03 | 58 | 23 | 35 | 18 | 333.856 | 328.117 |
| 08-04 | 15 | 4 | 11 | 5 | 306.025 | 304.198 |

## Coverage and decision record

- We omitted two conflicting recording names before making histories.
  `CETI23-041` spans sheets and types (1,075 rows), `CETI23-171` spans
  dates (68). We used no pre-2022 data or July 8 birth records. We never
  joined recordings. No two file names shared more than one exact numeric
  arrival time in the 2022–23 extract. This cannot rule out offset views.
  We read TOA as seconds, consistent with typical five-minute systematic
  recordings. The 97 remaining systematic files in 2023 had
  51,869 marks. None failed 20 ms isolation and 25 failed the primary phase
  range (24 at 5.5 ms).
  This is an already detected sample with unknown coverage.
- Of 51,844 retained marks, 97 had no predecessor, 29,115 too little IPI
  contrast, 938 too little history, 19,082 irregular gaps and 1,816 an
  out-of-window cue. A missing return gives no evidence of silence.
  Missed detections or shifting IPI can move the scored return to a
  different beat or animal.
- @SeiOkami used OpenAI Codex to design, implement and document the test.
  [Plan 6621a00](../../experiments/pulse-order-plan.md) preceded scoring.
  A separate implementation first spanned two gaps for u, giving 41
  development scores. Correcting it to consecutive gaps and applying the
  retained-mark filter throughout reconciled the count to 130. The main
  rule stayed fixed. [Replay 1c4a5a7](https://github.com/SeiOkami/whales2human/commit/1c4a5a7a69ab289bf7a8388d3355820dff85bf45)
  was frozen before scoring 2023. The separate recount reproduced both
  years' main counts, date-balanced errors and first-click results on the
  same workbook. A separate recount at both caps matched each history,
  sign and return ID, including the single missing forecast that dropped
  from the first-click sample. All 2022–23 dates here are now used.

A change of aspect or a reflected path from one whale could supply A.
The 20 ms guard removes close copies only. The workbook provides no
travel times to B, independent locations, waveform checks or motion.
Shared foraging could also drive both series. A decisive follow-up needs
new synchronized tags or a localized array, direct arrivals verified
before the forecast and a comparison with B's preceding movement.
