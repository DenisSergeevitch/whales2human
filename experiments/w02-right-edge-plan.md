# W02 · Returns near the end of a tag record

Exploratory sensitivity on the existing W02 development deployments.

## Question

Does the requirement for 1,205 s of future tag data hide eligible W02
forecasts, including short returns already observable before the record ends?
W02 calls an opening fast when clicks one through five span under 0.5 s.
Issue at click five on the same tag while its wearer is below 10 m.
The target is no return starting in the next 1,200 s. A return starts
with 50 consecutive 10 Hz trailing-median depths at or above the
10 m shallow boundary (depth ≤10 m).
The putative caller is the annotated wearer. A recipient is possible
but unobserved. The pressure outcome refers to the wearer only.

## Cohort and comparison

Use the [W02 event manifest](dive-events.csv), [S01 dialogues](../SOURCES.md#s01-dominica-dialogues)
and the 12 [S06 v2](../SOURCES.md#s06-depth-and-posture) pressure files
pinned in [inputs.sha256](inputs.sha256). These reused recordings span
2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19,
2015-03-26 and 2015-03-31. Keep simultaneous tags within date.
No new holdout or model fitting. The known W02 result is 42/45 for
sound and 43/45 for descent ≥0.9 m/s from 6 to 1 s before onset.
The #876 development selector recovered 44/45 row IDs and all decisions.
#876 tested the unchanged coverage gate on other dates.

Reconstruct the 45 manifest decisions first. Use #876's development
caller, duplicate, 1 ms conflict, excursion and release rules to find
the first eligible fifth click per excursion in the last 1,205 s of
each guarded file. Keep the original manifest fixed for the fully
covered cohort. Flag any selector discrepancy or excursion collision.
Use no future pressure for issuing either forecast. The inherited
retrospective annotation screens define this audit's scope.
Abstain on missing or unusable decision-time depth or movement.

A measured short return stays short even when less than 1,205 s
remains. At the edge, enumerate each possible return start before the
horizon. If none is observed and an unobserved suffix could complete
one, the outcome is unknown. Otherwise the tag data resolve the label.
Never assume that a lost record implies a long stay.

## Decision and replay

List every added row with its two forecasts, attachment stop reason and
observed or unknown outcome. Report fast minus slower long-stay share
and the paired sound-minus-movement accuracy gap, with exact bounds
over unknown labels. Show date contributions and leave-one-date-out bounds.
The threatened direction is a smaller positive sound contrast. A loss
of a strictly positive lower bound makes the direction inconclusive.
A reduced lower bound alone does not demonstrate attenuation. If no
added decisions survive, this edge mechanism cannot change this replay.
Verify counts and bounds with a second reader and calculation.

Run `python3 -IB experiments/w02_right_edge.py --dialogues FILE --tags DIR`
from the repository root using NumPy and SciPy. Publish derived counts only.
