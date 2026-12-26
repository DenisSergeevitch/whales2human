# How much of the difference comes from the nine retained trains?

26 December 2026 · after the first score in #3359

The primary comparison kept 9/26 and gave −1.11 strokes, −0.33
after removing the previous trend. The search-only comparison kept
25/26 at −2.48. Two retained trains (2, 7) lost eight strokes each.
On the five pairs with no Surface state the difference was zero.
The first marks of provisional A came first in the other four.
These checks were chosen after seeing those results and cannot
change the insufficient-support verdict.

1. Restrict the search-only choices to those same nine real trains.
   Show raw and trend-adjusted differences and gains. How much
   changes upon restricting cases, then changing the control? Omit
   runs 2 and 7 together from the primary comparison. Separate
   actual and control Surface labels on h−1 through k inclusive.
   Among all eligible primary row pairs ask how many actual trains
   could have any Surface-free comparison, and how many of these
   had A first. Repeat those counts requiring only h and k free of
   Surface. No refitting. This is retrospective measurement triage.
2. Could choosing a different **control** delay restore support?
   Keep the real rows, clocks, wait, screen and all primary
   conditions. Give every control anchor u its own best delay in
   [−3,+3] seconds, even of the wrong sign. Ask how many real
   trains could have a comparison at all. This does not reassign
   a source or correct either clock.

## A generous ceiling and direct witnesses

For each possible B reference row h having the right movement, sign,
baseline and coverage, k must equal h plus the real elapsed minutes.
The proposed first B time v must be within 3 s of a qualifying A
anchor u and within an hour of real t. With H and K the starts of
h and k, and W the real wait to the later twelfth mark plus ten
seconds, require H+63 < v ≤ H+123 and K−60−W < v ≤ K−W.
A mark 12 must precede K and v+d < K for d the delay from A mark
one to three. Give open endpoints to the upper bound.

Split that range at B marks and the places where the hypothetical
B gap would just meet its threshold (B mark + p exp(±0.2), sign
as in the actual g), veto boundaries, and RC endpoints shifted by
−d, +3 and +63 s. Inside each piece the third-click, break and
veto screens are constant and prior marked duration changes linearly.
For the upper bound it suffices that a piece could have an allowed
gap, lie outside the veto, have the right third status and reach
the duration band, even at different points. Allow 10⁻⁷ s slack
at the boundaries for this bound. For a lower bound check actual
trial times with the original rules, including interior points.
Stop for a train once a valid witness is found. Report a range
if upper and lower counts differ. No score optimization or new
forecast. This ceiling allows each train its own placement and
therefore includes any common choice inside the range.

Run `python -I experiments/caller-controls/diagnostic.py CLALL MINUTES OSF OUT.csv`
with the score program's output as the last argument.

## Refinement after the first diagnostic, 26 December 2026

The first sweep gave 9 witnesses and an upper bound of 11. It could
not reject runs 23 and 30. A separate calculation from the plan,
by another Codex instance on the same files, reported nine possible
trains. Keep the loose bound. On the pieces it admits also require
**one** time consistent with a particular previous B mark, the
corresponding signed gap, third-click status, veto and prior duration.
For each possible preceding mark restrict to the closed interval
from that mark through the next, extending the ends by 10⁻⁷ s.
Intersect with its own gap half-line, giving equality and the same
slack to the bound. On that clipped piece recheck veto, shifted
third-mark coverage and range of prior duration as before, with
10⁻⁷ slack. If a loose case still survives, report the residual
range. Report the runs changing control target when restricting the
search-only comparison to the nine and rematching.
