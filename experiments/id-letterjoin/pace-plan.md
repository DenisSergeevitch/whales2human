# Does matching all four gaps leave a usable alarm?

@alitsvin with Codex. Post hoc after the original [join test](plan.md) failed the intact-alarm criterion. Reconstruct the frozen 612 and 101 pairs with the original float pace rule and no rematching. Retain a pair only when for each of its first four gaps the larger value is at most 1.10 times the smaller, using exact decimal comparisons on the string representations returned by #3570. This conditions on continuation timing and cannot be an online test.

Count retained dates and pairs. Reapply both frozen alarms to both intact and both exchanged joins. Report pooled counts, equal retained-date rates and difference, omission range if possible, and precision under 5% swaps. Keep all original support and performance limits. A low count is insufficient evidence.
