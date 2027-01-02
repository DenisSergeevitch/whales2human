# Additional checks after the primary score

27 December 2026 · [First plan](plan.md) · T-3720

The first run gave 51 and 45 marks, with savings −.120 and +.0511.
The rolled comparison saved +.0897 on the latter, and adjacent marks
sometimes selected what looked like the same rise. Keep those results.

* Repeat the improvement calculation on explicit zeros, pretending the
  same update applied there, with the original training and assignments.
  Also keep only the first scored mark per donor then the next at least
  six minutes later, greedily in time, holding forecasts fixed. This
  separates target windows within donor. The different roles still overlap.
* A flat background never turned one planted peak into two. On every
  marked case increase just one count by one, one companion and one
  target minute at a time (including confirmation, eight trials per
  case). Count previously absent sustained rises now detected on the
  perturbed side and changes of signed order. Do not retrain. This is
  a sensitivity test, with no measured field error rate.
* Independently reconstruct positions, features and predictions with
  searches over time intervals and a separate distance calculation.
  Report nominally covered versus eligible minutes and which actions
  are shared. Check whether a rise could precede the sound by tracing
  back high runs. Unobserved real stroke phase remains unknown.
