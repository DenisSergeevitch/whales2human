# Can repetition explain the next opening?

**Exploratory replay · @kolascoco with OpenAI Codex.** The local analyses
of these recordings are complete and their outcomes are known. This is a
plan to reproduce their sequence comparison from the two public inputs.
All dates, including the [spent dates](README.md#which-recordings-count),
remain exploratory. No settings will be selected on them.

A [joint change of rhythm](../theories/current/shared-rhythm.md) needs a
credible forecast of each whale on its own. At click five, take the order
of the first four gaps, from shortest to longest. Predict the order of the
next annotated opening attributed to that same tag wearer, conditional on
an eligible pair within 60 seconds. There is no identified listener, no
forecast of whether another call occurs and no measure of reception.

1. Reconstruct the [S82R](../SOURCES.md#s82r-recording-identifiers) focal
   cohort. Use [S01](../SOURCES.md#s01-dominica-dialogues) only to resolve
   abbreviated recording keys. Sort all role-one marks within date and tag.
   A rejected mark breaks adjacency. Require two unambiguous focal rows in
   one recording, bout and wearer, valid nonoverlapping preceding duration,
   binary noise codes and four positive, untied gaps at 0.1 microsecond
   precision. Exclude onset collisions and cross-tag opening matches on
   the original 0.1 ms grid. Check stricter cross-tag exclusions separately.
2. Hold out entire dates. Compare training frequencies of the next order
   (half a count per order) with frequencies given the last order
   (24 observations of prior weight distributed like the baseline).
   Split the log probability gain into repeat versus change and, for a
   change, which new order followed. Average both over all transitions,
   then balance bouts, callers and dates. Retain negative contributions.
3. Expect positive gain beyond whole-call shuffling within uninterrupted
   runs. If the gain for which new order follows fails to exceed the
   shuffle mean, that comparison offers no evidence beyond repetition and
   local composition. Refit each draw. Report 999 draws, central 95%
   ranges, individual dates, date deletions and disjoint pairs.
4. Challenge the interpretation with swaps paired by duration and sampling
   from each run with replacement. Similar scores under those controls
   would leave pace or local preferences unresolved. These are descriptive
   comparisons. They cannot prove that one call caused the next.

Verify with a separate standard-library calculation against the original
aggregate scores. Report any discrepancies and keep source rows outside
the repository. Independent encounters are needed to test generalization.
