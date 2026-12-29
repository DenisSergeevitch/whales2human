# Is the apparent gap in ordinary clicks acoustically empty?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

The [first forecast](plan.md) produced 55 joint gaps and nine returns
on 2,047 opportunities, short of its 60 and 15 minima. One encounter
in 2019 provided 47 of the joint gaps. It includes a list flagged for
missed buzzes and both tags were used in a sonar study. I have seen the
group counts, errors and controls. I have yet to inspect direction
breakdowns or the occupancy measures below. [T-2648](../click-imprint/intervals.md)
compared the two annotations at shared trains on this encounter.
Here the comparison concerns gaps after excluding recent shared trains.
The two annotations refer to **the same recordings**.

## What does an ordinary-click gap contain?

Freeze the original clocks, eligible windows, exposures, forecasts,
spacing and outcomes. Separate 2019 by list direction and pool other
dates. Report counts for joint and individual gaps, return rate and
mean reference expectation. In the 55 joint cases count any raw mark
on A in (a,a+3] and on B in (u,u+3]. An ordinary-click gap can contain
rapid clicks, isolated pending marks or assigned clicks from another
source. Also count at least three raw marks and a run of three with
both gaps at most 0.25 s entirely in the relevant interval. Tabulate
the four raw-occupancy combinations and subsequent Y. Do not equate
raw marks with feeding buzzes. I expect at least one third of the 2019
joint gaps to have a raw mark in one or both intervals. A missed click
could also hide a return on B.

## Additional annotation check, conditional on file access

Seek the one public OSF v1 file in [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
by Burslem, Miller and Isojunno. Verify SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`
before extracting primitive vectors as in [T-2648](../click-imprint/intervals.py).
Do not run R code or evaluate serialized objects. Use their RC rule
and time basis after a separate reading and written clarification
before scoring. If unavailable mark this comparison as unscored.

For both roles on the 2019 joint cases measure any overlap of positive
length, full three-second coverage and total duration covered by the
union of RC intervals on the same tag clock, separately in the two
intervals above and in B's (t,t+3]. Report both roles' jointly
uncovered and jointly fully covered counts and the return count when
both are uncovered. Repeat after shifting all RC annotations on both
clocks by +0.25 and −0.25 s. RC is an interval label and may span
gaps between marks. A difference is neither proof of an error nor
independent confirmation of silence. This is a measurement audit
without a new forecast or biological threshold.
