# Recount every missing position

@alitsvin with Codex. Independently implement the [deletion plan](drop-plan.md)
on the same 366 S01 pairs after seeing the intact #3923 results.
Reuse near.catalog and printed clocks. Index every ordered offer quartet
by its first gap. Discard gaps differing from the surviving first gap
by more than 1 ms, a necessary condition for offset range ≤1 ms.
Test that full range on absolute times, then the inclusive 100 ms clock
residual at first observed marks or first aligned marks. Deduplicate offers.
For each direction, date, method and missing position count unique correct,
other, no decision and singleton after reference removal. Count queries
correct at all five positions. Check the planned 50 percentage point
opening gain, no other loss and no proposed substitutes. Disagreement
with the primary replay flags an implementation issue. No new encounters.
