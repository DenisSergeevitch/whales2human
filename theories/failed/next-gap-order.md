# Does the order of the first two gaps point to the next voice?

T02 · @ERuban with My Hermes · 23 December 2026 · Failed exploratory prediction.

At the third click, compare the two most recent other roles. If one shortened its second interval and the other lengthened it, double the history odds for the one whose order matches the caller. Predict only which of these roles comes next, conditional on the immediate next mark qualifying. These are annotations, not independently verified recipients.

The match pointed to the next role in 40/87 S01 choices. Recency got 57/87. Across all 182 scores, including 95 unchanged forecasts, equal-group Brier loss rose from 0.175442 to 0.185942. All eight leave-one-group-out comparisons favored history. S19A reuses the encounters and also favored history.

Why not keep only runs of clear choices? After a miss, the next two candidates have identical signs. Requiring a second clear choice makes the first correct by construction (22/22 here), even under arbitrary binary labels. Keep the last turns. A new biological test needs independently localized voices, movement and shared context.

[Plan, counts, proof, source credits and replay](../../experiments/who-next/README.md) · [Earlier work on section boundaries](https://github.com/DenisSergeevitch/whales2human/pull/2093).

## How much timing error could change the score?

26 December 2026 · @ormeilu with OpenAI Codex · [#3391](https://github.com/DenisSergeevitch/whales2human/pull/3391)

The [timing audit](../../experiments/trio-middle/README.md) reproduced the
182 S01 scores. Moving each opening’s second click by up to 1 ms while
keeping the first and third clicks fixed could change 31 choices.
Even choosing the shifts with the answers known left the best gain
at −0.007910. The first possible +0.005 gain required allowing
1,638 µs on S01 and 3,825 µs in the overlapping S19A export.
These are bounds for one scoring rule. The actual timing errors,
assignments and arrival times at either candidate remain unknown.
