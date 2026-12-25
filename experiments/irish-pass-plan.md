# Do deviations in one acoustic bearing predict the next bearing of another?

@vezmenov with OpenAI Codex for design, scoring and verification.
Exploratory T02 measurement test following
[#285](https://github.com/DenisSergeevitch/whales2human/pull/285)
and [#406](https://github.com/DenisSergeevitch/whales2human/pull/406).
The former tested fine arrival differences on drifting recorders.
The latter separated simultaneous paths on a New Zealand display.

## What was seen

A new encounter for this line of work. Berrow et al. (2018)
[ObSERVE Acoustic report, Figure 6.1](https://assets.gov.ie/static/documents/aa15e249/Acoustic_Surveys_of_Cetaceans_in_the_Irish_Atlantic_Margin_in_2015-2016_-_Occurrence_distribution_and_abundance.pdf#page=157)
shows 20 minutes from 25 September 2015, 08:47:11 UTC, off Ireland.
The authors interpret eight colored tracks. The same image occurs
as Figure 3.14. [Gordon et al. (2020) Figure 3](https://journal.iwc.int/index.php/jcrm/article/download/187/97#page=5)
appears to show the same pass in grayscale at higher resolution.
We have inspected both whole plots, the bearing trends, intermittent
marking and selected click readout. No numerical forecasts yet.
The published observations available here are plotted detections.
No raw audio, precise click onsets or synchronized tag tracks.

## Two explanations

An unexpected change of bearing in one train A may predict a
same-direction departure from the expected bearing in B. A receiver
passing stationary sources would itself produce large changes of
bearing. For a straight constant-speed tow and fixed source,
cot(bearing) equals along-track displacement divided by perpendicular
distance, hence linear in time. Use this as a competing forecast and
try to falsify the extra information in A after allowing recent
departures for B already. Absolute bearing is unsigned about the tow
axis. Common yaw or tow speed could produce a gain with stationary
whales. No turning, source identity or reception by B follows.

## Clock and eligibility

Read the eight saturated colors in the primary report. Ignore gray
and the selected-click ring. Pin hue rules and axes before scoring.
For each track take the median y per occupied pixel column, then
the median bearing per 15 s bin and the median corresponding column
time. Require at least four occupied columns in each bin. Freeze
at the right edge of bin j. Require a current bearing and at least
four observed bins among the eight immediately preceding j, spanning
≥45 s between first and last median times. Only start after eight
complete bins. Fit a straight line in cotangent by least squares to
the older bins for each track. Predict bearing in j and subtract from
that observed to get the residual in degrees. Require 10 to 170
degrees on all inputs. B is any qualified track, A the nearest other
qualified current bearing at least 15 degrees away. Break ties in
alphabetical order by color. One forecast per B per issue. Never
fill a blank segment. Candidate times and eligibility use the color
annotations, which the authors made retrospectively.

Skip one full 15 s bin to limit leakage from the size of the plotted
symbols. Predict B's median bearing two bins ahead (15–30 s after
issue) at that bin's center. Withhold an empty or under-supported
target as unresolved. Show counts and bound its possible effect.

- Geometry uses the older B fit. Own adds half B's current residual.
- Paired adds another quarter of A's current residual to Own.
  Clip each residual to ±4° before weighting.
- Compare absolute errors to Own, Geometry, B's most recent bearing
  and reversing the A adjustment. Include a same-size own adjustment
  instead of A. Report per-track, pooled and four consecutive 300 s
  blocks by issue, treating the right boundary as part of the block
  just ended. Every bin error counts equally in the primary comparison.

## Decision and uncertainty

Require 30 scored cases covering at least three B tracks and three
blocks. Fewer means insufficient. Otherwise retire if pooled Paired
fails to save .10° over Own or loses to Geometry. Require improvement
over all rivals, positive gains omitting each B track and each block,
and a plus-one tail ≤.05 in 999 rotations of A adjustments over
successive scored times within B color (nonzero offsets when
possible). Otherwise inconclusive. Never claim replication or a
listener check on one recording. Shifts break angular proximity too.

Check axes and covered targets on the journal rendering and compare
with time-shifted positions. Recalculate the main result by another
implementation. Vary hue assignment tolerance, omit bins where other
tracks pass within 5° of a marked target, and compare a constant
speed synthetic pass using the observed gaps. Report discrepancies,
shared tow limitations and sensitivity to unresolved targets.

From repository root use pinned external PDFs in D with Python, NumPy,
Pillow and a PDF reader. Planned command
`python3 -m experiments.irish_pass "$D"`. Print screen counts,
forecast and outcome locators, errors and controls. Publish original
code and summaries only.

## Axis and color calibration before any scores

In the report the x ticks are 69 and 1331 for 0 and 1200 s.
Rows 61 and 427 mark 0 and 180 degrees. Restrict to that rectangle.
Pillow HSV byte hue centers from visible patches are blue 138,
green 85, navy 170, orange 21, pink 233, red 0, teal 118, yellow 42.
Require circular distance ≤8, saturation ≥80, value ≥75. Require
three such pixels per column. Ignore columns with height range >18
pixels for a color. For sensitivity tighten to ±5, saturation ≥100,
then loosen to ±9, ≥60. Ignore unsaturated ring pixels in every case.
Reject a current pair if either current bin has a second track
within 5° of its median. The later 5° target screen is retrospective.
For the journal check reverse vertical pixel order, x 118–2028,
y 100–650. At each target time look within 3 s and 3° of the report
mark for grayscale below 246. Require at least three columns. Compare
to ±60, ±120 s shifts at fixed bearing on common support.

Index bins 0–79. Predict j+2 for j=8…77. The synthetic control
fits a straight line in cotangent per color using all valid bin
centers, generates stationary tracks with those lines at the centers
and applies the same method to the actual bin mask. It is a geometry
check only. As a sensitivity to uneven timing, evaluate the same
frozen lines at the actual target median time after scoring. This
uses later data and is not the main forecast.

## Primary decision before controls

At 32777109, 108 issues, 78 targets across five B colors and four
blocks. Own 1.046600° versus paired 1.048456°, loss .001857°.
Even allowing each of 30 unmarked targets to favor the cue by the
full size of its change gives at most .049191° saved across all
issues. This retires the .10° prediction. Keep the promised controls.
For reproducibility pass the exclusion counter explicitly so the
same function works when imported. Verify identical primary output.

Additional diagnostic after the loss. Can an observed advantage for
one color occur in a setting where no animals coordinate? Add a
common sinusoidal angular measurement offset of amplitude one degree
to every synthetic bearing, period 300 s with zero phase at time
zero. This is a hypothetical shared measurement disturbance. Do
not estimate a real heading change from it. Check once with the
fixed parameters, including an unfavorable result.

## Two apparent misses

With the frozen journal criterion 76 of 78 target centers have
support, missing green j=14 and 33. Those centers are medians,
which can bridge an empty space between separated runs. Before
changing the comparison, retain both misses. As a diagnostic find
the nearest actual green column to each of the two target median
times within its bin, taking the earlier tie. Check agreement
there under the original 3 s, 3° and three-column criterion and
report what happens excluding both cases. This cannot create
new observations.
