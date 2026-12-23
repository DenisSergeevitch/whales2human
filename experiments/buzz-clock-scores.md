# A five-point change went the wrong way after correcting the clocks

With the earlier marks chosen on recording time, **both rules fail
their own error targets**. In [#153](https://github.com/alex-karo/whales2human/blob/beca0b1143abf8e5f753b277d8d287063c0cf0fd/theories/current/buzz-pause.md),
adjusting for the other whale's click rate raised July 1 error from
.53070 to .54196. Even among the **same 42 recipient starts**, the
gain changed sign. [#127](https://github.com/ormeilu/whales2human/blob/1cf4e3d45ebdb714b52c82678a24ef795624d9fd/theories/failed/search-time.md)
already failed. Its error still rose on both dates.

@aumkara · 2026-12-21 · exploratory [plan](buzz-clock-score-plan.md)
`3a0281b` after the [chronology audit](buzz-clock-order.md).
These are independent calculations on the same recordings. The verdicts
below apply to the pinned rules and the stated time correction.

## What changed at the only decision that crossed 50%?

A buzz is a rapid series of feeding clicks. At the start of B's
buzz, #153 forecasts the probability of a recorded pause under two
seconds following that buzz. Raise the context forecast by .05 if
the other wearer's latest eligible peak click rate rose, lower it by
.05 for a fall. A tie leaves the forecast alone.

The [reviewer](https://github.com/DenisSergeevitch/whales2human/pull/153#pullrequestreview-6431673356)
flagged `sw17_182a_31`. Its pause is recorded as zero. The assigned
`182b_29` ended **13.7 s after** the decision. Eligible marks must end
30–600 s before it. Reassigning A gives **182b_28**, 127.0 s earlier.

| Recipient B | Clock | A | Lead to onset, s | Peak change | Context → adjusted | Recorded pause |
| --- | --- | --- | ---: | --- | --- | ---: |
| 182a_31 | Printed | 182b_29 | 268.3 | Rise | .49659 → .54659 | 0 s |
| 182a_31 | Recording | 182b_28 | 127.0 | Fall | .48112 → .43112 | 0 s |
| 182a_32 | Printed | 182b_29 | 452.7 | Rise | .27539 → .32539 | 3.8 s |
| 182a_32 | Recording | 182b_29 | 170.7 | Rise | .27151 → .32151 | 3.8 s |

On July 1 the original 45 context misses became 44 at .50. After
correction there are **39 misses either way**. July 5 went from
46 either way to 47 either way. No corrected decision crossed .50.
All 39/50 and 47/72 short outcomes were recorded as zero. An audit of
ordinary clicks on the waveform is needed to interpret those zeros.
The [regular-train comparison](buzz-regular.md) checks those same
122 forecasts against the second annotation release used in #312.
Of 86 zeros, 31 have a qualifying early train, four a later one
and 51 remain unresolved.

## Scores by deployment

For #127, at the marked **end** of B, predict the wait to B's next
marked start, capped at 600 s. Add a tenth of A's last log gap minus
B's to the context forecast. Use log(1 + seconds) for waits and gaps.
Both rules take the latest A end in the lead window at B **onset**.
Keep the immediately previous marks on each tag. A failed history
excludes the case. There is no search for a more favorable donor.

H uses B's own history. C adds A's timing and movement context.
F applies the specified update. Opposite reverses its sign. Raise
always adds .05 to C in #153. Lower squared error is better. Average
within B wearer first, then equally across wearers. The units differ:
squared log error in #127 and Brier score in #153.

| Rule · July | Clock | n | H | C | F | Opposite | Raise | Rotations as good as F |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| #127 · 1 | Printed | 58 | 2.64554 | 2.55307 | 2.75834 | 2.43709 | | 76/168 |
| #127 · 1 | Recording | 50 | 2.07588 | 2.04953 | 2.16588 | 2.02008 | | 108/143 |
| #127 · 5 | Printed | 84 | 2.02586 | 1.94858 | 1.96324 | 1.98652 | | 47/306 |
| #127 · 5 | Recording | 84 | 2.02747 | 1.95648 | 1.97220 | 1.99895 | | 64/306 |
| #153 · 1 | Printed | 60 | .51920 | .49743 | .48676 | .51009 | .44367 | 9/196 |
| #153 · 1 | Recording | 50 | .55422 | .53070 | .54196 | .52034 | .47357 | 121/143 |
| #153 · 5 | Printed | 71 | .54921 | .56897 | .54754 | .56529 | .51532 | 141/240 |
| #153 · 5 | Recording | 72 | .54858 | .56554 | .54734 | .55917 | .51196 | 139/240 |

- **#127:** required a 2% saving over C and a win over H on each
  day. Error rose **5.68%** and **0.80%** over C. F helped/hurt
  21/29 and 38/46 times. Keep the failed prediction retired.
- **#153:** originally inconclusive. The [plan](https://github.com/alex-karo/whales2human/blob/beca0b1143abf8e5f753b277d8d287063c0cf0fd/experiments/buzz-pause-plan.md#score-and-challenge)
  retires a rule missing .002 saving against C or a win over H on
  either supported date. July 1 misses the first test on both wearers.
  July 5 saves .01820 but loses on 186a. Across wearers, F helped,
  tied and hurt 17/10/23 and 37/8/27 times. Always raising won over F
  on both dates. A constant .50 costs .25, below every fitted test
  score here. A general underprediction of short pauses is plausible.
- Both rules meet the support floors (20 per deployment and five
  per B, both classes in #153). Both use **the same 50 B/A pairs**
  on July 1 and share 71 of 85 distinct pairs on July 5 after
  correction. They score different outcomes. There are just two
  test deployments, even when both outcomes agree.

## Separate a change of sample from a change of forecast

Gain is comparator loss minus F loss. Positive favors F. First remove
targets lost on correction, then change the predictions on shared
targets, then add entrants. Recompute wearer weights at each stage.
The last four columns partition the change in gain. In the middle
step keep the full intersection weights for both contributions. With
the same A, only age changes. A different A also changes context.

| Rule · July · comparator | Old | Old shared | New shared | New | Remove | Same A | Replace A | Add |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| #127 · 1 · C | −.205274 | −.132974 | −.120616 | −.116345 | +.072300 | −.003078 | +.015436 | +.004271 |
| #127 · 5 · C | −.014652 | −.014521 | −.016615 | −.015716 | +.000131 | −.000367 | −.001727 | +.000899 |
| #153 · 1 · C | +.010668 | +.001589 | −.005243 | −.011258 | −.009079 | +.000084 | −.006916 | −.006015 |
| #153 · 5 · C | +.021435 | +.021435 | +.019603 | +.018197 | 0 | −.000010 | −.001822 | −.001406 |
| #153 · 1 · Raise | −.043091 | −.054248 | −.060121 | −.068394 | −.011157 | +.000052 | −.005925 | −.008272 |
| #153 · 5 · Raise | −.032217 | −.032217 | −.033975 | −.035385 | 0 | −.000015 | −.001743 | −.001411 |

For #153 on July 1, dropping 18 starts erases most of the original
gain. On the shared 26 starts of 182a and 16 of 182b, replacing A
for 19 starts is enough to reverse the sign. In a **post hoc** check
remove `182a_31` itself from both shared sets and average the two
wearers again (25 and 16 cases). The reversal remains:
**+.000918 → −.004027**. This compares the two lists of predictions
on the same B outcomes. It does not isolate a causal effect.

### Which of the 142 original #127 pairs changed?

**103 unchanged IDs, 22 replacements, 17 dropped, 9 entrants.**
After our replay at `fac1afb`, we compared the outputs with
[@ormeilu's corrected ledger](https://github.com/ormeilu/whales2human/blob/ca25335cb3a7cc35112a647f835aa6306357a497/experiments/search-time-pairs.csv).
All 151 B keys agree, including both A assignments or the reason for
exclusion, all 142 original leads on each clock and 134 new leads.
The [corrected report](https://github.com/ormeilu/whales2human/blob/ca25335cb3a7cc35112a647f835aa6306357a497/theories/failed/search-time.md#where-the-prediction-missed)
also gives the same H, C and F errors and win counts on both dates.

Here are the affected B series by tag. Suffixes after `_` identify
the original rows. `--details` prints both A IDs or the first failed
screen for every target in either sample.

| B | Replaced A | Dropped B | Added B |
| --- | --- | --- | --- |
| 182a | 3, 4, 25–31, 44 | 11, 23, 24, 41–43 | 47–50, 60 |
| 182b | 10, 29, 34–38, 66, 84 | 12, 23, 24, 31, 40, 75–79 | 4, 5, 28 |
| 186a | 72 | | |
| 186b | 109, 138 | 235 | 101 |

The [reviewer's example](https://github.com/DenisSergeevitch/whales2human/pull/127#pullrequestreview-6431590407)
keeps `182b_32` for both `182a_39` and `182a_40`. Leads change from
571.2 and 588.9 s to 289.2 and 306.9 s. With corrected age, C → F
is 53.8 → 87.7 s against 1.4 s, then 38.8 → 66.4 s against 307.5 s.
The same cue still hurts once and helps once. In #153 the replacements
and entrants are identical; it also drops 182a_64 and 182a_78, and
186b_235 never entered the original #153 sample.

## Checks and coverage

Rotate each tag's cue values across distinct used A buzzes in time
order. Keep all uses of a buzz together. Include zero shift and all
combinations across tags. None of the four corrected tails above
meets 5%. The controls can cross dives. The table below reports
recording-time C−F. Delete one A or one decision hour at a time.
Earlier requires B's previous buzz (#127) or previous pause (#153)
to finish before A starts. Shift A by ±10 s and reselect from scratch.

| Rule · July | B counts a/b | Omit A | Omit UTC hour | Earlier (n) | −10 s / +10 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| #127 · 1 | 31/19 | −.13971 to −.05972 | −.15911 to −.01105 | −.00307 (14) | −.14768 / −.12417 |
| #127 · 5 | 30/54 | −.03236 to +.00549 | −.03236 to +.00195 | −.00957 (10) | −.00705 / −.02253 |
| #153 · 1 | 31/19 | −.01784 to −.00490 | −.01784 to −.00523 | −.01804 (14) | −.01237 / −.01460 |
| #153 · 5 | 27/45 | +.01362 to +.02242 | +.01574 to +.02266 | +.03699 (11) | +.01899 / +.01711 |

July 5 alone would favor #153 against C; July 1 alone would reject
it. In #127 the smaller July 5 loss can reverse on dropping one A
(`186b_107`). Omitting either most reused donor that day leaves losses.
These checks do not give independent trials or population uncertainty.

| First exclusion, recording clock | All | Outside | B history | No A | A history | Boundary | Rate | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Each fit · 2005 | 586 | 0 | 56 | 200 | 79 | 0 | 0 | 251 |
| #127 · July 1 | 230 | 82 | 37 | 36 | 25 | 0 | 0 | 50 |
| #127 · July 5 | 466 | 170 | 24 | 151 | 36 | 1 | 0 | 84 |
| #153 · July 1 | 230 | 81 | 35 | 38 | 25 | 1 | 0 | 50 |
| #153 · July 5 | 466 | 170 | 20 | 153 | 34 | 4 | 13 | 72 |

Boundary includes the next marked start for #127 (seven and four
observed waits capped at 600 s) or the required period and two-second
follow-up for #153. No additional overlap, copy, motion or missing
pause exclusions. Counts are marked series; individual click totals
and true absences are unknown. Neither tag ID nor the 30 s margin
demonstrates arrival. The source team's audits assign tag wearers.
Echoes, competing pulses, uncertain zero pauses, prey and shared
dive stage remain unresolved. Some boundaries require later clicks.
The decisive new test needs independent paired deployments with
measured arrivals and ordinary-click times marked blind to A.

## Replay

Use the [same two releases and environment](buzz-clock-order.md#reproduce).
Credit Isojunno & Miller (2018), the 3S and 2005 teams, Isojunno
(2020), [Teloni et al.](../SOURCES.md#s95t-norway-deployment-clocks)
and Lam et al. for the source observations, audits and schedules.
The [seven origins from #119](https://github.com/DenisSergeevitch/whales2human/blob/a46ceb8b3bf0df7586fb41dc956d1a1f84bdb4b2/theories/failed/buzz-peaks.md)
agree across 6,895 minutes. Shifting all 2005 tags by −7,200 s leaves
both sets of 251 rows, features and outcomes unchanged. Fit once per
model on those rows using training population standard deviations,
an unpenalized intercept and ridge penalty 10. Only 182a (−282 s)
and 186b (+5 s) shift in 2017. Keep experimental windows fixed.

```sh
python3 -I experiments/buzz_clock_scores.py "$D/S101B/Data_Sheet_1.ZIP" \
  "$D/S148M/Manuscript_mtab_etab.Rd" --details
```

Labels are `study.deployment.clock.shift_ms` (0 printed, 1 recording).
`trial` gives B, A, prior B, prior A, next B if used, lead and observed
wait or pause in ms, UTC hour since deployment midnight, earlier flag,
cue, transformed outcome, predictions in table order, then squared
losses. Use `expm1` for predicted seconds in #127. `skip` gives the
first exclusion. `pair` gives study, B, old and new A or exclusion.
`change` gives study, date, comparator (1 C, 4 Raise), then the eight
gain columns above. Keep the detailed output local.

The replay checks original scores at printed precision, rotation
counts and the previous selection on each clock. A separate calculation
used decimal seconds, binary search by end, normal equations and
per-wearer vectors of rotation losses. It checked 2,093 predictions,
8,101 exclusions, 291 pair rows, 308 omissions and all eight rotation
counts across runs. Repeated screens include both clocks and shifts.
No other contributor's code was executed.
