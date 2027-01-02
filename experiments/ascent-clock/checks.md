# Follow-up after the first score, 27 December 2026

At the original clock the five-second adjustment raised absolute
error from 3.00832 to 4.82192 seconds across 24 issues. Eight lacked
an acceleration flag (3.46426 to 2.99476), but all four adjusted
cases there led to the same visit and the earliest had a competing start.
Keep the [plan](plan.md) and its verdict. Before further calculations:

* Show the effect of removing that visit (090b tick 316369) and of
  intersecting the clear and start screens. Check whether B was rising
  too by requiring positive five-second speed. Show visit and issue
  counts for each. Check the same clear screen at both clock shifts.
* A pre-control may be unavailable because the conservative A cap
  precedes A onset. Count these separately from bad pressure. For
  sensitivity only, retain such links for ETA using the same capped A
  history (through the cap, with 21 s before it), excluding them from
  pre-control. Recompute the same positive-rise and depth ordering.
* Check the competing-start screen against other rows' individual
  clicks using TsTo then cumulative positive gaps up to the first
  blank or nonpositive gap, through local history ends only. Count
  other clicks from onset minus one second, and separately those
  within 2 ms of a selected prefix click reached by the same cutoff.
  Repeat without the broad conflicts. This cannot exclude masking.
