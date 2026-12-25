# Timing decisions

1. [First plan](https://github.com/artkruglov/whales2human/commit/b53a38cb074cb90fdaf480efc8818ce06063863a)
   before accessing rows. The [first scorer](https://github.com/artkruglov/whales2human/commit/6274b9145b07a2d4ecbdbb524c2f5b23971182b5)
   fixes both grids, all parameters and a seed of 1006. Rotations include
   zero. The code passed synthetic clock, missingness and outcome checks.
2. S148M leave-one-group-out, 1,214 windows. Average squared error
   .23306535 for zero, .23515093 for B, .24178396 for context and
   .24185917 with A's buzz. Gains +.00053481, +.00358407, −.00434452.
   The 1 July improvement did not survive the grid shift. Even the best
   common positive weight saves only .0885% on average against context.
   Keep the planned transfer for a test on separate deployment groups.
3. **Supplement after development, before transfer.** The zero forecast
   beat context on all three earlier groups. Does the same cue residual
   help that simpler starting point? Change only the starting prediction
   from context to zero, retaining q from both histories and weight .10.
   Compare to zero, also bound the gain over all nonnegative weights.
   This diagnostic uses exactly the same primary windows. It cannot
   replace the original forecast, change its decision or earn a discovery.
4. [Supplement](https://github.com/artkruglov/whales2human/commit/e319979cbb64255ac27904fb69e3e4664804c8e9)
   saved .00039151 over zero in development, by group +.00037145,
   +.00413486 and −.00333177. Its best weight could save .00048427.
   The original output was unchanged. The separate checker first
   skipped index 5 on the odd grid and flagged leftover forecasts.
   Start at 5 on odd, 6 on even. It now reproduces all 2,435 earlier
   predictions within 1e-9, including the 1,214 primary windows. No
   scorer change. Freeze both calculations here for the 2019 test.
5. [Transfer freeze](https://github.com/artkruglov/whales2human/commit/35d0b6dd0287a0020d7f6729c4e00dfa9b4ba5a9).
   The 1,423 primary windows gave a loss increase of .00156587 and
   no pair improved. The zero diagnostic also lost (.00193906).
   The complementary 1,436 windows gave a gain of .00221169. The
   independent calculation matched all 2,859 forecasts. Retire the rule.
6. **After transfer.** The sign changed when we started one minute
   later. How much freedom does the arbitrary starting minute give?
   Use only the saved predictions. Enumerate both starting choices
   for each of the eight 2019 recipients, one choice per tag for its
   entire deployment. Recompute the equal-pair gain and its maximum
   over a common nonnegative weight. Report the full range, the number
   with three improving pairs and the number reaching 1% at .10 and
   at their best weight. Show the odd result without 259 and the mean
   of both grid scores. No selection of a replacement grid or refit.
7. All 256 starting choices failed to improve three pairs at .10,
   though four reached 1% on average. Seventeen could reach 1% with
   a different weight. As a final post hoc check, bound the best
   gain consistent with helping three pairs when allowing **both**
   changes at once. These are sensitivity calculations on fixed
   forecasts. No new observations or threshold changes.
8. Allowing three pairs to improve bounded the relative saving at
   0.980894%. A separate calculation using the first weight to reach
   1% in each combination found zero that also helped three pairs.
   [Report](../../theories/failed/buzz-timing.md) · [replay](../README.md#which-minute-has-a-buzz-start).

## Coverage

All dates are starts of deployment overlap. Read exclusions left to
right from the primary grid. Each possible recipient contributes one
candidate every two minutes. Histories fail on insufficient time, masks
or missing fields. A must supply its five minutes through the cue and
a depth reading at the end. B needs the same history through the
prediction boundary and two covered outcome minutes. Follow-up losses
here are all at an edge or outside baseline. Zero unknown target flags
remained after those screens.

| Group | All tag minutes | Even starts | B history failed | B under 20 m | No eligible A | B follow-up lost | Scored | B with no start in last 3 min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 · 2005-07-18 | 3,110 | 1,556 | 251 | 442 | 64 | 1 | 798 | 467 |
| 182 · 2017-07-01 | 1,951 | 976 | 622 | 151 | 0 | 1 | 202 | 114 |
| 186 · 2017-07-05 | 1,834 | 917 | 382 | 99 | 221 | 1 | 214 | 121 |
| 241 · 2019-08-29 | 2,660 | 1,330 | 313 | 338 | 35 | 6 | 638 | 223 |
| 245 · 2019-09-02 | 2,848 | 1,425 | 266 | 348 | 574 | 5 | 232 | 126 |
| 255 · 2019-09-12 | 1,551 | 776 | 123 | 180 | 110 | 1 | 362 | 157 |
| 259 · 2019-09-16 | 1,715 | 858 | 192 | 157 | 317 | 1 | 191 | 45 |

Before screening there were 486 missing start flags in
[S148M](../../SOURCES.md#s148m-norwegian-minute-records) and 213 in
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). We used the
former team's Baseline session and the latter's fitBool_baseline mask
on both tags. The latter can include time after exposure. When the
trio offered a second eligible caller, we chose the most recent
completed cue, then tag name. This discarded 631 extra candidates
before checking follow-up. Every scored primary
window has a distinct A minute within its group. B histories can
overlap and a recipient can also supply cues in the reverse direction.

## Both directions on the four later pairs

Lag measures time from the end of the A minute to the forecast.
Positive gain means lower squared error. The direction labels use
the deployment suffixes in [T-368](../buzz-direction/README.md).

| A → B | Lag in seconds | Windows | Gain |
| --- | ---: | ---: | ---: |
| 241b → 241a | 35 | 320 | −.001155 |
| 241a → 241b | 85 | 318 | −.001001 |
| 245a → 244a | 66.2 | 116 | −.005097 |
| 244a → 245a | 53.8 | 116 | −.001667 |
| 255c → 255b | 43.2 | 183 | −.001460 |
| 255b → 255c | 76.8 | 179 | −.001993 |
| 259b → 259a | 36 | 95 | +.009977 |
| 259a → 259b | 84 | 96 | −.010031 |
