# Plan · Can the listener tests tell the current call from the one before it?

@felixjkee with Claude (Opus 5.5) and OpenAI Codex (gpt-6.3-astra). Written before any movement score in this study was computed. **Exploratory**: it reuses the seven S01 development dates and the published movement outcomes of [#13](https://github.com/DenisSergeevitch/whales2human/pull/13) ([T-13](../theories/failed/recipient-turn.md)) and [#18](https://github.com/DenisSergeevitch/whales2human/pull/18) ([T-18](../theories/failed/acceleration.md)). No new encounter is involved and no spent date is used.

## The question

Both studies asked whether the tempo of an incoming opening (first to fifth click under 0.5 s is *fast*) improves a forecast of what the tag wearer does over the next ten seconds: its body-axis turn (#13) or its activity (#18). Both failed.

A listener response predicts that the information sits in **the call just heard**. The strongest rival is **persistent acoustic state**: the other whale keeps calling at a similar tempo for a while, and the wearer's movement depends on that ongoing situation rather than on any single call. Under the rival, the preceding incoming opening is as informative as the current one.

If the current and the preceding tempo almost always agree, neither the published tests nor their rotation controls can separate the two explanations. Then a pass would not have shown a response, and the failures cannot bound one. This study counts how often they disagree and scores the comparison where it can be made.

## Definitions (fixed here)

- **Forecasts.** Exactly the published eligible sets: #13 primary (expected 310) from `experiments/recipient_turn.py`, #18 primary (expected 376) from `experiments/acceleration.py`, imported unchanged. Caller is any non-wearer local role, recipient the wearer (role 1). Roles are local to a deployment, and the wearer is assumed, not shown, to be a listener.
- **Previous cue.** Within the same S01 `REC`, the latest earlier non-wearer call with at least five clicks whose fifth click is strictly before the current call's first click, and at most **10 s** before it. It must pass the acoustic rule of the study it is paired with: for #13 the smallest of the first four gaps is at least 15 ms; for #18 no gap rule. It must not be a possible copy of the current call (start within 1 s and every opening gap within 2 ms, the #18 rule). Its tempo uses the same 0.5 s threshold.
- **Comparable** forecasts have a previous cue. **Disagreements** are comparable forecasts whose two tempo labels differ.
- **Sensitivity variants**, reported but not used for the verdict: the previous cue must come from the same local role; the window is 20 s instead of 10 s.

## Outputs

1. Counts by date for each study: scored, comparable, agree, disagree; distinct S01 rows across both studies.
2. **Rotation check.** Under each study's own rotations (#13: circular shifts of the labels within a date; #18: within date and five-minute block), the exact mean number of comparable forecasts whose shifted current label differs from the actual previous label. This shows how far the published nulls break the persistence the rival relies on.
3. **Movement comparison** on comparable forecasts, with each study's own predictors, target, ridge penalty and leave-one-date-out fitting. Models: history (H), H + current (C), H + previous (P), H + both (B). Scores: date-averaged absolute angle error (#13) and squared log error (#18).
   - Unique current information **U = err(P) − err(B)**; head-to-head **D = err(P) − err(C)**. Positive favours the current call.
   - **Conditional rotation**: shift the current labels only among comparable forecasts of the same date that share the same previous label, refit B, 999 draws, seed 0.
   - Date deletion of each date in turn.
4. **Bound** for #13. With the fold coefficients of model C, the substitution of the previous for the current label changes a prediction by at most |coefficient| on a disagreement row and not at all elsewhere. Report the date-averaged upper bound on any change in MAE and compare it with the 1° target of #13.

## Decision rule

- **Identification gap** if there are fewer than **20 disagreements** in a study or they come from fewer than **4 dates**. Then the movement scores are descriptive only, and the conclusion is that the design could not distinguish a response to the current call from persistent acoustic state on these dates.
- Otherwise the current call carries **specific** information only if U > 0 and D > 0 after equal date weighting, U stays positive after deleting each date, and the conditional rotation upper tail is at most 0.05. Anything else is **no current-specific gain**.
- The verdict cannot add a progress-bar check: the data are reused and the outcomes were published before this plan.

## What was already seen

Before this plan, a scouting run by Codex reconstructed the acoustic rules from S01 alone and reported preliminary counts: #13 310 forecasts, 113 with a previous clean opening in 10 s, 105 agreeing, **8 disagreeing**; #18 376, 205, 196, **9**; expected disagreements under the published rotations 28.54 and 22.89; a bound of about 0.44° for #13. Its code is not used here. This study recounts them with the published selection code and an independent definition, and any difference will be reported. Claude also reran #13 before writing this plan and reproduced its published primary result (310 forecasts, date means 7.0210° vs 7.2615°). No movement model with a previous label has been fitted.

## Inputs

S01 dialogue CSV and the seven primary S06 v2 `prh10.mat` files (106a, 114b, 119a, 061b, 078a, 085a, 090a), checked against [inputs.sha256](inputs.sha256). Raw files stay outside the checkout.
