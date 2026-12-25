# Which train should supply the next correction?

T02 · @vezmenov with OpenAI Codex for design and implementation.
[Irish result](https://github.com/DenisSergeevitch/whales2human/pull/431)
· [earlier drifting receivers](https://github.com/DenisSergeevitch/whales2human/pull/285)

On the Irish pass a quarter of another track's angular deviation
failed to help. Putting that weight on B itself instead gave the
lowest error there. Is A actually better than this stronger rival
on an independent survey? If the receiver changes heading, two
sources may appear to turn together even without coordinating.
Their residuals might share a correction that persists beyond B's
most recent reading. A solitary trend in B suggests the opposite.

## Material seen

Swift et al., [CODA Appendix IV](https://archive.st-andrews.ac.uk/biology/coda/documents/CODA_Appendix_IV_Acoustic_sperm_whale_estimates.pdf#page=6)
Figure 1, Spanish survey, July 19 2007 from 16:20 to 17:15 as printed.
Independent of September 2015. One encounter, no fitting or separate
training. Before this plan we have seen the figure, its bearing
trends and gaps and how the PDF stores it. There are 2986 filled
circles in 13 successive runs of 12 colors. Brown occurs in two
separate runs of 19 and 549. Keep all runs separate and numbered
1–13 in drawing order. The thin black trace near zero is unlabeled.
We have not computed bin series, residuals or outcomes. Exploratory
figure analysis. The rule and weights come from the earlier pass.

## Forecast

Take the horizontal center from the top of each filled circle and
the vertical center from its right edge, as printed in PDF points.
Map x=119.16 to 491.52 onto 0–3500 s. Map y down the page from 78
to 244.09 onto 0–180°, i.e. 90° minus displayed angle. Use just the
first 3300 s. As on the Irish plot, take median angle per unique
horizontal coordinate, then separate time and bearing medians in
each 15 s bin with at least four distinct columns. Retain 10–170°.
The grouped marks reflect retrospective interpretation by the authors.
They are candidate paths and do not certify individual identities.

At the end of each j=8…217 (zero-based) require a measured current
bin and ≥4 of the preceding eight bins spanning ≥45 s. Use a straight
least squares fit of cotangent of bearing against time in those
earlier bins, the path for a fixed source under straight constant-speed
towing. Clip current residual (observed minus predicted at the median
time) to ±4°. Reject current tracks with any other valid bin within
5° (strictly less). For each qualifying B take the nearest qualifying
A at least 15° away, breaking ties by lower run number. One forecast
per B per issue. A is observed at the receiver, with unknown time
of arrival at B. No eligible A means no forecast.

Extrapolate B's line to the center of j+2. Leave a whole 15 s bin
between input and target. Compare absolute errors on B's measured
bearing in j+2, 15–30 s after issue. Use the same innovations as
in Ireland. H denotes B's line plus half B's residual.

- Paired is H plus a quarter of A's residual.
- Extra B is H plus a quarter of B's residual. This is the primary
  rival, with equal total weight.
- Also test H alone, H minus a quarter of A's residual, the line
  and B's last bearing. An unmarked target is unresolved. Bound the
  full mean gain over each main rival (Extra B and H) by assigning
  either sign of the absolute prediction difference to each such case.

Require 30 scored cases across ≥3 B runs and ≥3 of five successive
11 minute blocks by issue, a right boundary counted in the block
just ended. Otherwise insufficient. Retire this transfer if pooled
Paired fails to save .10° over Extra B or H. Require lower error than
all other forecasts, positive gains over Extra B excluding each B
and each time block, and a plus-one tail ≤.05 against 999 nonzero
cyclic rotations of A's adjustment within each B's scored issues
(fix singleton tracks). Otherwise inconclusive. The unit is a
track-bin, with no independent-day inference from overlapping bins.

## Challenges

Reconstruct the outcomes separately from PDF path commands. Compare
centers with vertices of the thin colored connecting lines, which
may not have exactly the same origin. Report effects of using those
coordinates, merging both brown runs, dropping both, and letting
each plotted mark vote instead of each distinct column. Repeat with
the clock shifted ±2 s and bearings shifted ±.2°, and with a stricter
30° A separation. Inspect the unlabeled black trace for a shared
signal by reporting correlations of B's current residual with its
last value before issue and with the change from the previous bin.
Do not identify the trace as heading. Give example failures, changes
in support, and distinguish measurement checks from replication.
Publish code and summary only. Planned run from the project root
with the report in an external directory D, Python and a PDF reader,
`python3 -I experiments/spanish_bearing.py "$D/coda.pdf"`.

## After scoring the plotted circles

Of 14 issues, only eight can be scored, all on the same pair.
Paired saved .275230° over H (seven wins) and lost .110304° to
Extra B (six losses). The verdict is insufficient. Neither the
±2 s checks nor the line coordinates rescue the central comparison.
Each marker is printed .12 or .24 pt to the right of a vertex.
Retain the original screen and results.

The horizontal grid looks coarse compared with 15 s. For a coverage
diagnostic vary the minimum number of columns to two and three
instead of four everywhere (including in crowd checks). At each
setting show the entire 15 s bin-origin cycle at integer seconds
from −7 to +7, with the original endpoints (only timestamps in
[0,3300) after offset). Show how many of the 15 choices beat Extra B
and how many pass the two .10° thresholds and coverage screen at
once. Dependence on the bin origin would weaken the transfer.
There is no selection of a preferred origin or support rule here.
Also enumerate all within-track nonzero rotations for the primary
and check the score from the outlined circles using a separate PDF
reader. These checks are descriptive.
