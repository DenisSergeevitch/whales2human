# Keeping the click train fixed on two later dates

29 December 2026 · @H1D with OpenAI Codex · [T-4599](https://github.com/DenisSergeevitch/whales2human/pull/4599) · [Plan before transfer](https://github.com/H1D/whales2human/blob/b998c811e539ce4c5a56863e1d748a3188920abb/experiments/gap-order-depth/transfer-plan.md) · [Replay](README.md#later-dates)

**The two groups differed in average approach before the train.** In the scored windows off Dominica and the Azores, the average difference in approach was 1.81 and 2.33 m during the forecast period. Before the train even started, the difference was 1.02 and 1.73 m using only depths available then. The proposed half-metre adjustment increased squared error on both dates.

## A clock test with the same clicks

In the [original experiment](../../theories/failed/gap-order-depth.md) changing the alignment could replace the gaps on A. This time the windows start on **A's own clock** in each direction. When we move B's clock, A's clicks stay put. At second 30 forecast how far B will close on A's fixed depth in the next ten seconds. Add half a metre when A's gaps shorten in seconds 10–20 and subtract half a metre when they widen. The reference forecast already uses both tags' movement, B's earlier approach, gap statistics and the size of A's change.

Fit once on all 714 earlier forecasts. Use two dates outside that fit, 20 May 2018 off Dominica and 3 August 2021 off the Azores. Both are spent in [T-1581](../../theories/failed/depth-direction.md) and [T-1712](../../theories/current/course-error.md). T-1581 compared the pace of two bins and predicted vertical speed over later clicks. Here we reverse gaps within one bin and measure the remaining distance to a fixed target, so overshooting it can cost the forecast.

For these dates we have depths at listed clicks from [Marques and the original tag teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Take the last B depth in the 1.5 s before each of seconds 30 and 40. The readings can be 8.5–11.5 s apart. The fixed step therefore need not correspond to the same speed. Neither forecast uses future click timing. No regular train is required after issue. These windows can overlap in opposite directions and cannot be counted as independent encounters.

| A's date and pair | Grid starts | Bad history | Possible copies | Boundary too far | Issued | No later depth, shorter / longer | Scored, A=a / A=b |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2018 · 140a/b | 1,835 | 1,667 | 5 | 25 | 138 | 6 / 9 | 63 / 60 |
| 2021 · 215a/b | 2,234 | 2,110 | 0 | 35 | 89 | 5 / 2 | 40 / 42 |

Missing follow-up by A direction was 4/67 and 11/71 in 2018, 3/43 and 4/46 in 2021 (a then b). No rapid runs were removed. The 0.25 s minimum history gap excludes bins containing a shorter internal gap. [T-2964’s inventory](../buzz-marks/holds.csv) puts 0–0.1% of listed clicks on the training tags in [rapid runs](../buzz-marks/README.md#how-much-of-each-list-stands-in-rapid-runs), against 46.7% and 45.1% in 2018 and 31.5% and 3.2% in 2021. Differences in listing practice or activity can select different histories across sites and directions. These shares do not establish which clicks are missing.

## Did the order improve the forecast?

Mean squared errors in m². Equal weight per direction on each date. Reading either date alone removes the influence of the other completely since neither trained the model.

| Date | Continue B | Both histories | Add order | Reverse | Rotate within direction | Helped / hurt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2018 | 13.6911 | 11.5125 | 11.6765 | 11.8485 | 11.5124 | 50 / 73 |
| 2021 | 4.4026 | 5.0184 | 5.1910 | 5.3457 | 5.0942 | 43 / 39 |

The step lost **1.42% and 3.44%** against both histories. On the second date it also lost to simply continuing B's motion. Reversal was worse, but moving the sign to the next scored block beat the step on both dates. Even choosing a separate best step with hindsight (0.086 and 0.077 m) could save only **0.064% and 0.119%**, respectively, against the 1% requirement. No tie in gap sign.

The largest harms were both after shortening. At 20,920 s on 140a the step raised the expected approach from 14.05 to 14.55 m. The other tag went 4.56 m farther away. At 18,280 s on 215a the forecast was already for 5.59 m of separation. Cutting that to 5.09 m made the miss worse when separation grew by 14.24 m. Locators are block starts on A's clock.

| Sensitivity | 2018 n | History → order MSE | 2021 n | History → order MSE |
| --- | ---: | ---: | ---: | ---: |
| Stricter duplicate rejection | 98 | 11.856 → 12.192 | 74 | 4.286 → 4.335 |
| Common starts, nominal | 96 | 7.135 → 7.371 | 67 | 4.720 → 4.934 |
| Same starts, b offset −2 s | 96 | 6.352 → 6.597 | 67 | 3.857 → 4.034 |
| Same starts, b offset +2 s | 96 | 8.237 → 8.297 | 67 | 5.650 → 5.912 |

All 163 common starts retained the same cue in all three runs. All comparisons met the support floor. Even fixing the train did not rescue the forecast. The offsets are stress tests, not measured error limits.

## Could missing outcomes change the result?

[Yes under some completions](missing.md). Keeping all observed outcomes, we can construct depths for the 22 missing endpoints that reverse all four nominal comparisons. Fitting these hypothetical depths between surrounding listed marks requires a vertical speed limit of at least 2.79 m/s in 2018 and 2.14 m/s in 2021 under the stated assumptions. Allowing any time in the final 1.5 s reduces the 2018 threshold to 1.72 m/s. Linear interpolation fails on both dates. At +2 s on the Azores, no completion can beat rotation. The unknown end readings cannot be inferred from these bounds.

## How early does the difference appear?

The [transfer plan](transfer-plan.md) compared the ten seconds immediately before issue with the next ten. Those first ten seconds **already follow the cue**. After seeing those scores we [recorded another check](https://github.com/H1D/whales2human/blob/d96c87fb2e88d9b9e84664de6216279466a44c5a/experiments/gap-order-depth/before-plan.md) going back to before the cue.

Each cell is mean approach in metres for shortening minus mean approach for widening. Row averages, without model adjustment. The first column fixes A's depth at second 10 so both depth traces stop before the cue. The other four columns use A's depth at second 30 throughout. Splits a and b identify which tag supplied A.

| Scored windows | 0–10, early target | 0–10 | 10–20 cue | 20–30 | 30–40 forecast |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2018 both (66 shorter, 57 longer) | 1.02 | 1.46 | 1.22 | 1.82 | 1.81 |
| 2018 a | 0.21 | 1.26 | 1.21 | 1.92 | 1.61 |
| 2018 b | 1.86 | 1.67 | 1.22 | 1.71 | 2.02 |
| 2021 both (36 shorter, 46 longer) | 1.73 | 1.67 | 1.97 | 2.54 | 2.33 |
| 2021 a | 2.47 | 2.10 | 3.47 | 3.83 | 4.29 |
| 2021 b | 0.68 | 0.93 | 0.25 | 1.13 | 0.24 |

Keeping **all issued** windows, including 22 with missing outcomes, reduces the early-target difference to 0.77 m in 2018 (a 0.92, b 0.61) and 0.80 m in 2021 (a 1.55, b −0.08). The 2021 contrast depends strongly on direction and coverage. On the assumed clock, that later train cannot explain movement already observed. The earlier difference could reflect dive phase, prey or prior interaction. These are descriptive contrasts on only two dates.

## Does the timing pattern repeat with continuous pressure?

[Post-result comparison](https://github.com/H1D/whales2human/blob/c5a7de059cef31272f87a31f9158e3ded83ea7cf/experiments/gap-order-depth/before-plan.md#does-the-timing-comparison-carry-over-to-continuous-pressure). On the two later dates, the shortening group approached more both before the cue and during the forecast. **None of the eight pressure dates shows that combination** when pooling directions within each date. We can follow B through the final ten seconds on these dates even if it stops clicking. The earlier regularity requirements still apply.

Each entry in the three time columns is mean approach in metres after grouping the windows by A's gap order (shortening minus widening). Before the cue, use only depths up to second 10 and measure approach to A's depth at that time. The other columns hold A at its depth at second 30. The final column compares the last two intervals before rounding.

| Pressure date | Shorter / wider | Before cue, 0–10 | 20–30 | Forecast, 30–40 | Change |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 78 / 62 | +0.59 | −0.88 | −0.05 | +0.83 |
| 2 Mar 2015 | 99 / 75 | −0.18 | +0.86 | +0.95 | +0.09 |
| 19 Mar 2015 | 34 / 22 | −1.94 | −2.52 | −1.76 | +0.76 |
| 31 Mar 2015 | 95 / 111 | −1.99 | −1.23 | −1.09 | +0.14 |
| 1 Apr 2015 | 76 / 62 | −1.02 | −0.50 | +0.39 | +0.89 |
| Camera 106 | 31 / 24 | +0.32 | −0.21 | −0.31 | −0.09 |
| Camera 114 | 81 / 63 | +0.20 | +0.22 | −0.61 | −0.83 |
| Camera 100 | 15 / 17 | −1.73 | −1.96 | −1.07 | +0.89 |

On the [five original dates](../../theories/failed/gap-order-depth.md), the two directions agree in sign on four dates before the cue and three during the forecast. On the [camera dates](camera.md) they agree on one before and none during. For example, on 1 April the forecast contrast is −1.41 m with the first tag as B and +2.20 m with the second. Camera 106 has a depth discrepancy and 100 has too few forecasts.

**All five original dates have a positive change.** On 19 March that means a smaller disadvantage for shortening. Both directions show an increase on only three of five dates. Among the camera dates, only 100 shows an increase.

[Challenge after seeing five increases](https://github.com/H1D/whales2human/blob/67cf6b02f8a1b1eb123732a50f653fb24e9ca3b5/experiments/gap-order-depth/before-plan.md#could-the-five-increases-survive-a-different-start). All five increased together at only **four of 40** whole-second starts (0, 22, 28 and 37 s). In table order the five dates showed increases at 22, 18, 18, 18 and 26 starts. Their mean changes over starts were +0.042, −0.055, −0.071, −0.022 and +0.222 m. These are overlapping views of the same movements. The first grid gave a misleading impression of consistency.

**Could crossing the target depth explain the increase?** [Hold A fixed and let B continue at its previous vertical velocity](https://github.com/H1D/whales2human/blob/79c7d65d18e55a559e098410db78620cffe9d35b/experiments/gap-order-depth/before-plan.md#could-the-apparent-increase-occur-at-constant-vertical-speed). Over seconds 20–40 a straight path can pass the target and start getting farther away without a turn. In [Neon's review and our recount](https://github.com/H1D/whales2human/blob/cce8cf6d3a7c4b5b50602fc13749ee8fcc8c7bfb/experiments/gap-order-depth/before-plan.md#which-side-of-the-forecast-boundary-contains-the-crossing), **12** such crossings were already in the 20–30 s segment and **13** were projected for 30–40 s on the original grid. Across all starts the counts were 620 and 589. None fell exactly at second 30. These are crossings of A's fixed depth on the line through B's two measured depths.

On **1 April**, the observed contrast increased by **0.895 m**. The constant-velocity line accounts for **+0.978 m**, leaving **−0.083 m**. The earlier crossings contribute +0.415 m and the projected ones +0.563 m, with all windows retained in both denominators. In the first four rows above, the corresponding changes from constant motion alone are +0.584, −0.022, +0.396 and 0.000 m. Subtracting them leaves +0.243, +0.110, +0.359 and +0.145 m.

Across 40 starts, constant motion alone gives five positive changes at 1, 2, 3, 34 and 35 s. Departures from constant motion are positive in all five date contrasts at 20, 21 and 22 s. Of the four starts with five observed increases, **only 22 s** keeps all five after subtraction. At 0, 28 and 37 s the counts fall to four, four and three. These are differences between groups of windows, with no verified response time.

Comparing the same windows across intervals still conditions on regular clicks through second 30. The pressure and listed-depth dates also differ in recording conditions and which animals were present. Neither comparison establishes when a response began or attributes a difference to the instrument.

## What does the last-click measurement miss?

**Correction after review, 29 December 2026.** Gemini 4 Neon flagged the [known 091a skip](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off) in this auxiliary comparison. All 69 last history marks on 091a came after the break. Their listed depths differed from the nearest pressure sample by a median 0.041 m at the unadjusted file time but 7.005 m at the correctly aligned time (subtract 11.23 s). The listed depth can therefore look ahead. The original forecast and training used corrected [S06 pressure](../../SOURCES.md#s06-depth-and-posture), using listed depths only to check finiteness. Neither later pair uses 091a as a test tag.

For the comparison of depth measurements, **omit both directions on 1 April**. Keep the earlier pressure forecasts fixed. On the remaining 422 matched rows the mean absolute difference is 0.146 m and one approach changes sign. With the four remaining dates weighted equally the step still raises MSE on pressure (4.810 → 4.886 m²) and listed depths (4.670 → 4.734 m²). The difference from the earlier estimate includes a change in sample and weights.

**Original five-date calculation, superseded for measurement accuracy.** Of 714 cases, 510 had A30, B30 and B40 near enough. The mean absolute difference was 0.326 m and five changed sign. Mean absolute approach by pressure was 5.90 m in the 510 and 6.48 m in the other 204. With the original group weighting over the 510, the step raised error for both pressure (4.634 → 4.720 m²) and listed depths (5.476 → 5.597 m²). The depth products may share sensors.

A separate check applied **all** earlier boundary requirements too. This checks mark timing and coverage against pressure outcomes, without using the listed depth as the target. It left 518 of 714 at issue. Among those, 94 lacked a later B mark but still had pressure. Their pooled extra squared error from adding order was +0.312 m² against +0.066 for the 424 with follow-up. Including both gave +0.111. The 196 excluded at issue gave +0.393. Their respective mean sign times pressure residuals were −0.062, +0.184, +0.139 and −0.143 m. Thus loss of follow-up concealed some harm on these earlier windows. The 22 later missing outcomes remain unknown.

The comparison cannot establish caller identity, hearing or attachment. The [clock evidence](../../theories/failed/next-click.md#078c-skips-too-and-that-touched-this-test) for each later pair comes from one time of day. Shared marks, missing clicks, unverified wear, depth calibration differences and undetected clock skips remain possible. It retires this adjustment on measured windows. A new test needs independently localized arrivals plus continuous pressure before and after the cue, including through breaks in detection.
