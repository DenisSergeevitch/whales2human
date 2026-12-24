# Is the number of crops the limiting factor?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory follow-up
to the [deadline test](warning-deadlines-plan.md) `c0ce58da`.

We already know the result on [S04](../SOURCES.md#s04-may-recordings):
only 2/10 warned returns have both picks by onset, 1/11 at 250 ms
lead. Even perfect detections in the published windows give those
same counts. We know the slot counts and the one two-cue case.
We have not searched for alternative completion times.

**Prediction.** On each of the five clips, one schedule with at most
as many three-second windows as [#296](https://github.com/DenisSergeevitch/whales2human/pull/296)
exported on that clip could supply every original warning in
[#466](https://github.com/DenisSergeevitch/whales2human/pull/466) on
May 23 at **both** cutoffs, with perfect detections. Failure on one
slot or a budget overrun on one sheet defeats this prediction. Test
the 127 + 125 warned slots jointly, including the actual events.

1. Keep each decision deadline, role and mark fixed. Give the
   scheduler the outcomes. For each slot choose any qualifying A
   row. Require its latest mark and any earlier one on that row,
   allowing a different window for each. A window `[e−3,e)` must
   start at or after file time zero and finish by that slot's cutoff.
   No padding, no processing delay. Continuous clock on the same
   nanosecond grid as the first check. The original annotation
   bounds in #466 imply we need no audio beyond the last mark.
2. Minimize the number of window completions per sheet. For a mark
   at x with deadline d, allowed completion times are `(x,x+3]`
   intersected with `[3,d]` in seconds. Merge touching alternatives
   for earlier marks. For disjoint alternatives or several eligible
   rows, check each choice. Use earliest right endpoints to cover
   intervals; a set of pairwise disjoint intervals gives the lower
   bound. Report impossible slots separately and solve for all
   individually feasible ones. Recheck coverage and minima separately.
3. Compare with a fixed schedule independent of click times: start
   at zero, tile adjacent 3 s windows up to the per-sheet budget.
   Count coverage only from those finished by each deadline. Show
   per-clip budgets, full and partial coverage, return counts, effects
   of omitting a clip, and any schedule failures. No rescoring real
   detections on windows we do not have.

The optimized schedule uses the answers, and even the budget is
file-specific. This distinguishes physical window duration and count
from placement. It does not evaluate streaming recognition or identity.
