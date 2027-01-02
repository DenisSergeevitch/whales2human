# Where do mixed-role marks disappear in the tag peak search?

Exploratory by @alitsvin with Codex. [#2284](id-rolecoverage.md)
measured unequal worksheet coverage and stereo rescue. A subsequent
local support audit already saw 90/188 Focal 0 matches at estimated
count and 164/188 at 13 on channel one. [#2248](https://github.com/DenisSergeevitch/whales2human/pull/2248)
and the S07 2005 seven-target audit traced suppression of isolated
marks in bounded searches. Here distinguish suppression from competition
for one surviving peak on nonisolated stereo tag seconds, including
the limit of joint two-per-role coverage. No new classifier, physical
source, identity or independent replication.

## Fixed audit

Use all 66 mixed seconds from #2284, both dependent channels separately
on March 2, 2015 sw061b. Recompute [#2280](https://github.com/alitsvin/whales2human/blob/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid.md)
on the same selected 120 kHz crops and starting frames. Use one second
with 2400 real frames on each side, fourth-order Butterworth bandpass
3–20 kHz SOS forward and backward, absolute local maxima by default
SciPy find_peaks inside the second. Sort descending height, earlier
ties. Greedy admission requires >1200 frames from every earlier pick.
Continue until exhaustion. Check all first 13 ranks, estimated k from
the first largest adjacent log height ratio at ranks 1–12, and #2284
credits before interpreting. Keep marks in saved order including ties.

Credit each admitted peak to the closest same-second mark within
240 samples inclusive, share equally for exact ties. At most one
survivor per mark's interval. Account for all credit per mark at k,
ranks k+1 through 13 and ranks beyond 13. Allocate remaining missing
mass to competition if a surviving peak is within tolerance but
another mark wins all or part of its credit, suppression if raw maxima
exist but none survive, or no raw maximum otherwise. Verify the first
prior blocking admission within 1200 samples for every candidate in
the suppression category, at least as high and earlier on ties.
Record the strongest lost candidate's first blocker rank and offset,
and whether this blocker matches another mark. Separately count
peaks with multiple eligible marks and exact ties. A raw maximum
need not be a click. Reallocating a contested peak cannot supply two
distinct marks.

## Diagnostics

Show role totals and losses per cluster and overall on each channel,
joint seconds with at least two credited marks per role relative to
the worksheet-eligible denominator, total picks and unmatched picks
at k, 13 and exhaustion. Account for the exposure to accidental
matches by circularly shifting the entire reference pattern within
each second by round(j*120000/101) samples modulo 120000, j=1..100.
Keep peak lists fixed, use the same linear within-second credit
rule after shifting, report mean matched credits by flag at each
depth. This is a geometric control only. No independence, false
positive rate or real click verification follows from these shifts.

Call list length the larger contributor to Focal 0 losses only if
post-k credits exceed all remaining losses combined on both channels
and after dropping each cluster. Report how many remain past rank
13 separately. The ceiling applies to this ordering and credit rule.
No tuning or change of spacing.


Replay note after review. Links point to the cleaned versions.
The offset diagnostics remain local. The [separate sensitivity](id-roleloss-duplicates-plan.md)
checks whether several entries could refer to the same click.
