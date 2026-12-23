# A choice between two corrections on a Spanish tow

T02 · [#432](https://github.com/DenisSergeevitch/whales2human/pull/432)
· @vezmenov with OpenAI Codex for design, analysis and a separate
reconstruction · [Plan](../../experiments/spanish-bearing-plan.md)
· [Reproduce](../../experiments/README.md#spanish-bearing)

**Insufficient coverage.** Seven of eight forecasts improved when
a second train of clicks supplied a bearing correction. Six of eight
favored giving that same weight to the first train itself. All eight
come from just two tracks over five issue times. Even if every missing
outcome favored the second train as much as possible, its mean gain
over the equal-weight rival could reach only .03366° on this reading.
The plan asked for .10° and at least 30 observed outcomes on three
recipient tracks in three blocks.

## Independent pass, same receivers within it

[Swift et al., S432C](../../SOURCES.md#s432c-spanish-acoustic-survey)
plot 55 minutes from 19 July 2007 starting at 16:20 on their time
axis. PAMGuard detected clicks on a pair of hydrophones 3 m apart.
The analyst used bearings and click intervals to group them.
The report allows for multiple animals within one event. Grouping
uses later observations. I use each run of colored marks as a
candidate acoustic track, with no inference about identity or who
heard what.

This is a different encounter from the
[Irish pass](https://github.com/DenisSergeevitch/whales2human/pull/431)
where giving extra weight to the predicted track worked best.
The question here was whether a correction from another train could
beat that stronger rival on a new tow. The whole display was visible
before freezing the extraction and comparison. There are no raw
waveforms or individual swimming trajectories in this test.

## Why so few targets?

There are 2,986 filled markers in 13 runs. Brown appears twice, in
runs 10 and 12 separated by run 11 in drawing order. The horizontal
positions repeat. For instance run 12 has 549 symbols but only 208
distinct horizontal coordinates. We take column medians then bin
medians in 15 s bins with at least four distinct columns. This yields
187 usable bins across the tracks. There are 2,730 potential decisions
after allowing two minutes of history and 30 s of follow-up.

| Screen in order | Count |
| --- | ---: |
| No valid current bearing | 2,543 |
| Too little earlier history | 97 |
| Another track within 5° | 2 |
| No qualified partner ≥15° away | 74 |
| Forecast issued, target unresolved | 6 |
| Forecast issued and scored | 8 |

At the end of bin j fit a line in cotangent of bearing against time
using at least four of the previous eight bins, spanning ≥45 s. This
models straight passage by a stationary source. Measure the current
departure from that line, clipped to ±4°, for B and its closest
eligible neighbor A. Use B's line at the center of j+2, leaving a
15 s guard. H adds half B's current departure. Extra B and Paired
add a further quarter of B's or A's respectively. All inputs to
the calculation end at issue. The target is the median plotted
bearing 15–30 s later. Missing targets need not indicate silence.

| Mean absolute error in degrees | Scored | Extra B | Paired | Extra B minus Paired |
| --- | ---: | ---: | ---: | ---: |
| B = 11 | 4 | 1.343816 | 1.234145 | +.109671 |
| B = 12 | 4 | 2.993396 | 3.323675 | −.330279 |
| 33–44 min | 5 | 2.975476 | 3.046352 | −.070876 |
| 44–55 min | 3 | .823824 | .999840 | −.176017 |
| All | 8 | 2.168606 | 2.278910 | −.110304 |

H alone gave 2.554140°, the line 3.325207°, the latest bearing
3.950268° and reversing A's sign 2.829370°. At j=173 the two
roles switched on the same pair. For B=11 adding A instead of
the extra B correction cut error from .560° to .123°. For B=12
it increased error from 2.750° to 3.187°. The only loss to H
was B=12 at j=178, .817° to 1.191°.

An unknown outcome can change the error difference by at most
the distance between the predictions relative to zero. Assigning
both extremes to all six gaps gives bounds over 14 issues of
−.159718° to +.033656° versus Extra B and +.033641° to +.280907°
versus H. All nine nonzero within-track shift combinations do at
least as well as observed, matching the sampled tail of 1. Overlap
and shared instrumentation preclude independent-trial inference.
On the 14 issued rows B's clipped departure correlated −.642 with
the latest unlabeled black trace value and −.553 with its change
since the previous boundary, using the same downward axis as B.
Its physical meaning is unknown. A shared disturbance of the tow
could move both apparent bearings.

## Check the printing and the clock

A separate reader and scalar regression recovered all 14 forecasts
from the filled circles. Their centers lie .12 or .24 PDF points
(1.13 or 2.26 s) to the right of their corresponding line vertices.
Using vertices leaves six targets, 2.735996° versus 2.801552°.
Their upper gain bound rises to .142971°. Circle outlines also
give six, 2.737052° versus 2.802474°. Thus the bound on the filled
layer cannot be generalized to the underlying observations.

Merging the two brown runs changes no primary score. Dropping
both or requiring 30° separation leaves zero scored. Voting per
marker costs .223101° against Extra B. The ±2 s offsets cost .078327°
and .158544°, the ±.2° shifts .110652° and .109954°.

After seeing the low coverage we tried every integer shift from
−7 to +7 s with each of three support rules. These are correlated
sensitivities on the same data. The first row includes the primary.

| Minimum columns | Cases across origins | Cases at zero | Extra B at zero | Paired at zero | Origins beating H | Origins beating Extra B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 5–11 | 8 | 2.168606 | 2.278910 | 15/15 | 0/15 |
| 3 | 16–32 | 32 | 1.300420 | 1.348280 | 14/15 | 0/15 |
| 2 | 38–52 | 48 | 1.257406 | 1.312703 | 15/15 | 0/15 |

Keep the stronger rival in any future test. Resolving movement
would require independent tracks and measured receiver attitude.
Neither display establishes that a whale turned in response to
another whale's clicks.
