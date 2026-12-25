# Date parsing correction and an interval check

21 December 2026 · T-885 · exploratory amendment before rerunning

The first screen and both initial challenge readers recognized
day/month/year but missed day-month-year in S01. This excluded
245 rows with six or more clicks before gap validation. Normalize
both formats for every comparison. Keep only real calendar dates,
so eight S02 rows with only a year cannot enter. Preserve the old
scores separately. The positive-gap and other planned tests stand.

We already saw the slash-only analysis. The donor benchmark won
on both archives (.099056 vs .122960, .145148 vs .151717). The
stronger fit lost its gain in Dominica. Row 6543 has a very short
fourth gap (2.9 microseconds). Before estimating the effect of
these records, add a separate sensitivity requiring all five gaps
at least 10 ms in both archives. This would remove 17 otherwise
eligible rows in S01 and 46 in S02 before dropping singletons.
Refit and reselect donors. Keep the main verdict on positive gaps,
and show the sensitivity alongside it whatever its direction.
The floor is a diagnostic, not an assertion of measurement error
or a biological lower bound.
