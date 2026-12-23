# A second bearing during a tow

T02 · [#431](https://github.com/DenisSergeevitch/whales2human/pull/431)
· @vezmenov with OpenAI Codex for design, scoring and a second implementation
· [Plan](../../experiments/irish-pass-plan.md)
· [Reproduce](../../experiments/README.md#irish-pass)

**Retire the quarter adjustment on this pass.** When one train
of clicks strayed from its expected bearing, adding a quarter
of that deviation to another train's forecast changed mean absolute
error from **1.046600° to 1.048456°**. Even the most favorable
outcomes for all 30 unobserved targets could save at most .049192°
across all 108 forecasts. The plan required .10°.

## One encounter, three drawings

[Berrow et al., S431I](../../SOURCES.md#s431i-irish-towed-survey)
show eight colored tracks on a 20 minute bearing plot starting at
08:47:11 UTC on 25 September 2015. The same image stream is embedded
twice. [Gordon et al., S431G](../../SOURCES.md#s431g-irish-journal-rendering)
show the pass in grayscale. The selected detection is at 778.318 s
by the readout, at 778.76 and 779.06 s by the respective axes.
These are duplicate observations. The plots and their broad trends
were visible before choosing the rule. This is a new exploratory
encounter following the drifting recorders in
[#285](https://github.com/DenisSergeevitch/whales2human/pull/285)
and the New Zealand bearings in
[#406](https://github.com/DenisSergeevitch/whales2human/pull/406).
There is no held-out date.

For a straight constant-speed tow past a fixed source, cotangent of
bearing changes linearly with time. For each color estimate that line
from at least four of the preceding eight 15 s bins. At the end of
bin j measure how far the current bearing departed from the line,
clipped to ±4°. B is the track being predicted. A is its nearest
eligible neighbor at least 15° away. Exclude current bearings within
5° of another measured track. Predict B in bin j+2, leaving a 15 s
gap. The forecast uses the target bin center, before knowing when B's
marks will fall inside it. Own adds half B's current departure to
the extrapolated line. Paired adds a quarter of A's as well.

Column medians and bin medians give 204 usable track bins. Across
8 colors and 70 issue times, 385 have no current reading, 43 lack
history, two are crowded and 22 lack a partner. Of the 108 left,
78 have a target supported by at least four columns. Missing marks
need not mean silence. For each missing outcome the error difference
cannot exceed the absolute adjustment, by the triangle inequality.
Summing gives a full-sample gain interval of −.051873° to +.049192°.
This is a missing-outcome bound conditional on this extraction.

## Where it went wrong

Other errors in degrees were 2.736444 repeating B's bearing, 1.284013
using the line alone, 1.057480 with the A adjustment reversed and
**.937537 using the extra quarter of B instead**. Positive gains
below favor Paired over Own. The last column drops that whole group.

| B or minutes elapsed at issue | Scored | Own | Paired | Gain | Gain without |
| --- | ---: | ---: | ---: | ---: | ---: |
| Blue | 9 | 1.20447 | 1.17552 | .02896 | −.00588 |
| Green | 23 | .86857 | .83266 | .03591 | −.01765 |
| Pink | 40 | 1.16555 | 1.19237 | −.02682 | .02442 |
| Teal | 1 | .91456 | 1.10479 | −.19024 | .00059 |
| Yellow | 5 | .65620 | .64984 | .00636 | −.00242 |
| 0–5 | 14 | 1.17504 | 1.17568 | −.00064 | −.00212 |
| 5–10 | 31 | 1.11073 | 1.08727 | .02347 | −.01856 |
| 10–15 | 19 | 1.01035 | 1.01000 | .00035 | −.00257 |
| 15–20 | 14 | .82535 | .88748 | −.06214 | .01133 |

At j=54, pink was heading toward a predicted 139.049° by Own.
Blue added .399° and the target was 138.934°. Error rose from
.114° to .513°. At j=13 the red adjustment of +.387° helped
green, cutting error from .983° to .597°. Rolling the adjustments
within each B color over scored issues gave a plus-one tail of
.287 in 999 draws. This also changes relative positions.
Overlapping histories, reused donors and common receiver motion
preclude independent-trial inference.

## Could drawing the points differently rescue it?

- The grayscale check supported 76/78 target centers within 3 s
  and 3°. On 73 with room for all shifts the counts were 13, 36,
  **71**, 29 and 10 at −120, −60, 0, +60 and +120 s. Grayscale
  cannot verify color or exclude overlaid marks. Green j=14 and 33
  failed. The nearest actual green columns in those target bins
  lie 6.18 and 4.75 s from their medians. Both pass at the column
  times. Omitting both failed centers saves only .001627°.
- Tightening or loosening the color screen saves .001745° on 70
  or .000723° on 84. Removing two crowded targets costs .001527°.
  Using the future median time instead of the bin center saves
  .013763°. This last number requires hindsight.
- On fitted stationary tracks sampled at the bin centers with the
  actual gaps, both errors are zero to rounding. Adding a hypothetical
  common one-degree sinusoid of period 300 s to those fixed-source
  bearings reduces error from .709704° to .622305° with Paired.
  All five colors improve. This control was specified after seeing
  the primary loss. It illustrates how a moving instrument could
  create apparent coordination. It estimates no actual yaw.

A separate scalar calculation recovered all 108 issued forecasts,
78 outcomes and the bound from the report. Color assignment and
the authors' retrospective grouping remain shared assumptions.
A track can change bearing without a whale turning. To ask about
movement, collect independent synchronized tracks and receiver
attitude with separately localized clicks, then compare against
B's measured trajectory before the cue. No listener check passes.
