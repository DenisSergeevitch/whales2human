# Which change breaks signed prediction?

@alitsvin with Codex. Use every [#3118](../recheck-shared-echo-path/plan.md)
donor pair and the [alignment plan](plan.md) unchanged, including fixed-panel
thresholds excluding both components. Cross two switches on the **drift**
noise draws for both candidates. Shift channels by (12,6) samples on click
three and (24,12) on four, or leave them alone. Reverse channel zero on
click four or leave its sign. Apply before normalization and noise as in
the parent. Verify both switches together reproduce all original drift
arrays exactly. Neither switch still uses drift noise.

Compare filtered aligned, signed shared and unfiltered relaxed wins (half
ties within 1e-10), echo calls and replacement calls across the four cells.
Report paired wins gained and lost vs neither switch and the range of
credit changes omitting each component in either role. Count invalid cases
as failures. These are dependent synthetic diagnostics on spent patches.
No biological attribution or independent replication.
