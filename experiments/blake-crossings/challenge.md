# Can just one later echo exclude the exchange?

28 December 2026 · Post-score challenge. [First plan](plan.md), 3d55cc85fa.
Two of five crossings changed the pair gain under both paths at 1 km.
They share a file (3 October), and its track 3 has echo fixes near 2.4 km
while track 2 has none. The full planned echo check abstained on both.
A useful falsification should not require knowing both ranges.

1. For each of the five, withhold m+2 depth and horizontal range from
the construction. Now compare **each available** post fix (r,z) to the
prefix elevation h at m, ignoring azimuth completely. At slant distance
R = hypot(r,868−z) and elevation e = atan2(868−z,r), a lower bound on
displacement from any point on that cone is R sin(min(90°,max(0,
|e−h|−0.5°))). Allow 0.5° for rounding h and subtract 1 m for rounding
the two fix coordinates, flooring at zero. Use the maximum bound over
available joins under each permutation. Missing both means abstain.
Reject only above 120 × 2.5 / (1−2.5/1500) m, by the sound travel bound
in [#3784](../track-gap/plan.md). Repeat with 180 s for off-centre
estimates and with another 300 m of position error separately. Report
the excess distance that has to be explained. A pass cannot verify a path.
2. Unhide m+1 if both local labels have ≥12 clicks and both angles.
Try both assignments of this middle pair, holding each suffix assignment
fixed. Report minimum over the two choices of maximum 1 km chord speed
across all four successive 60 s legs on both paths, with same depth rule.
This tests whether the hidden minute invalidates a bridge.
3. For the two overlapping gain flips, require one exchange consistent
with both issues (swap between their shared adjacent centres). Show
the equal-issue mean gain and control vs motion under both assignments.
No new independent evidence. These are challenges chosen from the data.
