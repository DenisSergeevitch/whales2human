# Which voice gets its own category?

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · 2026-12-21 · @ZabelinK with OpenAI Codex · exploratory

## Question

Take the marked calls in a tag recording. Single out the wearer and pool all other voices. At the end of each occupied 100 ms cell, predict the delay and category of the next marked start through ten seconds. A new cell can contain only the single track, only pooled tracks, or both. Include a fourth outcome for no further mark within this episode. It can reflect a recording boundary.

One fitted comparison reallocates category probability across delays while holding the marginal forecasts fixed. It changes the penalty on coefficients the model already has. Would the gain survive giving a **different whole track** the single category, keeping the coefficients fixed and rebuilding every history?

## History and decision

This is a release plan after exploratory work. The seven later dates have been used repeatedly. We tried a forecast based on the order of earlier switches. It gained on these dates but lost on two May dates. We then looked at predicting how the categories are distributed across delays. Changing regularization alone gave much of the gain of adding interactions. We examined many other time groupings. The .5 and 2 s cuts below were in the earlier timing fit. They are selected in the larger sense of having seen test results. No generalization claim.

The separate local plan before the track reassignment fixed a positive average across uniform choices on the later and alternate views, also dropping one date at a time. It set a stronger criterion of a positive mean for every assignment on the main view. After finding that the stronger criterion passed, we examined sections with two and three choices, moved the clock and tested every single-date deletion against adverse assignments. We already know that the nominal average can conceal losses in the three-choice sections and that alternate origins can matter. All comparisons are retrospective. Preserve failures and do not infer that the most favorable assignment is correct.

## Comparison

* Use the pinned [S19A](../SOURCES.md#s19a-retagged-deployment) table with dates from [S01](../SOURCES.md#s01-dominica-dialogues). Earlier tags 106a, 114b, 119a, 061b, 078a, 085a and 090b. Keep starts strictly before seconds 30625, 23360, 33440, 26800, 35570, 34230 and 32455 respectively. Later tags 091a, 097a, 100a, 103a, 115b, 133a, 134a. Replace 091a and 100a with 091b and 100b for the alternate view, never add them. Also check 200 ms cells.
* Use assigned rows. Keep each complete local Whale number together within a tag and restored REC. Choose one number for the single role independently in every section with a recorded wearer. Leave sections without a wearer unchanged. Keep all issue cells and their weights, including mixed, singleton and last cells. No cross-section identity assumed. A reassignment uses the complete recording and is a stress test. It is not a real-time caller classifier.
* Compare the same two fitted rules at each issue. Change only how strongly to penalize the single-category logits over three groups of possible delays. Restore the original single-category probability integrated over delays. Leave the mixed, no-mark and delay probabilities alone. Score the observed outcome by the difference in natural log probabilities. Average within dates, then give dates equal weight. The sharp worst case adds each section’s minimum contribution because the issue counts do not depend on the assignment.
* Short intervals can be too short to restart the preceding coda. Annotation can also separate overlapping calls by construction. Pooling lets two local numbers look like a repeat. Check rapid links and distinguish contributions to the overall mean from averages within subsets. Unknown coverage, missed calls, extra tracks and duplicate marks make the role labels uncertain. There is no identified listener or test of comprehension.
