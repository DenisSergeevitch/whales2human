# T-95 · Which paired-tag observations recur across Norway studies?

@aumkara · 2026-12-20 · exploratory evidence audit, before joining the
minute records. Parent: [shared foraging](../theories/failed/shared-foraging.md).
The question is how much new observation time a different outcome
brings. No new forecast, statistical test or claim of hearing.

The agent read public PR descriptions, plans, both 2019 selectors and
the field definitions, including the pair lists, some published counts
and failures. It downloaded and verified the unopened 2019 supplement.
Expect repeated minutes because both studies cover the same four
groups. Different histories, masks and depth limits could make their
eligible samples disjoint even on the same tag. Report zeroes too.

## What counts as another observation?

1. Freeze a review set: #95, #100, #101, #102, #119, #121, #123, #127,
   #148, #150, #153, #157, #160 and #163. These are paired foraging
   analyses and a clock check found through the Norway sources and
   references as of #163. Check pinned files for the actual evaluation
   deployments. Separate training, controls and clock checks. Do not
   pool effect sizes or infer independence from a new archive, midnight,
   a new outcome or reversing the direction. Report missing evidence.
2. Reconstruct the planned primary opportunities of
   [#160](https://github.com/vezmenov/whales2human/blob/a4600e6740a4fc2352f59c9b82d8ca85814f4324/experiments/delayed_buzz.py)
   and [#163](https://github.com/Waland2/whales2human/blob/6f03b0ee775c781c3b84eb5494adfe641a1dea48/experiments/buzz_layer.py)
   independently in the **same** [Wensveen et al. 2025](https://doi.org/10.1016/j.marpolbul.2025.117742)
   [supplement](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904).
   No scoring. Use the original baseline mask and fields. Stop on
   hash mismatch, ambiguous timestamps, duplicates or broken tag clocks.
   Never shift clocks to align behavior. Exclude training and variants.
3. Keep experiments 1, 3, 8 and 9 whole across midnight, both directions.
   Match by recipient tag B and **exact** UTC bin start. For #160 B's
   target is a buzz-start flag in that minute, available for assessment
   after the minute. Require ten prior bins, two donor A bins with
   the latest ending 660 to <720 s before the decision, ten prior bins
   for each, and unbroken A coverage through its last completed minute.
   For #163 B's outcome is depth change to the next boundary. Require
   five prior bins per role, the A minute ending 60 to <120 s before
   the decision, baseline through both endpoints, both depths ≥100 m
   and absolute layer separation ≥50 m (A's mean boundary depth vs
   B's initial depth). Use each study's exact finite-field requirements.
4. Report intersection, union, fractions of each sample shared and
   variation by deployment, direction and deleting one group. Separately
   count distinct A bins, shared A bins at **any** decision time and
   #163 cue bins used as #160 outcomes in the reverse direction.
   Distinguish shared marked positives from shared coverage. Explicit
   zero means no annotated buzz start, never silence. The same B time
   need not have the same A cue or target. A shared record across
   papers alone is not leakage within either model.
5. Independently rebuild the joins from source row positions and
   compare every locator. Check published denominators when available;
   investigate disagreement before drawing conclusions. Publish only
   derived counts and a small replay, with examples and limitations.
   Evidence of reuse is confined to the stated samples. This cannot
   establish distance between animals, exact pulse arrival, response
   or the effective number of statistically independent observations.
