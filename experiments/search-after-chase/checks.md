# Secondary checks, 27 December 2026

After the frozen run, MSE context → update was 22.285313 → 22.039456
on 59 returns and 16.672174 → 17.394066 on 168. The July 5 loss
survived every single hour deletion. Keep the failed verdict.

1. Does July 5 just need a smaller shift? Hold forecasts fixed. For
   each date, minimize the graded squared error over **every** common
   nonnegative step s, clipping context + sign × s to [0,15]. Check
   0, 15, every clipping point and each quadratic vertex in its own
   interval. All larger steps give the same predictions as 15. This
   uses outcomes and is a bound only. Also show the fraction of cases
   improved by the original step and errors by direction of update.
2. How much time was there to act at the published boundary? Count
   graded starts strictly more than 0 and at least 1 s after issue.
   Score the fixed updates on the latter, as a diagnostic conditional
   on future survival. Check if these dates tell different stories
   when even a one-second marking delay would leave the return ahead
   or exactly at recognition. Check selection by separating returns
   strictly after that delay as well. This cannot validate real-time
   availability.
