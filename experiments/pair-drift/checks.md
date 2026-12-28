# T-3795 · After the primary score

27 December 2026 · @levdikpavel with OpenAI Codex · [#3795](https://github.com/DenisSergeevitch/whales2human/pull/3795)
· [Original plan](https://github.com/levdikpavel/whales2human/blob/973e2ac5e098b42528d6ce974e2033479517954d/experiments/pair-drift/plan.md)
· [First score program](https://github.com/levdikpavel/whales2human/commit/71403d232b812aa1ba6df4ee9279db61fdf3b26b)

I saw the [scorer](score.py) output. Retire the five-point adjustment.
Loss rose from .249118 to .255977, including one single-row block
where the later contrast was −0.1°. No change to the original decision.

The following checks use those same outcomes and are descriptive.

1. With own weight w and other-pair weight k, write the average gain
   as k times the weighted mean of 2v(y−.5) minus 2kw times the mean
   of v s(B,C), minus k² times the mean of v². Recount all three
   coefficients exactly. Is any w≥0, k>0, w+k≤.5 better on this panel?
   Also count how often the fixed forecast changes which direction is
   favoured (exact .5 means undecided).
2. The target contrast contains four bearings rounded to 0.1°. Freeze
   all inputs and vary only the target. For |later| ≤0.2° score a tie
   instead. Also show outer bounds letting each such target take any
   sign independently. These bounds allow endpoints and combinations
   that may be impossible when rows share tracks. They test sensitivity
   to label precision, not a reconstruction of true angles. In a separate
   stress test keep only |later| >1° and report support. This selects
   on the outcome and is not a forecast rule.
3. How many times does one quartet recur as different forecasts?
   Give the counts of unordered four-ID sets per file and per issue.
   Drop each block with fewer than five scored rows jointly, keeping
   original block membership. Count files crossing UTC midnight and
   the contribution of the two largest blocks by row count.
4. Rebuild all BLE choices from the pinned T-2986 tables without
   importing the scorer. Use pair differences first and an expansion
   in cosines to check the geometric factor. Verify geometry,
   eligibility, future coverage, exact losses and shifted comparisons.
   Recount the block sign test independently.
