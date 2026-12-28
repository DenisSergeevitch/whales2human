# Can a clock from other clicks support two close receivers?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379)
fits each sw090 conversation separately. Its two subtracted B
offsets differ by 92.3926 ms and the horizontal spacing was free.
On that **same spent day**, can a single affine time map fixed from
other detections support both smooth fits with the tags within 20 m
of one another at every common time, where **no constant offset**
could do so even allowing one bad series and arbitrary emitters?

## What would be new

* [#297](../../theories/current/pair-range.md) and
  [#1940](../../theories/current/cross-view-callers.md) fit clocks
  from shared codas. Arrival differences include propagation.
  A minus B moved about −5.65 ppm. The
  [#429 follow-up](../../theories/failed/thirty-checks.md)
  reports a change of about 21 ms/hour on search clicks too.
  [#3278](https://github.com/DenisSergeevitch/whales2human/pull/3278)
  takes a clock from codas to search clicks. Here reverse that
  direction and use no coda intervals or caller credits in calibration.
* [#489](../../theories/failed/receiver-bound.md) bounded separation
  at different arrival times under direct propagation, without
  constructing paths. Take 20 m from its synthetic demonstration
  as a test scale only. [#3201](https://github.com/DenisSergeevitch/whales2human/pull/3201)
  uses common offsets for adjacent switches on another date.
  Here allow reflections in the exclusion too and require simultaneous
  three-dimensional separation throughout each constructive fit.
* We know the coda timings, earlier clock and movement studies and
  the separate spline fits. No new clock fit, compactness certificate
  or exclusion score has been computed for this test. One date,
  31 March 2015 off Dominica, overlapping S01. No behavioral target,
  hearing test, animal count, new encounter or progress claim.
  Incorrect links, range change, missed paths and clock drift can
  all change the outcome. A timing map need not be the hardware clock.

## One map fixed without the target marks

Use ms. A reads physical time. Convert B time t to b + q t, q > 0.
Verify [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Marques supplement f35af43 and original tag teams including DSWP,
clall.txt SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Separate terms unclear. No release of source records or locations of
specific search clicks. Take sorted distinct sss seconds, exact decimal,
on sw15_090a and sw15_090b. Discard the closed A intervals 12000–13000
and 28700–29600 s, B intervals 10500–11600 and 27200–28200 s.
These broad cuts cover both #3379 windows with over 300 s to spare,
checked again before testing. Use no other columns except tag.

1. Use the rough 1,449,720 ms A minus B origin O of #429.
   Group A times and B times plus O by floor(time/30000).
   In each common block try every integer lag O−500 through O+500
   ms. Connect all A,B pairs whose **original** A−B lag is within
   3 ms inclusive of that lag. Retain edges unique at both ends
   at that candidate. Maximize retained count, breaking ties by
   smaller absolute deviation from O then smaller lag.
2. Require at least 12 retained edges covering at least half the
   marks on **each** side of the block. These cutoffs demand a
   shared train instead of isolated coincidences. Each passing
   block votes once with x = median retained B time and y = median
   retained A−B lag. For even sizes average the two central values.
3. Take m = median of (y_j−y_i)/(x_j−x_i) over all block pairs at
   least 3,600,000 ms apart in x. Set q = 1+m, b = median(y−m x)
   across all passing blocks. Keep exact rational values. Require
   four or more blocks, at least one such long pair and |m| ≤ 50 ppm
   (the rate cap in #489). Report the full range of rates on deleting
   each block with long pairs still available, and count unsupported
   deletions. There is no inference from the number of clicks.
4. Rerun the entire block selection with O shifted by −60, −30,
   −10, +10, +30, +60 seconds, one at a time, keeping the original
   time exclusions. Require strictly more passing blocks at the
   nominal origin than in each decoy. If any gate fails, report
   calibration inconclusive. Do not recenter, replace or tune the map.

## Fixed targets and acceptance

Use the [#3379 input and spline rules](https://github.com/weals-theater/whales2human/blob/d42dc2e5a395ddc19c77fd975cdbbefe52a7d647/experiments/smooth-source/plan.md).
Pin the four SHA-256 values of its reader. DSWP and Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment), aab40e2,
@lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
links 986269c and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2, sw15_090a/b pressure. S19A and links are link-only. S06 is CC BY 4.0.

Header line one. Unique links at both ends within sw090a/b, require
(Tag, REC, Bout) as at 2092/2377 or 2173/2460. From TsTo add positive
finite successive ICI fields up to nClicks or first failed gap.
Pair elapsed times from the two row starts within 1 ms inclusive,
unique both ways. Veto either mark within 1 ms inclusive of another
row on its own tag, deployment-wide. Keep 34 series / 156 pairs and
42 / 226 respectively or stop. No relinking, pooling or other filter.

For each excerpt allow its own stationary point source at depth
(0, 1000] m and two moving tags with distinct fixed horizontal bearings.
Keep one (b,q) across the gap. No assumption about where the animals
were in between. Surface planar and fixed. Each paired mark is a
distinct emission with no spacing floor and a direct or single surface
ray per tag, arbitrary unmarked rays, slant distance ≤2 km. C=1500 m/s.
Require speed ≤5 m/s and acceleration ≤2 m/s² in **physical** time,
and each timing correction strictly inside ±0.5 ms on its local clock.

Use #3379's exact 10 Hz pressure checks, plus one extra sample at each
end. Require indices strictly after 3 s and before 36851 s on A or
32423 s on B. All pressure depths must agree to within 1 m. Keep
splines in local ms at step H=500 or 250, coarser first. Apply the
first- and second-difference bounds using physical steps H and qH.
For rational controls verify strict intersections for emission length
using C times **converted** time minus distance at the local endpoints.
Check signs before squaring and bracket arrival to <10⁻⁶ local ms.
The exact search acceptance is independent of numerical proposals.

Require both trajectories to cover the union's full span from the
earliest to latest possible reception across both tags within each
excerpt. Throughout that span require simultaneous 3D separation ≤20 m.
For instance split at every transformed knot on either track. For
the relative cubic R on a piece of length h the Bézier controls are
R(0), R(0)+hR'(0)/3, R(h)−hR'(h)/3, R(h). Checking all four norms
suffices by convexity. Use rational sine and cosine for the bearings.
A failed numerical search gives no exclusion. Report all fitted bounds,
ray counts, shortest gaps and maximum certified separation by excerpt.

## Excluding all constant offsets

The alternative is deliberately generous. Permit a different source
for every pair, any choices of direct and reflected rays and no
acceleration requirement. Keep the 5 m/s speed and depth tube.
Let D bound physical separation at simultaneous times (mm).
For arrival times differing by u ≥ 0 ms, tag positions at the two
receptions are at most D+5u apart. When exactly one ray reflects,
mirror its endpoint. This increases squared endpoint distance by
4 z_A z_B. The triangle inequality for paths from a common source
therefore requires, for **any** ray choices,

    (1500 u)² ≤ (D+5u)² + 4 Z_A Z_B.

For each local mark T use the smaller of the two upper depths from
pressure samples k = floor(T/100) and k+1, in mm,

    Z = min_k [1000 p_k + 1000 + 5 r (|T−100k| + 0.5)],

where r is 1 for A and q for B. Put L = 1500²−5². The largest
admissible u in this relaxation is

    U = (5D + √(1500² D² + 4 L Z_A Z_B)) / L.

Intersect across all marks the closed intervals for b centred at
T_A−q T_B with half-width U + 0.5(1+q). Empty intersection refutes
the specified distance cap. Nonempty is only a necessary check.
For q=1 find the least D surviving these inequalities to a 1 mm
bracket by monotone bisection from 0 (double a 1 m upper trial until
it passes). Repeat after omitting each **whole linked series** in turn,
holding all other links fixed. Use exact rational arithmetic or
outward square-root enclosures below 10⁻⁶ ms, accepting exclusions
only when the outer intervals are disjoint. Retain the limiting pair
indices, worst omission and its bracket. Also report whether b from
the search detections lies in the intersection at the fitted q and
D=20 m. As a sign control repeat the free-intercept screen with
q=1−m, the opposite apparent drift.

## Verdict and controls

A discriminating result needs **all** calibration gates, exact fits
for both excerpts with the *unchanged* calibrated line, and exclusion
of every constant offset at D=20 m even after any single series loss.
If the fitted intercept fails its own necessary check, reject that
map at 20 m. If a constant survives, the contrast is unresolved.
If the solver finds no witness despite passing the necessary test,
leave feasibility open. Also report the constant comparison alone if
calibration fails. Do not interpret the clock choice as measured range.

Before the field score test a planted affine clock inside the search
window with four or more qualifying blocks spanning over an hour.
Require exact recovery on noiseless data and no support at displaced
origins. Test coincident edge ties, repeated detections, insufficient
span and empty lists. Check the geometry with a stationary synthetic
source, a reflected endpoint, a violation of the separation cap and
an internal knot. Independently recount calibration and verify the
key interval and trajectory certificates. Never use clock or distance
gates to choose which target pairs survive.

## Input pins

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  s19a.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  sw15_090bprh10.mat
```
