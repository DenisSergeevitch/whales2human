# Refit without each date and allow time for detection

Post hoc checks. On 21 December [the planned comparison](clicks-so-far-plan.md)
gave Prefix +0.018252 vs M1 and +0.000071 vs wearer history. On reuse
it trailed Start by 0.024062. These scores and the failed verdict stand.
The independent solver puts the small wearer comparison within the
0.001 verification tolerance. Dropping 26 March from the held-out
average alone changes the sign relative to M1.

- For each development date delete it from **training as well as
  scoring**. Refit on five of the remaining dates, test on the sixth,
  rotating as before. Also fit on the six retained dates for reuse.
  Recompute Prefix gains over M1, M0 and Start. Show ranges and signs,
  especially whether removing the smallest date changes the conclusion.
- As in [#917](https://github.com/DenisSergeevitch/whales2human/pull/917),
  try a 100 ms margin. At the original t allow A starts and clicks
  strictly before t−100 ms only. Keep ages referenced to t, including
  the 250 ms timeout, and count A starts in [t−30 s, t−100 ms).
  Refit M1, Prefix, Start and M0 on the full splits. Expect less
  advantage if nearly simultaneous starts matter. B, labels, the
  risk grid and selection remain granted.
- Both diagnostics use fixed models on reused observations. No new
  test threshold or null. Date deletion is a sensitivity range, not
  an interval from independent animals.
