# Can we close the gap between necessary and sufficient?

28 December 2026 · after [the first score](result.txt), before this calculation.
The [planned prediction](plan.md) failed. No primary exclusion in either
file. Of 51 link-bins, 39 have a stationary solution, 12 in the second
file remain open. The 1000 m stress gives two gradient exclusions in
that file only. Keep the primary model and all these scores.

Two further checks on all 51 units at the primary settings. No new
recordings or cutoffs. The first is a tighter necessary condition.
The second constructs a sufficient witness. Neither changes the first
verdict. Aim to classify every open unit. If neither succeeds on a unit
it stays open. Repeat for the 1000 m stress and rotated lag control.
Print indices and margins of the earlier gradient exclusions too.

1. For a pair with s>L, any point on the chord is within d/2 of one
endpoint. Its direction is within asin(d/(2m)) of that endpoint's true
direction. Combine the two measured polar angles by taking the span from
smaller to larger, expand each side by that angle and the cone radius,
clip to [0,π]. At range ≥s and polar angle θ the angle between the two
rays is at most atan2(L sin θ, s+L cos θ). This peaks at acos(−L/s).
Clip the peak to the span to compute the upper bound. Use twice the
sine of half that angle for g, retaining 2 if s≤L. Same slack and rule.
2. Seek a trajectory on the sphere of radius r equal to the floor.
Use the great circle in the plane of the axis b and normalized mean
measured B direction. If undefined abstain. Grid the polar angle from
the mean's polar angle minus 6° to plus 6° inclusive by 0.002°, towards
the mean's transverse component, dropping values outside [0,π].
For each grid point compute its path difference F. Try common clocks
centred on median(cy) minus F at the mean, then offsets +0.5,−0.5,
+1,−1,...,+30,−30 m. At each hit keep points within 3° of its measured
direction with |cy−F−clock| ≤ 2ce. Use 1e−10 radians and 1e−8 m **inside**
these limits. Propagate reachable angles forward, allowing arc length
≤ V(ΔtB−2e)−1e−8 m between hits. Select the first working clock, last point
nearest the centre then nearest preceding reachable point to its successor,
breaking ties by smaller angle. Split the timing residual equally with
opposite signs between A and B. Recompute both distances, emission times,
errors, angles and speeds. Follow constant angular speed on each arc.
Report maximum speed and errors. Grid failure cannot exclude a path.

Keep the stationary count separately. Repeat all positive certificates
by direct Cartesian substitution. Use `python3 -I experiments/ble-ray-speed/arc.py DATA_DIR`.

## Height audit, after constructing the paths

The unrestricted primary solutions close all 12 open units but inspection
found 15 of the 51 constructions below B. Keep the scores. For clarity,
count the original stationary and arc solutions with any vertex below B
or above 868 m relative to B (also report 900 m). Recheck the primary
solution in a hypothetical water column entirely above B. Flag a unit
impossible there if a measured elevation is strictly below −3°.
For solutions below B try only the same construction with the mean
direction raised to the horizontal at unchanged azimuth. Test the
constant witness at the original midpoint radius first, then the
original arc search at the floor. Retain the same timing and angular
checks throughout. Count any unresolved cases. No measured local bottom
or depth follows. This is a post hoc assumption check.

## The remaining boundary case

The height screen left one unit open (15:06 A file, minute 1, bin 2,
link 1). The independent check revealed its lowest stored elevation
is exactly −3°. Converting radians back to degrees had made it appear
very slightly lower. With a 3° closed cone the only horizontal or
higher direction for that hit is its own horizontal projection. Try
that direction at 2250 m as a stationary witness for the whole unit.
Require every other ray within the closed 3° cone and the same clock
slack. Use the exact boundary identity for the anchoring mark, taking
the first equal minimum. For an exclusion test, compare the distance
to each other cone at the 500 m floor with d from the plan, using the
full 3° only on that other mark. Otherwise retain open. Post hoc only.
