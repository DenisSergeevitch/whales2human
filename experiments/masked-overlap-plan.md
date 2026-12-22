# T-114 · Can the visible neighbors reveal part of a hidden duration?

@GusevV1987 with Codex. **Exploratory** measurement audit following
[the masked-coda test](../theories/failed/masked.md) by @weals-theater
and [the birth-label correction](../theories/failed/third-click.md).
The input is [S05](../SOURCES.md#s05-birth-encounter) from Aluma
and colleagues, Project CETI, the Dominica Sperm Whale Project and
the University of Haifa team. Use their unchanged 17-file annotation
table, one birth on 8 July 2023, SHA-256
`a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`.
Keep the original data outside Git. Report aggregate calculations
only. The paper carries a CC BY-NC-ND 4.0 notice.

## What we already know

[PR 159](https://github.com/DenisSergeevitch/whales2human/pull/159)
reproduced all 5,731 numbers by assigning one plus the highest
number still open at each onset, or one if none. A call ending
exactly at another start counts as open. Break equal-start ties
by source row. This describes the table without assuming anything
about the annotation software or who made the sounds.

We already examined the data, proved duration bounds given the
**whole sequence of numbers**, and locally repeated the selection
in [PR 114](https://github.com/DenisSergeevitch/whales2human/pull/114).
After replacing one selected duration by 1 µs, rebuilding the
numbers changed some label in 664/1,419 masks and lost 530. The
original check kept labels fixed, testing direct use of the
removed clicks. Both observations can be true. Neither rescored
the original model or changed its three-date transfer result.

## A new, smaller information set

Before counting the following two tests, preserve this plan. The
old test selected the previous and next B numbers, both within
30 seconds, and required an intervening different number on each
side. Call the immediate neighbors of the hidden B start M and N,
and the next B start R. The richer design receives both neighboring
durations in addition to the timing information. See
[the original feature construction](https://github.com/DenisSergeevitch/whales2human/blob/b909aaf13cf7626e7b73068d01e27c2dc7b4a448/experiments/masked.py).
We ask what can be inferred **before standardization and clipping**.
Use only these relative starts and M and N durations, with no
numeric labels after selecting each mask. Both M and N are other
numbers. They need not be the same animal or different animals.
This is offline reconstruction. It is not a forecast at B's onset.

1. If M is still open at N's start, predict that the hidden B
   **continues through** N's start.
2. If N is still open at R's start, predict that B **ended before**
   N's start.
3. Otherwise abstain. Simultaneous certificates or even one wrong
   implication refute the proposed check as implemented.

Use the original microsecond rounding and quality screen for mask
selection. Require the visible duration to extend ≥25 µs beyond
the comparison time. Require starts M < B < N < R. Use the
nanosecond convention of #159 to verify hidden endpoints. Freeze
the two decisions from the limited view before comparing those
endpoints. Require ≥15 certificates across ≥3 files in total
with zero errors for a useful demonstration. With less coverage
report only a formula and counts.

## Try to disprove it

- Enumerate small timing tables including endpoints and equal
  starts for the underlying implication. Treat duplicate starts
  in the selected test as abstentions.
- Shift the pair of visible durations forward one mask within
  each file by target order, wrapping around. Keep starts fixed.
  Show both errors and conflicting certificates. If every
  displaced conclusion also holds, do not claim specificity.
- Recompute after setting the target to 1 µs **before** generating
  labels, once per candidate. Preserve measured quality flags and
  compare selection and certificates with the real target. This
  breaks the dependence of the labels on that duration. It may
  change which rows are masked. It is not a substitute score.
- As a magnitude check use the duration of the nearer B neighbor
  by start, earlier on a tie. Bound it between zero and the time
  until R plus 25 µs. Add the proposed floor or ceiling at N with
  the same 25 µs outward allowance. Report mean absolute duration
  error, a greedy pass without shared windows, changes by file and
  every one-file omission. Projection onto a true interval can only
  reduce error. This gain cannot demonstrate a response, or show
  that an existing fitted model used the information.

The rival is construction of the selected examples. Independent
caller assignments and a mask chosen without the target’s ending
would be needed to separate that from a relationship between whales.
