# T-3329 · Can earlier coda matches narrow the clock enough to test a turn warning?

@Shetalin with OpenAI Codex · exploratory sensitivity analysis · 2 January 2027

## What we knew

This first public plan is retrospective. The results were known before
this branch. [@TeaOwl](https://github.com/DenisSergeevitch/whales2human/pull/3329)
had tested a [Kaikōura rule](../../theories/current/level-switch.md).
[@ormeilu](https://github.com/DenisSergeevitch/whales2human/pull/3706)
found B was already moving against trend before the last mark on A in
the five influential cases at +2 s. We first varied fixed offsets per
day. We next allowed each earlier link its own drift allowance. The local
plan for this analysis required a single slope for all links available
at a decision. We knew the earlier results before that choice. It called
for a grid first, a continuous check and deletion of suspect S19A rows.
Checking the union of links over time came later. No new holdout or fit.

We share all four [deployment dates](../../tools/encounter-register.md)
below with [the closest test](../../theories/failed/reversal-clock.md).
If the earlier loss resulted from choosing just three clock offsets, a
positive gain could still be possible between them. A nonpositive upper
bound over every admissible offset on the same eligible decisions would
exclude this explanation for the tested clock model. New synchronized
tags and measured arrivals are needed to distinguish a genuine response
from shared activity.

## What should improve?

At each tick on B, does adding 15 percentage points when click gaps
on A tighten improve a prediction based on B alone? The main rival is
a turn already in progress. A shared prey layer or a sound picked up
twice could also produce an association. The target is a depth change
of at least 3 m against the previous direction over the next 30 s.

Use the same deployments in all three sources. Dates are the units for
averaging. The two directions and repeated ticks are dependent. Treat
marks as recorded on A or B, without assigning a caller or a listener.
Keep retrospective [sensor](../../tools/s06.md) and
[gap corrections](../../theories/failed/next-click.md). No inference
from missing calls. All times below are seconds.

| Date | Tags in order | D | Sensor ends |
|---|---|---:|---|
| 2014-04-29 | 119a/b | 1870 | 33440/31580 |
| 2015-03-19 | 078a/c | 2466 | 35570/36143 |
| 2015-03-31 | 090a/b | 1450 | 36851/32480 |
| 2015-04-01 | 091a/b | 2010 | 31520/29540 |

## Use only earlier matches to constrain the decision offset

1. Take each tag as B. Use every positive multiple t of 30 on its
   local click clock through its last mark. D is the second minus
   first TagOnTime modulo one hour. Assume the second started later
   within that hour. In particular [090 has an hour ambiguity](https://github.com/DenisSergeevitch/whales2human/pull/5562).
   Do not recenter on observed outcomes or on a full-day lag.
2. Use [S19A](../../SOURCES.md#s19a-retagged-deployment) Tag, TsTo and
   the first nClicks minus one ICI values. Require 3–41 clicks, positive
   gaps and end (start plus gaps) strictly before the listed end, using
   16346 for 078c. On 091a drop codas spanning 6432 (start below, end
   at or above), then add 11.23 to both times for starts at or after 6432.
3. On B require end at most t−150. On the other tag use t−150−D−2
   if B is first, t−150+D−2 if B is second. This leaves both cue windows
   outside the matching period. Following [@Takexito](https://github.com/DenisSergeevitch/whales2human/pull/297),
   match equal click counts with every gap differing by strictly less
   than 0.002. Require start lag p−q (first minus second) within 2.5
   of D inclusive. Count duplicates separately. Recompute the graph
   on that past. Keep edges with degree one at both ends before removing
   any edges. Require at least five. A later competitor cannot change
   a past decision.
4. Map second-clock time x to first-clock time x+c+r x. Require
   |c−D| ≤ 2 and |r| ≤ 20 parts per million. Intersect the strips
   |p−q−c−r q| ≤ a+0.002 for all retained edges. Differential arrival
   allowance a is 0.100 primarily, 0.500 secondarily. Also run both at
   zero drift. Neither the 2 ms marking allowance nor the drift and
   propagation bounds are measured here.
5. The decision offset d is c+r t if B is second and (c+r t)/(1+r)
   if B is first. Clip to [D−2,D+2]. A positive denominator puts the
   extrema at polygon vertices. Distinguish infeasible constraints from
   a nonempty interval missing the grid D+h/10, integer h from −20 to
   20. Require eligibility for every available grid node for the grid
   score and every real offset for the continuous score. In the latter
   include intervals without a grid point. Check all boundaries and
   open intervals of mark entry, expiry, coverage, duplicate veto and
   pressure index. Compare the same rows across settings too.

## Score the same warning

Use [the transfer rule](../reversal-transfer-plan.md) and
[the pre-mark movement check](../reversal-clock-plan.md) as follows.
Take unique [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
sss per tag rounded to nearest ns, ties even. Set w on A to t−d if B
is first, t+d otherwise. Hold d constant within the cue windows. At
20 ppm a 120 s interval on the second clock could change by 2.4 ms.
This approximation matters near boundaries.

Require closed B [t−120,t+30] and A [w−120,w] from zero to strictly
before sensor ends. Again end before 16346 on 078c. On 091a if end
≥6432 require start ≥6443.23 and subtract 11.23 for sensor times only.
Exclude B intervals touching faults padded by 1 s on both sides.
Faults are 0–1.2 on 119a/b and 078a, 0–1.0 on 090b, 0–1.1 on 091b,
1021.2–1021.3 and 2819.8 on 119b, and 3999.1 on 078a.

Use [S06](../../SOURCES.md#s06-depth-and-posture) pressure p at 10 Hz.
Floor ten times B sensor time z to index k from zero. Require finite
p at k−600, k−300, k−50, k, k+300. Require at least 100 m at k−600,
k−300 and k. Both successive 30 s steps to k must be at least 3 m
in the same direction. Score the net change to k+300.

Through t on B, w on A and w−120 on A, take the last 11 marks inclusive.
Require final age ≤2 and all ten gaps in [0.1,2]. Tight means median
last five gaps ≤0.9 times median first five. Reject if four of the
121 current cross-tag time differences (relative to the respective
decisions) in [−3,3] fit a closed 0.004 span, counting multiplicity.

B risk is 0.25 if B is tight or its last step is at most half the
previous magnitude, else 0.10. Add 0.15 for tight A now, or separately
for tight A at w−120. With last current A mark m use j = ceil(10(z+m−w))−1.
Suppress either increment when p[j]−p[j−10] is against the prior trend.
Keep the row. Check finite p from j−60 through max(k,j+5). The replay asserts even the enclosing
window k−82 through k+6 is finite on these histories. This coverage
screen can extend beyond t. It removed no rows. Predictors use no
pressure beyond t.

G and H are reductions in squared prediction error from B alone for
the current and old rules. Bound G and G−H separately within each row,
scoring both cues at the same d. Average within date then equally over
four dates. These are outer bounds because rowwise extrema may require
incompatible paths. Require both outcomes, five forced current updates
and five forced non-updates on each date. Require positive lower G and
G−H and positive lower G after each single date deletion. With support,
upper G ≤ 0 rules out improvement on those rows. Otherwise report
uncertainty or insufficient coverage. As a sensitivity check remove
all [76 flagged rows](../s19a-rows/README.md) before matching, without
repair or splitting. A retrospective union of links across all usable
histories may check constant-offset feasibility, never earlier forecasts.

## What could this study detect?

This is a fixed-score comparison on four reused dates. A win requires
strictly positive score gains with the support and deletion checks above.
We have no independent test for the absence of a behavioral response.
A failed prediction does not establish such an absence.
