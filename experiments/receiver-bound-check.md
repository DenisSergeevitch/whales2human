# After the primary clock test

The primary single-link deletion minima on 090 and 119 are 0.145624
and 2.156475 m. Both miss 3 m. The other three full-day bounds are
41.807018, 2.363865 and 0 m in date-code order (078, 091, 133).
An initial floating-point median caused a failed feasibility assertion
on 119. The first complete run uses exact half ticks instead.

One objection is that the clock could change rate too quickly. As a
post hoc sensitivity only, require a **single straight line** on each
day with the same ±50 ppm rate limit. Minimize the largest absolute
error by intersecting allowed slopes for every pair of calls. Repeat
for the same omitted link that minimized the primary bound. No changes
to the predeclared score. Show the observed lag difference and elapsed
time on each primary witness for an arithmetic check.

The straight-line sensitivity gave 4.241 m and 15.731 m on 090 and
119 (also after the same primary omissions). On review, eligibility
differs from the original fit. Separately apply both timing models at
0 and 1 ms lag error to the same union as #297's residual comparison
on 090 and 119. Include directed links and unique neither-wearer links
within the directed A span extended 600 s, including competing marks
for the latter. Roles enter only this selection. Keep both-role and
other competing links out. No claim of refitting #297's regression.
