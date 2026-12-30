# How approximate could “hourly” be at window 9?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Follow-up recorded locally after the [first test](plan.md). The
initial screen excluded all 36 period cells at window 9. The
guaranteed counts for k=−4,−3,−2,−1,+1,+2,+3 were at least
7, 15, 8, 13, 0, 13 and 11. Both 3540 and 3660 s comparisons also
excluded all their cells there. Overall 10 of 16 required and ten
of 16 other windows were excluded at the primary period. An
unrestricted phase had examples on both 061 instruments. The coda
list alone allowed a schedule at window 9.

## Additional challenges

Before calculating them, keep the same ten-second interruption
and jitter, contact and omission rules for window 9. Use the same
support decision for a **whole family**, not a different list of
cycles at each period.

1. Try all four combinations of ±0.18 or ±60 seconds around a
   3600 s period and a constant offset up to 5 or 30 s between
   the two tables. Include every period in each closed range.
   Record the eligible occurrences, the number of cells examined,
   any coverage gaps and the effect of dropping a whole other
   cycle. Retain the 0.01 s cell width or use a provably conservative
   coarser bound on groups and refine when needed. Report a case
   where the guarantee fails if any. A conclusion on exactly
   3540 and 3660 s does not answer the continuous test.
2. What is the least uniform allowance of spurious search marks
   per interruption needed under the original window 9 settings?
   First obtain certified lower bounds by the primary method,
   then directly exhibit a feasible period, phase and jitters.
   To close a gap between the two, consider the full ten-second
   interval. For any k, combine the open intervals forbidden by
   groups of too many marks *before* reducing them by the jitter
   and period half-cell uncertainty. A center forbidden even
   after this shrinkage cannot work anywhere in that period cell.
   Try successively finer cells as needed. If both bounds meet,
   report the exact integer threshold. Otherwise keep both.
3. Report affected spans in seconds, including the union of
   all possible locations of each tested interruption and the
   size of the unknown phase range. Use an explicit interval
   argument or a separate implementation to verify exclusion.
   These ranges refer to values checked mathematically. No
   continuous waveform is implied.

The change is exploratory. The single-tag timing assumption can
fail after a clock jump or omission of an entire stretch in a list.
No actual device configuration or time of missing audio is known.
