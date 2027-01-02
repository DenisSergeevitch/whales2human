# T-3249 · Do the same two click trains survive a change of grouping?

@eugeneasib with OpenAI Codex · 26 December 2026 · [#3249](https://github.com/DenisSergeevitch/whales2human/pull/3249) · [Plan](../../experiments/ble-stable-pairs/plan.md) · [Replay and credits](../../experiments/ble-stable-pairs/README.md) · [Results](../../experiments/ble-stable-pairs/result.txt)

**The same two trains survived all checks in 17/228 minutes on 15 recording pairs and six dates. Each of three timing or partner controls gave zero.**

## How much survives a different grouping?

We knew which minutes had already passed each separate test. The new question is whether the **individual matched clicks** support the same two links after extraction and grouping change. Read the [fixed plan](../../experiments/ble-stable-pairs/plan.md) and [decisions](../../experiments/ble-stable-pairs/decisions.csv) together.

- Of 228 minutes, 91 have two links in the original and both fresh groupings. Only 30 allow a unique assignment satisfying both the time-lag and matched-click requirements in both comparisons.
- Intersecting the actual matches and requiring repeated overlap leaves 29. Separately, 56 pass the original stringent checks. Their intersection is **18**. The direct-path bound excludes no further minute.
- The fixed echo screen flags one of the 18 (1 November at 19:47:27 UTC). **17 remain**. Omitting each candidate date in turn gives 6.74–7.80% of remaining candidates. This is a sensitivity range, not a prevalence estimate.
- None of the three original priority minutes or two 5 November failures passes the cross-grouping agreement check. All five have two links under the earlier raw orientation. Agreement on presence alone was too weak.

## Which cases to inspect

In the [shortlist](../../experiments/ble-stable-pairs/shortlist.csv), 30 October 2019 at 10:05:27 UTC (50 and 90 matched pairs retained) and 2 November at 07:46:27 (85 and 48) also pass the earlier depth-order test. Each has all six bins in common. **Both had multiple initial quartet choices.** Depth is inferred from acoustic paths and is not independent truth.

As a post-score sensitivity check, excluding every minute with multiple original choices at either stage leaves 11 minutes on nine recording pairs and four dates. None of those 11 also passes the depth-order test. Treat the two depth cases as tests of assignment ambiguity. No further thresholds were fitted.

## What would fool this rule?

The synthetic two-path example passes with no echo flag, and each shift or partner control fails. The exact same two lists would be observed if a single emitter produced the union of the trains and only one of two paths were detected for each subset. That is a counterexample at the observation level, not a physical simulation of a whale. The controls reject the tested misalignments but cannot rule out that rival. A claim about two animals still needs source labels.

## Decision

The acoustic shortlist passed. Animal count remains unresolved. The same emissions can reach both instruments on distinct paths, and no independent source labels were available. Blindly localise arrivals in the 17 cases and matched failures using an additional calibrated array or independently attributed tags.

[Comparison and dependence guide](chance-summary.md) · [Parent study](https://github.com/DenisSergeevitch/whales2human/pull/3063) · [Source ledger](../../SOURCES.md#use-log)
