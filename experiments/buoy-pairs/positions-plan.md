# Can actual positions realize the times?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**After** the [duration test](plan.md). Its primary majority failed
at 20/108. The common-depth test rejected the three single-pulse
candidates. Among all 336 pairs, 11 needed at least five emissions
under one source. We now test the remaining ambiguity, without
revising either decision. No position search yet.

Keep the original input pins, marks, grouping, eligibility and primary
assumptions. Use seconds and e = 0.001 s, v = 10 m/s, c = 1469.1 m/s.
In the first three tests allow an arbitrary constant clock offset for
each buoy **inside one example only**. Make no claim a single set
fits other times, even in that file. Report fit failures separately
from proved contradictions. Require the original 108 cases. All
thresholds for the earlier test stay fixed.

## Can source movement and the available reflection delays fit?

Of the 88/108 still open for two emissions, a gap with L > 0 from the
first plan must use both of them. Intersect [L,U] from these gaps.
If none has L > 0, skip this extra veto, since the time separating
the two pulses has no such upper bound. Split the common closed
interval at 1 ms steps from its lower end, shortening the last bin.
Keep an isolated point. For each bin [p,q], write δ for the actual
first emission's reflection delay at one buoy and g for the absolute
observed gap. At the second emission each of the two path lengths
has changed by at most vq. Let w = 2e + vq/c. The following union
must contain δ. Clip to [0,2h/c].

- If g falls in [p−w,q+w], allow every δ (both arrivals direct or
  both reflected).
- Always allow [g−2e−2vq/c,g+2e+2vq/c] for two arrivals of the same
  emission, either first or second.
- For one direct and one reflected from different emissions allow
  [g−q−w,g−p+w], [p−g−w,q−g+w] and [p+g−w,q+g+w]. These cover both
  pulse orders and overtaking.

Merge touching intervals. For each combination of one interval per
station apply the original simultaneous depth test to c times the
delay limits. If every combination in every bin fails, at least three
emissions are required. Count additions to 20/108. Ask whether that
alone reaches a strict majority overall and omitting each date. This
is a post hoc sensitivity question.

## Give constructive upper bounds

1. For all 336, force one stationary source to use direct paths
   only. Replace each [L,U] by [max(1 µs,g−2e),g+2e] and repeat
   the fewest-times calculation. A point on the line is an emission.
   Any fixed submerged location works. Adjust each clock to split
   its local residual between the earlier and later mark, withholding
   all other arrivals at that buoy. Count agreements with the lower
   bounds, including the new veto on the 108. The 1 µs floor avoids
   using one direct arrival twice. Allowing arbitrary unobserved
   emissions can yield biologically unlikely timings.
2. For every one of the 88, also seek a stationary source emitting
   twice. Test horizontal positions directly under A to D, then
   the horizontal centroid plus all east and north offsets from
   −600 through 600 m in steps of 50 m, east outermost. At each try
   depths 1, 2, 5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 125, 160,
   200, 250, 300, 400, 500, 650, 800, 1000, 1250, 1500, 2000 m. Round
   coordinates to nearest mm. At a fixed delay δ either g agrees
   with δ within 2e or the emission separation must be within 2e
   of g, g+δ or |g−δ|. Intersect those unions across buoys with
   [1 µs,2 s]. Try each interval midpoint in increasing order rounded
   to nearest µs. Pick the two closest matching distinct arrivals
   by absolute gap error per buoy, first in 1D,1S,2D,2S combination
   order on ties. D means direct, S surface. Put the clock offset
   at the mean residual, rounded to nearest ns. Retain the first
   verified example and report clock spread. Check the new veto
   rejects none of these or the original moving controls.

## Competing locations on the supplied clocks

For all 336 try fitting each supplied row as a direct emission on
the published clocks, without changing any assignments or adding
clock offsets. In ABCD order independently perturb each arrival by
0, −0.45, +0.45, −0.90, +0.90 ms, Cartesian product with D fastest.
Set the origin at the reference, and d_i to c times the perturbed
time difference from that reference. For each other receiver at
position P_i solve

```text
P_i · X = (||P_i||² − d_i²)/2 − d_i R,     ||X||² = R²
```

by linear substitution and quadratic roots, smaller nonnegative
R first. Depth positive down. Skip singular or nonreal cases.
Keep positions within ±25 km of the horizontal centroid on both
axes at 1–2000 m depth. Round to nearest mm and emission time
(perturbed reference minus R/c) to nearest µs. Seek two verified
positions farther apart than v times the absolute emission time
difference, first row outermost. This constructs a *possible* pair
of different sources. Check all individual predicted arrivals,
including the stationary fits, by rational squared ranges at ±e.
Ties in rounding go to even. No unsuccessful numerical search counts
as an exclusion.

Count the examples admitting both explanations, with and without
extra hidden pulses. Give dates, example positions and required clock
spread, and report how many remain undecided. No overlapping rows,
multiple settings or buoys constitute independent evidence. A shared
calibration, path labels, detection limits and sender assignments
would make this comparison stronger.
