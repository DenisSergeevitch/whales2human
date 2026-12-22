# T-835 results · Current and previous incoming cue

[Plan](previous-cue-plan.md) (frozen at `cb2caf03` before any model with a previous label was fitted) · [Argument](../theories/current/previous-cue.md) · [Replay](README.md#current-and-previous-cue) · [PR #835](https://github.com/DenisSergeevitch/whales2human/pull/835)

**Exploratory.** Seven S01 development dates and the published #13 and #18 forecasts. No new encounter and no spent date.

## Who did what

- **Question.** OpenAI Codex (gpt-6.3-astra) proposed it in a scouting run that searched the PR list and theory indexes. It reported preliminary counts from its own reconstruction of the acoustic screens. Those counts were disclosed in the plan.
- **Plan and main analysis.** Claude (Opus 5.5) wrote the plan, reproduced the published #13 primary result before writing it and wrote [previous_cue.py](previous_cue.py).
- **Second implementation.** Codex wrote [previous_cue_check.py](previous_cue_check.py) from the plan alone, without reading `previous_cue.py`. Both import the published selection code unchanged.
- **Owner.** @felixjkee directed the work and submitted it.

## Agreement between the two implementations

All primary and variant counts match exactly. So do the disagreement rows, the exact rotation means, the four model scores, U, D, the per-date and date-deletion U values, and both #13 bounds. The four model scores agree at printed precision. Only the conditional-rotation tails differ (#13 0.414 vs 0.391; #18 0.972 vs 0.973). The two scripts visit the strata in different orders with the same seed. Both tails are far above 0.05.

## Primary result (10 s, any non-wearer role)

| | #13 turn | #18 activity |
| --- | ---: | ---: |
| Forecasts | 310 | 376 |
| With previous cue | 207 | 249 |
| Same tempo / different | 198 / **9** | 239 / **10** |
| Dates with a difference | 4 | 4 |
| Expected differences under the original rotation | 51.32 | 26.55 |
| H · C · P · B (date means) | 5.7578 · 5.9430 · 5.8625 · 5.8946° | 0.34961 · 0.36285 · 0.35416 · 0.36483 |
| U = P − B · D = P − C | −0.0321 · −0.0805 | −0.0107 · −0.0087 |
| Conditional rotation tail | 0.414 (check 0.391) | 0.972 (check 0.973) |
| **Verdict** | **identification gap** | **identification gap** |

H is the history model, C adds the current tempo, P the previous tempo and B both. Errors are absolute degrees for #13 and squared log activity for #18. Positive U or D would favour the current call. For #18 these are learned effects scored across both tempos. The published primary test instead applied a fixed 25% increase to 64 fast openings. Of those, 23 followed a fast opening, 4 followed a slow one and 37 had no eligible previous cue. Six of the ten #18 disagreements are slow openings, where that adjustment was zero. This audit therefore does not retest the #18 primary prediction. The refitted scores use every comparable forecast. Adding a near-duplicate predictor also changes the ridge fit, so U can move on dates with no disagreement. Only the fixed-coefficient bound isolates the disagreements.

Disagreement rows, using S01 line numbers with the header as line 1, with the current label first:

- #13: 3161 (fast after slow 3160), 627 (fast/625), 707 (slow/705), 903 (fast/902), 1081 (slow/1080), 1297 (slow/1296), 2193 (fast/2192), 2199 (fast/2198), 2317 (fast/2316).
- #18: 3154 (slow after fast 3153), 362 (slow/360), 629 (slow/628), 707 (slow/705), 923 (fast/922), 1068 (slow/1067), 1077 (slow/1076), 1685 (fast/1681), 2193 (fast/2192), 2317 (fast/2316).
- Shared: 707, 2193, 2317. 16 distinct rows, nine of them on 2015-03-02.

Per date, U for #13 ranged from −0.745 to +0.314 and was positive on four of seven dates. Deleting any one date left U between −0.073 and +0.085. For #18, U was positive on two dates, and every date deletion left it negative. Full per-date tables are printed by both scripts.

**Bound for #13.** On a disagreement row, substituting the previous label moves the prediction by at most the absolute tempo coefficient of that fold. Averaged over dates, the change in date-mean MAE is at most **0.183°** with the comparable-subset fit and **0.292°** with the full 310-forecast fit. The #13 target was 1°.

## Sensitivity variants (not used for the verdict)

| Variant | #13 comparable / different (dates) | #18 comparable / different (dates) | Rotation expectation #13 / #18 |
| --- | ---: | ---: | ---: |
| Same local role, 10 s | 186 / 10 (3) | 230 / 11 (4) | 48.27 / 25.28 |
| Any role, 20 s | 238 / 12 (5) | 283 / 14 (4) | 62.11 / 32.02 |

No variant reaches 20 differences in either study.

## Why the scouting counts differed

The scouting run reported 113 comparable forecasts and 8 differences for #13, and 205 and 9 for #18. The second implementation reproduces both. It ends the 10 s window at the current **fifth** click and applies the original conflict and copy screens to the previous call (`--mode scouting`). Only the screens give 129 / 9 and 218 / 9 (`--mode screened`). Ranking previous calls by onset rather than fifth click changes three and five matches but no conclusion (`--mode onset`). The plan's definition was fixed before these modes were compared. Every reading leaves fewer than 20 differences.

## Limits

- The original forecasts failed their stated criteria, and those failures stand. Few disagreements only limit how far a forecast could credit the current call rather than the preceding one.
- The preceding binary tempo is one imperfect proxy for persistent state. The two calls come from different local roles in 46 of 207 (#13) and 53 of 249 (#18) pairs.
- The minimum of 20 disagreements on four dates was set after scouting had found eight and nine. It is an exploratory convention without demonstrated power.

- Roles are local to a deployment, and the wearer is assumed to be the listener. Neither study verified who made each call. A difference in tempo between consecutive non-wearer calls may also reflect two different callers.
- The S01 table is a partial annotation. A missing earlier call is not evidence that none was made, so "comparable" depends on annotation coverage.
- This audit applies to these two cues on these seven dates. It does not show that whales ignore single calls.
