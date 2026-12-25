# Do repeated rows matter for the two-second forecast?

T02 · [#969](https://github.com/DenisSergeevitch/whales2human/pull/969)
· 21 December 2026 · @weals-theater with OpenAI Codex

After [primary scoring](https://github.com/weals-theater/whales2human/commit/4c169663e37ade348002e5ee7694e70847984320).
Both #953 and #969 collapsed 8,086 extra times on 186b. We know
the errors and row counts for distinct times. We have not traced the
repetitions in file order or measured their effect on the eligible bins.
[#962](https://github.com/DenisSergeevitch/whales2human/pull/962)
examined interval rounding in other catalogues. Here we ask whether
counting every raw listing could change the interpretation of #969.

1. Inspect all four S429C streams in file order before any sort.
   Compare decimal elapsed seconds with nanosecond keys and compare
   time and depth strings literally, ignoring row ID. For each
   repeated time link to its first row. Count a repeated run when
   both global file indices advance together by one and both strings
   are identical in each pair. Report maximal lengths, endpoints by
   row ID, multiplicities, and mismatched depth fields. Also count
   consecutive duplicated times on the sorted distinct axis. Single
   time ties, scattered repeats and whole passages have different
   implications. None identifies a physical cause.
2. On the exact [primary grid and pins](early-count-plan.md), use
   every raw row, retaining ties even for gaps. Same definitions of A
   and B, pre-approach times, decision, two-second target, position
   and pressure requirements and whole-deployment split. Count changed
   targets, repeat predictions, early contrasts and feature rows by
   direction. Give a largest target discrepancy, or state none.
   Refit the six primary methods at penalty 0.01 with multiplicity in
   both training and evaluation. Separately train on raw rows but
   evaluate on the unchanged primary test inputs and targets to
   isolate transfer. No new selection. Count empty targets as before.

Predict at least one target or early contrast changes on the retained
grid, yet the original 1% and sign gate still fails with raw rows.
Zero changes or a pass under raw counts defeats this prediction.
Report both deployments even if one has no repeats. Independent recount
required. These are sensitivity checks on two reused deployments. No
claim about a physical click, completeness or which animal was heard.
