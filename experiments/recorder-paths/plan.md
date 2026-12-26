# Can one moving caller realize the links between neighbouring recorders?
Performed by: @weals-theater · OpenAI Codex.

26 December 2026. Exploratory, before new scores. Closest study is
@NikitaZhidkov's [#2761](https://github.com/DenisSergeevitch/whales2human/pull/2761).
It challenged the random relabelling of calls and found 268 forward
links and 194 backwards with bounded slopes, about 74 more forward.
Here one *entire* fitted family must share a physically possible
caller path, rather than independently switching labels at each event.
A sequence of three or more labels can require nonzero movement even
when each adjacent pair has a common nearest-receiver boundary.
The earlier counts, the 20 s detection hole and the fit code are known.
We checked input hashes, field names, shapes and the authors' README.
No movement bounds, families or alternative scores have been computed.

## Scope

Use [S2761K](../../SOURCES.md#s2761k-right-whale-up-calls), Kang, Schliep,
Gelfand, Yack, Clark and Schick, release
[cabeef2f](https://github.com/bokgyeong/WhaleCallHawkes/tree/cabeef2fea3b6882718c9fe282a90cab0926e610),
real/data/ccb.RData, SHA-256
2f2b92328cc8224da2acd6e920f9bcb4f1c1ae98fca679f584727bfa6b24ba63.
No separate licence stated. Keep input, positions and per-call outputs
local. All 2,750 detection times and recorder marks, 2–10 April 2010 in
Cape Cod Bay, nine consecutive days in **one reused encounter**.
Right whales, no sperm whale inference. No pooling with #2831.
[The authors](https://github.com/bokgyeong/WhaleCallHawkes/blob/cabeef2fea3b6882718c9fe282a90cab0926e610/README.md)
describe ts as detected call times in minutes since 2 April at 00:30:00,
marks as recorder indices and both location columns as **recorder**
locations. No caller, recipient, audibility or source position is known.
This is a retrospective feasibility audit, no acoustic class comparison,
behavioral horizon or prospective forecast. The classifier is the
first recorder, assumed in the geometry to be the nearest to a sound
travelling directly at 90 km/min. This interpretation of detection time
is conditional, not established by the field descriptions. Include
also the case of emission times below. Never infer silence.

## Generate candidate families

Use the verified #2761 review_check.py read and Bay, exactly as in
held.py, both forward and reversed. Default near 10 km, decay .151/min,
curve .6 and slope spread 2. Use the greatest penalized likelihood
from its default start and eight starts made by multiplying that solution
by independent uniform [.3,1.7] values using NumPy default_rng(1)
restarted per direction. Abstain if the forward and backward link totals
differ from 268 and 194 by more than 1 respectively, or timestamps do
not strictly increase after sorting. Repeat with group=m for separate
receiving recorder strengths as in the parent review. Keep the scores
even when the direction disagrees.

Condition on all observed events and these fitted parameters. An event
at recorder i and time t is a root with weight the fitted interpolated
background there. Each earlier event j at s contributes weight
exp(−.151 (t−s−Dij/90)) times the fitted own rate coefficient for i
if its label is i, the fitted neighbour rate coefficient for i when
0 < Dij < 10 km, zero otherwise. Require t−s−Dij/90 > 0. D is the
released distance matrix. From the reviewer's fit the own coefficient is
z[8K+i] times recorder count divided by Iown[i], the neighbour coefficient
is 100 times z[9K+group] divided by In[group], group=0 in the common fit.
Use the fitted exp linear predictor clipped at −40, 8 at knots as
in Bay.fit and linearly interpolate intensities. Normalize each row,
including root. Independently sample one parent per event conditional
on this model. Check the sum of all neighbour probabilities against
the fitted link total within 0.1. Ancestry is imputed, not observed.

Use 2,048 forests per fit, one uniform per event in sorted order per
forest (root first then previous calls in chronological order), NumPy
default_rng(3510) restarted per fit. A family is a connected component.
Keep every within-recorder edge. Count how many between-recorder links
must be cut to allow each remaining component to use its own single
caller. This allows arbitrary numbers of unrelated roots. Report
mean and central 90% empirical range (5th and 95th percentiles,
NumPy linear) across draws, Monte Carlo SE of means and the ratio of
mean cuts to mean neighbour links. These are assignment uncertainties
at fixed parameters. They do not measure between-encounter variability.

## A constructive upper bound on required cuts

For the geometry alone project one common position per recorder using
x=(longitude−mean longitude) cos(mean latitude) ×6371 km and
y=(latitude−mean latitude) ×6371 km, angles in radians, means over
the ten recorders. Abstain on inconsistent labels or positions, or
if any pair distance differs from the released D by more than .2 km.
No land, depth, acceleration or animal clearance constraints.

The closed nearest-recorder cells are intersections of half-planes
u_ij · x ≤ u_ij · (s_i+s_j)/2 for each recorder location s_i against
every j, where u_ij is the unit vector from i to j. Use every site
and every noncollinear triple circumcentre as candidate anchors.
Skip linear systems with absolute determinant below 1e−10 for unit
rows. At each centre permit every cell that contains it, with 1e−8 km
numerical tolerance. Deduplicate the resulting sets of allowed labels.
One shared anchor is sufficient. For a finite sequence of distinct
detection times one can displace each point arbitrarily little toward
its desired recorder to make that receiver uniquely closest. The
changes can be so small that any positive speed cap holds, even after
subtracting travel times. Verify that no accepted multi-label set is
an accidental numerical tie by rechecking circumcentre membership using
exact rational arithmetic on decimal projected coordinates. If the
check fails drop that candidate. Shared boundaries can be very special
places. This is an existence claim without a frequency or likelihood.

For every node and allowed anchor set compute minimal subtree cuts.
An edge to a child at the same recorder requires its parent anchor.
For another recorder take the smaller of child cost with the same
anchor, or one plus the child's cheapest allowed cost. Sum over
children, then take the smallest root cost. Include a second, stronger
test allowing only anchors with at most two labels (every singleton
and every pair occurring together at an accepted centre). It rules
out three-way centres. This upper bound does not search moving paths.

## A lower bound with motion allowed

A path at speed at most v km/min connects observed events Δ minutes
apart only if their cell distance is at most
v (Δ + 2e)/(1−v/90). Indeed the minimum distance to the recorders
is 1-Lipschitz along the path. Each detection time may be wrong by e
minutes. If times are emission times use denominator 1. Compare each
pair of calls *anywhere* inside a family. Primary v = 3.7/60 from
the reference speed in #2761, e = .001/60. Neither is a hard
biological limit. Repeat with v=14.8/60, e=2/60 and each cell half-plane
moved outwards by .1 km. Also try a strict nearest-label alternative
with all half-planes moved inwards by .05 km at the primary v and e.
The last requires each call to be well inside its assigned cell and
is not a bound on the original question.

Certify a lower distance by projecting the cells onto each of 360
directions at integer degrees. For each direction u, upper-bound the
support function of a cell by writing u as a nonnegative combination
of two constraint normals and using the same combination of their
right sides. Take the smallest such bound or infinity, discarding
determinants below 1e−8. For each pair take the largest separation
−h_i(u)−h_j(−u), subtract .001 km for numerical caution and floor
at 0. Each conflicting pair requires a cut on its tree path. Count
one mandatory cut per family containing at least one conflicting pair,
a conservative lower bound. Also count families still incompatible
after ignoring the location of any one call, meaning no single call
touches all conflicting pairs. This covers one erroneous recorder
assignment per family, not systematic detection losses.

## Prediction, controls and limits

The main prediction is that at least 90% of between-recorder edges
in the common forward fit can remain in one-caller components by the
constructive test (mean cuts / mean links ≤ .10, including two Monte
Carlo standard errors of the mean of cuts−.10 links on the safe side).
A threshold for a large ambiguity, not a test of #2761's 55-link
difference. If the lower bound exceeds .10 by the analogous rule,
retire it. Otherwise unresolved when the constructive test falls short.
Report both directions, both strengths and all sensitivity readings.

Check the tree computation against exhaustive subsets on 300 random
trees of 2–10 nodes, each new node choosing an earlier node uniformly
and a uniform recorder, default_rng(3511). Check the projected lower
distances independently by linear programming on all 45 pairs at
the same directions. Test 1,000 made-up paths of 20 calls on a
straight line, start uniform in the recorder bounding box, heading
uniform on a circle, speed uniform from zero to 3.7 km/h, every
minute from emission time zero, same RNG restarted. Add travel time
to the nearest recorder. No path may trigger the primary lower
bound. As a contrasting planted response, sample 1,000 recorder walks
of 10 calls 1 minute apart, starting uniformly, each call answered
by a different caller at a uniform neighbouring recorder (<10 km
in D), locations at the recorder sites, RNG continuing. Report
the share with any conflict, including after one bad label. As a
hard negative for identification, repeat alternating only the
first two labels of each walk: different callers can still fit at
one cell boundary. No interpretation if exhaustive, projection or
straight-line checks fail. Simulations test the geometry given a
family, not the ability to estimate that family.

Splitting a fitted family does not explain why the timing occurred.
A stationary construction is not a stochastic model of whale behavior.
Conversely incompatible families may be mistakes of the fitted model
or of first-receiver attribution. Neither a true response nor its
absence is identified. The next discriminating observations would
be call-level positions and timing errors or simultaneous tags with
independent caller assignments and observation of the listener.
