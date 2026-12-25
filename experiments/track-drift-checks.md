# What did the forced error change?

Post hoc on the same S04 data. The [planned](track-drift-plan.md)
four-target test kept 86/127 starts. A forced first mistake cost
25 extra errors in 84 pairs, or 11 with frozen acoustic references.
Five windows lost all three subsequent assignments. These totals
and all four-step predictions were seen. Keep the verdict unchanged.

- Separate the first update of the two clocks from that of the two
  acoustic templates. Use the correct row for one update and the
  wrong one for the other, then feed back each autonomous prediction
  to both. Compare both hybrid losses against correct insertion.
  Do not assume the losses add. List the five extreme cases.
- Restrict to genuine initial mistakes of the unmodified tracker
  among the 84. How much of the induced cost actually falls there?
  Tabulate separately the 41 starts omitted for long follow-up,
  using only the initial decision there. Recount first-step hits by
  recording date for omitted versus included cases, and retain
  the initial 127 denominator. No claim beyond available marks.
- Among complete windows check sensitivity to clipping and noise
  using #636's quality screen on all eight marks. Require absolute
  raw level <.999 of full scale within ±3 ms and peak at least
  five times the SD from 20 to 5 ms before each mark.
