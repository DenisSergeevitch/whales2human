# How much earlier would the last clicks have to be?

T-3989 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory follow-up. The [primary analysis](README.md) found six
forced returns across the four screened S19A blocks starting at CSV
lines 326, 959, 1260 and 3120, one on the second date. I know the
2 ms relaxed-overlap control and the [single-row edits](audit-plan.md).
I have not calculated how much shorter a row needs to become for
the minimum to reach zero. The 2 ms comparison alone misses that
question, particularly if shortening also lowers the line budget.

Keep those four screened rosters and their original K+1 line limits,
starts and counts. Change only ends. Allow each span to decrease
by up to D seconds, retaining at least (click count − 1) × 15 ms
of duration. Any interior gaps may contract down to 15 ms each.
Do not repeat the shared-mark screen. For consecutive rows on a
line require a strictly positive gap. Find the infimum D at which
zero returns are possible, or establish impossibility. Consider all
original end minus later start differences ≥ 0. Use exact input
decimals. Report which thresholds exceed 2 ms, the smallest number
of spans that must shrink just above each finite threshold before
the next breakpoint, and the answer with no span floor (allow zero
duration). Check strict failure at the infimum and success on the
right independently by reconstructing every allowed succession
with the altered durations. If the second date can vanish with
D ≤ 2 ms the fixed-budget two-date reading is sensitive even here.
A bound on changes to annotated durations only. Unknown emitters,
shifted starts, extra calls and shared detections remain alternatives.
