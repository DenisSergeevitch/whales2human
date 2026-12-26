# T-2905 · At four buoys only 3 of 108 short pairs still fit the flat surface delay bound

**On selected Norwegian foraging tracks, 105 of 108 pairs consistent with a surface return at the reference buoy fail a necessary four-buoy timing condition.**

**The detector excludes all 277 simulated surface returns.**
The [reference picker](../../experiments/s09_3of4_pace.py#L469)
requires at least 25 ms between peaks. In the 277 supplied geometries
the largest exact delay bound at the selected reference is 26.6 ms
for B or C and 14.5 ms for A or D. Thus A and D cannot admit an
exact return when used as reference. Even with B or C, the source
must be nearly underneath, roughly 70° or steeper below horizontal
as seen from the surface above the receiver. This selection could
give the observed result even if surface returns were common.

If a sound travels straight to a receiver and also bounces once off a
flat surface, reflect the receiver across that surface. The two path
lengths differ by at most the distance between the receiver and its
image. Divide twice the depth by sound speed. All four recorded delays
must fit their respective bounds **in the same time order**. Fixed
clock offsets cancel. A pass does not require a common source position
to exist. This deliberately weak check can exclude a path.

For the angle bound, write h for receiver depth, z for source depth
and L for the mean of the direct and mirror distances. Their difference
is 2hz/L. By the triangle inequality L is at least the distance from
the source to the surface point between the receiver and its image.
So z/L cannot exceed the sine of the angle above. A 25 ms exact gap
requires a sine of at least about 25/26.63 for the deepest selected
reference. The timing allowance in the screen relaxes this constraint.

I reused [T-1469](s09-3of4-pace.md). Of 15,301 click rows, 1,786 lack a
fourth arrival. Among 349 close pairs, 13 lack matching geometry on
11 December 2023. Six dates supply the remaining 336. At ±1 ms per
arrival the two tables separately leave 1/80 and 2/28. Omitting any
one date, at least 33/35 of one-buoy candidates fail (minimum fraction
when 24 December goes). With no allowance 0/28 survive. At ±3 ms
22/164 survive. The denominator changes with the tolerance.

**No claim of independent pairs.** The 108 candidates at ±1 ms come
from 40 track pairs, counted as unordered track IDs within table,
wave, date, file, segment start and reference. Two track pairs on
24 December 2023 account for 50 of the 108. In the ordinary file
172/212 contribute 37 and 37/212 contribute 13. Both share track 212.

In the ordinary clicks file, rows 310 and 634 are 25.5 ms apart at
the reference but 381, 475 and 128 ms apart elsewhere. Rows 493 and
1253 also differ by 25.5 ms at reference, then 7.5, 0.5 and 0.5 ms.
Only the second passes. A post-score check finds **all three** survivors
have two receivers with differences of at most 1 ms. Reusing peaks
could explain such small differences. Their pulse identities remain
unverified. The output now lists all three, with the original counts
unchanged.

**Selection matters.** The [parent detector](../../experiments/s09_3of4_pace.py)
requires peaks 25 ms apart and uses a 40 ms track continuation floor.
The observed range is 25–40 ms. Of 336 pairs, 333 already have different
track IDs, including all 108 candidates. This is a restrictive sample
of hunting clicks with preselected directions. It cannot measure how
often codas echo, how many clicks came from two animals, or the
accuracy of an echo classifier. Unknown drift, depth changes away
from the nearest geometry, wrong pulse indices, bottom reflections
and refraction are outside the test.

**Controls check the timing formula only.** At all 277 supplied
geometries the injected mirror delays pass the four-buoy formula.
For a source 500 m deep at the horizontal centroid, the reference
gaps range from 8.83 to 23.73 ms. **None reaches the detector's
25 ms minimum.** Corrupting one nonreference channel by 50 ms
breaks every fit. A uniform 5 ms copy also passes the formula at
every geometry and is also below the picker minimum.

The geometry and track-pair counts above were checked after review.
To reproduce them with [the original code](../../experiments/surface-delay-budget/check.py),
take the extrema of `gap[0]` in `controls` once per geometry and of
`2000*abs(xyz[0][2])/C` grouped by the reference letter. For pairs
passing the reference test at 1 ms, count the keys
`(prefix, key, tuple(sorted((track, other))))` using the variables
at the yield in `pairs`. The planned majority was met only within
the selected sample.

## Scope and checks

An independent vectorized recount agreed on exclusions, the primary count, both timing stresses, date omissions and controls.

Check the same pulse index and independently timed direct and reflected arrivals on continuous coda recordings.

[S09](../../SOURCES.md#s09-whalesonic) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2905](https://github.com/DenisSergeevitch/whales2human/pull/2905). [Plan](../../experiments/surface-delay-budget/plan.md) · [Replay and credits](../../experiments/surface-delay-budget/README.md) · [All counts](../../experiments/surface-delay-budget/result.txt).
