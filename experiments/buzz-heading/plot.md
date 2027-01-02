# Separate check for sw19_241a and b

Part of the [forecast plan](plan.md), 27 December 2026. Only a
has a minute heading in S2648R. Both have BUZZ event times. Like
[@codeproger in #3847](https://github.com/DenisSergeevitch/whales2human/pull/3847)
use the baseline panels in Kvadsheim et al.'s [S300F Appendix B](https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf),
saved as `appendix-b.pdf`, SHA-256
`2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19`.
Use PDF page 184 to check the method on a and page 197 to measure b
(counting from 1).
No plot or track is redistributed.

## One clock

Use the 241a grid on both tags. Keep full minutes inside 11:00–15:30
UTC on 29 August 2019, between the first and last printed ticks
on both panels. Use the original 241a measurements for the forecast.
On 241b take these plotted baseline minutes as coverage, including
the field team's sound overlays. Stand in audits = 1 and aud_deploy
= sw19_241b for b. Use a's session and sonar screen for this
interval. Coverage of the drawing cannot prove a complete audio
audit on b. The two event series use their own GMTtime values.

## How to read a minute

Use PyMuPDF page points, y downward. On both pages map x = 69.171
and 744.485 linearly to 11:00 and 15:30 UTC. These are the grid lines
at the outer labels, following [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964).
We checked printed axes and spacing of vertices before the plan.
Use stroked paths (type s) of more than one item. Keep both endpoints
of each straight segment and remove duplicate (x,y) pairs per trace.
Require the entire path's y extent inside the following panel, allowing
0.5 point at each edge. Use all three RGB components with tolerance
0.02 inclusive per component.

| Trace | Panel y | RGB | Linear scale |
| --- | --- | --- | --- |
| Heading | 224 to 295.25 | grey (0.6,0.6,0.6) | 239.833 → 100°, 279.417 → −100° |
| Pitch | 307.25 to 379.25 | black | 307.25 → 90°, 379.25 → −90° |
| Depth | 391.25 to 546.5 | black or magenta (1,0,1) | a 391.411 → 0 m, 534.203 → 1,000 m. b 391.250 → 0 m, 544.752 → 1,200 m |

Use unrounded seconds in each half-open minute. For each trace,
take the nearest vertex **inside the minute** at each second's
midpoint. Break ties by smaller x then smaller y. Require ≥3 distinct
x values per trace and every match within 6.1 s, the gap allowance
from [#300](https://github.com/DenisSergeevitch/whales2human/pull/300).
Use the angle of the average unit vector for heading. Double pitch
before the same average and halve the angle afterwards. Use the
arithmetic mean for depth. Keep the grid when a trace is missing.
Require all three for histories and the plot check. As in the
main test, require only the heading trace for the target. Report
missingness by trace. Do not select a clock on turns.

## Check before interpreting

For every complete a minute with three finite released values,
compare the graph to the archive. Require ≥100 matches, median
absolute angular error ≤5° and 90th percentile ≤20° in heading,
median absolute pitch error ≤5° and median absolute mean depth
error ≤5 m. Use circular heading differences and NumPy linear
quantiles. These tolerances allow the errors in #3847. Report the
comparison even if it fails. No inference from b if it fails.
Repeat the separate check moving just the b vertex clock ±3 s,
as a diagnostic. Report the scores with both headings drawn too
(replace only a's heading, keep a's other archive variables).
These are checks of the same observations. The plots are simplified
and can clip the heading at the wrap.
