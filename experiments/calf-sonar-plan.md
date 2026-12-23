# Does loud adult sonar precede extra descent in first-year calves?

@Waland2 with OpenAI Codex · exploratory extension of [T01](../theories/current/dive-intention.md)
and [F02](../theories/failed/descent-command.md).
[PR #238](https://github.com/DenisSergeevitch/whales2human/pull/238)
used coda tempo in a juvenile and a calf. Here use adult **echolocation**,
a minute horizon and all three presumed first-year calves in
[Tønnesen et al., S-T18](../SOURCES.md#s-t18-tag-wearers).
Test a prediction within this life stage. No adult listener comparison
or ordering by exact age is justified.

## Before scoring

Use the author-hosted 2018 PDF, SHA-256
`01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf`,
Fig. 1a–c and Table 1. The study separates nearby adult from calf
clicks using pulse spacing, arrival angle and level. A blue period on
the calf tag identifies a received class of sounds. Its left edge
need not be a first emission. No identity of the adult, direct path,
perception or intention inferred. Exclude panel d (adult wearer).

I read the paper's text, #238 including some J movements and other
project results. I inspected S01 and S19A label and timing metadata,
S06 inventory and tag file structure while looking for simultaneous tags.
I checked figure axes, vertex spacing and path counts (R 16, A 19, J 2
blue paths), before viewing the rendered profiles or calculating outcomes.
R (22 March 2015) is development. Freeze the implementation before
scoring A (24 April 2016) and J (12 May 2016) together. These are
different units and dates but overlap previously studied deployments,
including spent S01 dates. No tuning on them, no fresh confirmation.
No fitting across animals. Keep each complete recording together.

## Decision and rival

For each distinct blue path in time order, issue a forecast 15 s after
its left edge. Use only the start. Skip decisions less than 60 s after
an accepted decision. Predict positive-down depth 60 s later. If a calf
follows a diving adult, this mark should predict more descent than the
calf's trajectory already implies. The alternative is persistence and
shared dive phase. Changing range and orientation can make sonar loud
without any response.

- Use the black depth path scaled from tick marks. At decision time take
  the last available vertex (age ≤30 s), estimate speed from there back
  60 s by linear interpolation within that prefix, extrapolate to the
  target and bound below at 0 m. Add **10 m** after the bound for the
  cue forecast, a modest extra 1/6 m/s for a minute. Also show holding
  depth fixed. Evaluate against interpolated target depth. Abstain on
  missing history or follow-up or a target bracket wider than 60 s.
  List all starts, skips, forecasts, outcomes and paired misses.
- Describe descent already underway by the same trailing speed at the
  mark (>0.2 m/s, following F05), including a separate result excluding
  those cases. Challenge the size choice by bounding savings over all
  nonnegative constant additions under absolute loss.
- As a timing control move the entire set of starts together by each
  nonzero whole minute around the same deployment. Reapply the rules.
  Compare mean savings among shifts retaining ≥80% of the original
  count. Also pair each scored start to a different time on that calf
  (minute grid, at least two minutes away, no blue onset within 60 s).
  Match on preceding depth, vertical speed, local time and recent calf
  clicks and coda marks. Specify distance before scoring. Compare the
  same +10 m update at these decoys. Unmarked time need not be quiet.
- Check sensitivity to ±15 s displacement, a decision one minute
  earlier, omitting each ten-minute block and each calf. Verify the
  key numbers with a second reading of the original vector commands.
  Check the chart against independent processing of the same pressure
  measurements in [S06 v2](../SOURCES.md#s06-depth-and-posture) where
  deployment and time base can be established. Keep this diagnostic
  separate. Figure compression can depend on later samples. This is a
  retrospective forecast on a plot, with no claim of live detection.

## Verdict

Use mean absolute error in metres per calf. Savings = history minus
updated error. Report each calf and equal-calf results. With ≥6 scored
starts in each of R and A, retire this fixed rule if either has
nonpositive savings. Otherwise require ≥2 m saved on both, positive
gain after each block deletion, beating matched decoys and ≥95% of
eligible shifts on each, and a positive gain without prior descent
(≥3 per calf) for a candidate. Else inconclusive. J is a sparse check
only. Shifts describe timing sensitivity. Three dates cannot support
a population test.

Planned replay from the root with Python 3.11+ and PyMuPDF using
`python3 -I experiments/calf_sonar.py "$D/ages.pdf"` and then
`--later`. Keep all inputs outside the clone. Record any changes here.

## Implementation details before the first score

The rendered R panel shows clustered marks. I inspected the tick positions
and path types in all panels. Use the outer labelled ticks and round
coordinates to .001 page point. Use line and curve **endpoints** for
linear interpolation. Keep the last depth at a tied time. Do not use
a future vertex to complete the decision history. A decision with
sufficient history locks the next 60 s even if scoring is impossible.
At each real or shifted mark check prior descent with the same history
requirements. Report unknown separately. Shift modulo profile duration.

For a decoy, use a 60 s grid of pseudo-starts from tag-on with the same
15 s delay, history and coverage rules. Match with replacement within
the calf. Require no real onset within 60 s of the pseudo-start and
≥120 s separation from its partner. Minimize the sum of absolute
differences in decision depth / 50 m, trailing speed / 0.2 m/s and
elapsed time / 1800 s, plus one per mismatch in presence of a calf
echolocation start or coda start in the preceding 120 s. Break ties
towards earlier times. The decoy depth for matching is the latest
vertex as in the forecast. Use only the common pairs to compare gains.
Report also a strict screen dropping blue starts inside a red calf
segment. Rolls of the complete start series preserve its clustering,
apart from wraparound and eligibility. Use the inclusive upper tail
with the observed series added once. Ten-minute blocks start at tag-on
and group by onset. If either test calf has sparse coverage the wording
of the verdict will stay limited to the available cases.

## Development and checks frozen before A and J

At `3bba94d` R gave 11/16, error 23.6619 → 31.5099 m, 1 improvement,
10 losses. Three stale or absent histories and two lockouts. Holding
depth gave 19.3196 m. No positive constant could improve mean absolute
error. Five losses among the six without prior descent. Even with
this failure we will report the other two dates. Checking path counts
before opening those results caught two black buzz symbols between
blue and magenta in panel c. Extend the coda inventory to include
the final two paths (only affects the decoy calculation for A).

For the sensor check compare date-matched S06 pressure with the full
black path irrespective of marked clicks. Choose the integer second
offset minimizing mean absolute error at vertices, then refine within
one second at 0.1 s spacing. Require ≤2 m error and ≥3 m separation
from the best integer fit over 30 s away. Use the file's sampling rate,
the last sample at or before each timestamp and a 60 s velocity.
Compare on the chart's accepted cases and also reselect with continuous
pressure. Include ±2 s relative shifts. This full-profile alignment is
a retrospective check only. It cannot verify an independent acoustic
clock or make the input prospective. R has no matching S06 day.

## Later scores and post hoc challenges

At [34a2291](https://github.com/Waland2/whales2human/commit/34a2291904f0ead7d0f127e53fc4735fc121efdb)
A gave 15/19, 52.2254 → 54.2254 m (six better), J 1/2, 29.1700 →
39.1700 (none better). Both the predeclared R and A failure conditions
hold. J aligned with S06. A at +10.1 s missed the ≤2 m limit with
2.622 m vertex error. I checked signed residuals and found larger
positive differences at depth. No fitted scale or exception to the limit.

After seeing all results, check the following on these same recordings.
The best simple rival on R and A was holding depth, so add the same 10 m
to that baseline too. Report already-descending cases. Within each calf
group successive starts less than 600 s apart and score only the first
mark in each group, retaining its original eligibility. Include gaps and
overlapping paths in the audit. This tests dependence on clustered marks.

Fig. 3 shows four enlarged A dives. I saw the plot, axes, connector
positions and 2/5/4/8 blue path counts. Recalculate from these profiles
on their own clocks, using the same history and forecast. Check start
spacings and score shared cases. As a source sensitivity, count plotted
pulse intervals above the authors' 2 ms boundary between each blue start
and the decision. Require ≥3 above and a strict majority. Align each zoom
via the left connector and the panel time ticks, then via the right
connector instead. Use only the common supported marks. These checks of
the same paper cannot independently localize the caller or change the
primary verdict.
