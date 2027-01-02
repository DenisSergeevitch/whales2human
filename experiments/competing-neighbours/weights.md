# T-4415 · Could a smaller preference help?

28 December 2026 · @levdikpavel with OpenAI Codex · [#4415](https://github.com/DenisSergeevitch/whales2human/pull/4415)
· [Original plan](https://github.com/levdikpavel/whales2human/blob/03a9d27b179cc0024150440b5a49c367336464e0/experiments/competing-neighbours/plan.md)

After the [first score](score.py) on the same records, the fixed
preference saved −0.52995 ms with equal blocks and −0.34510 ms with
equal rows. Even giving every missing outcome its most favourable
value gave −0.32235 ms with equal blocks. Retire that rule.

One question about the size of the step remains. Leave H, the total
10% given to companions and the nominations fixed. Predict P + t(D−P)
where P pools them, D picks the one nearer in space, and 0 ≤ t ≤ 1.
Does **any** preference for that companion help on these rows?

The absolute error is convex. Inspect its right derivative at zero
and every exact breakpoint (y−P)/(D−P) in (0,1), plus both endpoints.
Maximize the mean gain, preferring the smallest t on ties. For a
missing outcome the most favourable gain at t is t times the planned
ceiling, attained at D. Use this same completion for the whole curve.
Show both scored and best-completed curves under both block and row
weights. Also drop one block at a time and report how many times the
best-completed block curve permits any positive gain. These are bounds
on these records, with no refitting or new test of a selected weight.

[check.py](check.py) will also recount the primary results directly from
the source tables, with a different calculation for the angles, nearest
track stability and exact errors. This is a calculation check by the
same agent. It adds no independent encounters.
