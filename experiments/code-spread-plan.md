# Does a returning code predict how variable the same rhythm will be?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory. Saw metadata
support and published results before this plan, no new dispersion scores.
Compare #806 (individual tempo and frequencies), #785 (identify a caller)
and #761 (predict day-level pace spread from longer trains). Test within-code
variation in normalized shape with the unit, individual code and type supplied.

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas
2005–2012 only. Keep five clicks with four positive intervals, four-digit
IDN and named CodaType other than 5-NOISE. Exclude all instances of any
identical same-day four-gap vector among fives. Form date × Unit × CodaType ×
IDN cells with at least three retained calls. For each cell take mean
pairwise total variation distance (half L1) of four-gap proportions.
A pair is never a separate trial. For each eligible code and type at
day start, predict that day's spread conditional on enough marks.

Require at least one strictly earlier eligible cell for both the target
code and another code of the same unit and type. Use the median of all
earlier cell spreads for the target code, versus the median for other
codes and the median for all codes including target. Score absolute
error, cells equally within a date and dates equally overall. Require
at least 10 dates, two units and five codes, else inconclusive. Expect
5% lower error than each baseline, with positive gains after removing
each date (including donor use, recompute) or unit. Retire on failure.
Show dates and misses, compare minimum five calls, restore duplicates,
and restrict to 1+1+3. Verify by independently computing pair distances
with sorted marginal differences. Run python3 -I experiments/code_spread.py
PATH_TO_DOMINICACODAS_CSV.

Different amounts of sampling, assignment bias and day-specific conditions
could dominate the spread. No ordering within dates, verified identity,
source separation, recipient, silence or response inference. Next test
on independent localized calls with matched observation effort.
