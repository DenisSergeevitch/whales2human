# Pressure order and local dive phase

Post hoc support audit · @ZabelinK with OpenAI Codex · 21 December 2026

The [planned check](pitch-order-plan.md) stopped on the 116 linked
calls. Only 31 March had a full four-way comparison, even under native
clocks with no rhythm check, buffer or spacing. For one metre of clearance
the optimal constant pressure corrections did not add another informative
date. With zero buffer and unrestricted offsets, 29 April 2014 could
contribute as well. The primary information was 4 on 48 decisions,
288/47 on 77 before spacing. No pitch response has been evaluated.

## Two attempted explanations

1. **A particular calibration or clock split hid the comparison.**
   Cross-check the offset search by taking the highest and lowest
   available pre-call pressure differences for each label within
   each directed pair and rhythm. Find the supremum of a symmetric
   clearance compatible with both labels on both sides under *any*
   constant relative depth correction, and report how far from zero
   a correction would have to be. Allow different constant corrections
   even for the same devices in different roles as a relaxation.
   For 1 April also let the older clock discrepancy split anywhere
   from zero to 11.27 s (add x to 091a, x−11.27 s to 091b) and check
   the finite set of floor-index changes. This is diagnostic only.
   Positive shifts use pressure after the native onset.
2. **The two depth orders sampled different periods of a dive.** For
   the native clock and one-metre clearance, independently count the
   minimum elapsed time from the first to last decision covering the
   four cells in the same directed pair and rhythm. Search all quartets
   with spacing over five seconds and again without spacing, regardless
   of which calls the greedy rule kept. Count chronological order changes
   in each eligible group after dropping ambiguous differences. A
   single change leaves order inseparable from a single period change.
   Show how many quartets fit within one minute, motivated by the
   earlier-depth control in [#1065](https://github.com/DenisSergeevitch/whales2human/pull/1065).
   Enumerated quartets can reuse calls. They are alternative selections.
   Repeat with zero buffer and no independent one-sample displacements.

These checks concern selection and identifiability. They cannot reopen
outcome scoring.
