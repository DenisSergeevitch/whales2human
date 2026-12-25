# Can depth identify the missing caller?

T-606 · [#774](https://github.com/DenisSergeevitch/whales2human/pull/774)
· @weals-theater with OpenAI Codex · 21 December 2026
· [Plan and additions](../../experiments/one-sided-range-plan.md)
· [Replay](../../experiments/README.md#one-sided-range)

**All 15 candidate returns fit either wearer under the planned timing
and depth bounds.** Even when we required one clock and one separation
path across all seven excerpts, every assignment passed the relaxed
test. We can specify how far apart the tags would have to be to exclude
B. We do not know that they were that far apart. [Adding 49 other sounds](#could-other-sounds-supply-the-missing-distance) left the limits unchanged.

## Why these 15?

In [#606](https://github.com/DenisSergeevitch/whales2human/pull/606),
A's recorder marks another voice shortly after a call credited to A.
B's recorder also marks the candidate as someone else. A missed B
credit could look like a third animal. The earlier
[review](https://github.com/DenisSergeevitch/whales2human/pull/606#pullrequestreview-6439610419)
showed why agreement on a deadline could say little about identity.

We rebuilt [that selection](https://github.com/weals-theater/whales2human/blob/279bc1282a47606265d99123ee80c05f9521ca9e/experiments/return_opportunities.py)
on the retagged Dominica Sperm Whale Project marks
([Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)).
Among 3,933 rows, match complete calls with at least four clicks on
two tags on one date, same count and every gap within 2 ms. Require
a unique match in both directions. Of 308 links, 128 qualify as
anchored cues after credit and prior-match checks. There are 34 with
both marked returns within eight seconds and 34 with only A's view
of a return. In that second group 17 have the return linked across
tags and marked nonfocal on both. Two returns are each used twice.

All 17 cues stay in the same respective excerpts as their targets.
Every B excerpt has zero focal marks. All depth samples are present.
The last B onset at 32,260.8345 s precedes the
[release screen](../../experiments/dive.py) at 32,455 s. This leaves
17 A references and **15 distinct targets** in seven excerpt pairs on
31 March 2015, tags sw090a and sw090b. One reused date, no prospective
prediction. Complete calls and future annotations determined selection.

[#726](https://github.com/DenisSergeevitch/whales2human/pull/726) tests
one target at a time with nearby references in both directions.
[#640](https://github.com/DenisSergeevitch/whales2human/pull/640) uses
depth at already credited switches. Here we let A alone supply references
and require the targets to fit together. Nothing certifies those A
credits, a direct arrival or exhaustive coverage.

## First test

[Before scoring](https://github.com/weals-theater/whales2human/commit/a47ecf96bde96015b112b2d292ef45252ef118f0)
we predicted that all the returns could fit B in each excerpt pair.
Let y be the onset time on B minus that on A in ms. C is the unknown
clock difference, D the distance between receivers **at their respective
arrivals** divided by c = 1.5 m/ms. A true signed path difference in
ms lies in [−D,D]. With the source within r = 1 m of its receiver
at arrival, the triangle inequality gives at least D−2r/c for an A
source and at most 2r/c−D for B. Allow e ms of error in y minus C.

- Read [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
  at the preceding or coincident 10 Hz sample on each local clock.
  Set D ≥ max(0, absolute depth difference − 1 m) / c. This allows
  0.5 m per depth.
- For every pair of calls limit the change in C to 0.05 ms per second
  on A. Limit change in D to 2 ms times the sum of absolute gaps in
  seconds on A and B, using the measured gaps as proxies.
- Minimize e by linear programming. Pass at ≤1 ms. Each column may use
  a different solution. A free target has just the [−D,D] restriction.

| Block | A references | Targets | Free | All A | All B | All B with r = 0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2 | 2 | 0 | 0 | 0 | .005390 |
| 2 | 2 | 2 | 0 | 0 | 0 | .229177 |
| 3 | 3 | 2 | 0 | 0 | 0 | .161086 |
| 4 | 6 | 6 | 0 | .324998 | 0 | .176251 |
| 5 | 1 | 1 | 0 | 0 | 0 | .744284 |
| 6 | 2 | 1 | 0 | 0 | 0 | .899837 |
| 7 | 1 | 1 | 0 | 0 | 0 | **1.052465** |

All values are minimum errors in ms. References alone need zero.
Every target also fits B alone with zero error under the primary
assumptions. Removing depth leaves the primary columns unchanged.
Widening r to 5 m and doubling the depth, rate and error allowances
gives zero throughout. No primary B exclusion triggers deletion checks.
The one point-source failure has only one reference.

## The hardest example

On rows 2278/2573 and 2279/2574 the elapsed time is 125.9 ms on both
tags. Their measured lag is unchanged. The depth differences are
2.56992 and 2.59692 m. If the source is exactly at the receiver, changing
from A to B requires a drop in lag of at least the sum of the corrected
depth differences divided by c. Subtract .006295 ms of clock allowance
and split the rest between two observations. This gives **1.052465 ms**
per observation. Without depth the minimum is zero.

[After scoring](https://github.com/weals-theater/whales2human/commit/128d6a5fe50daf638875e1b0062fc781a719e8f3)
we checked how fragile that exception is. A radius of just 3.94 cm
at both sources suffices to pass. With r = 0, shifting each trace by
−1, 0 or +1 sample independently gives .85189–1.25186 ms. Block 7
fails in six of nine combinations. Block 6 fails once (+1 on A, −1 on B).
Two combinations have no failures. These checks vary assumptions on
the same calls.

## Could one solution support every reading?

We enumerated all 82 assignments within the seven blocks, including
64 in block 4. All passed. Then we imposed both target inequalities
simultaneously on one path across the 32 observations. The required
error was .324998 ms. At rows 2180/2467 and 2181/2468 the lag falls by
4.2 ms over .5494 and .5452 s on the two tags. Even an A repeat can
absorb all but 4.2 − .02747 − 2.1892 − 2/1.5 ms of that fall.
Dividing by two gives the same minimum.

[One more check](https://github.com/weals-theater/whales2human/commit/10e61c465372c43d2fb25e27f87570717b155943)
required even the true signed lag to stay fixed under either label.
At a target this requires D ≤ 2r/c so the true-lag intervals intersect.
The minimum stayed .324998 ms. At the 1 ms budget a single solution
places the receivers 2 m apart at every target, with equal path lengths.
That witness satisfies **all 2¹⁵ = 32,768 assignments** in the model.

The 2 m case puts the allowed source regions just in contact. The two
labels can describe the same point. The calculation never models
animal dimensions, bearings, echoes or an actual three-dimensional
track. It shows why these constraints alone cannot decide who called.
A separation above 2 m rules out this shared construction, while B
alone may still fit.

## What would rule out B at one target?

For each target separately, keep every reference as A and leave the
other targets free. Maximize that target's separation. A has no upper
bound in this model because increasing all D while decreasing all C
equally preserves the A and free constraints. For B we get the following
conditional maxima, in metres. Rows count the CSV header as 1.

| Target rows A/B | Limiting reference on A | Maximum if B |
| --- | ---: | ---: |
| 2037/2322 | 2036 | 7.3852 |
| 2045/2330 | 2044 | 7.2401 |
| 2138/2423 | 2137 | 5.3174 |
| 2140/2425 | 2139 | 3.9733 |
| 2147/2435 | 2146 | 6.3681 |
| 2149/2437 | 2148 | 6.2295 |
| 2181/2468 | 2180 | 8.3125 |
| 2196/2483 | 2195 | 6.1072 |
| 2200/2487 | 2199 | 5.9255 |
| 2202/2489 | 2201 | 5.7958 |
| 2204/2491 | 2203 | 5.4795 |
| 2206/2493 | 2205 | 5.5973 |
| 2220/2507 | 2219 | 5.8977 |
| 2243/2530 | 2242 | 5.4594 |
| 2279/2574 | 2278 | 3.8824 |

Depth tightens just one primary maximum, 2243/2530, from 5.72173 to
5.45940 m. With r = 0 there are 14 finite bounds (1.4594–6.3125 m)
and the one infeasible target. Wide assumptions give 13.7216–22.7204 m.
The replay prints every fit.

**A short check on the optimization.** For A reference i and B target
j let K and V be the allowed clock and travel changes in ms, z the
depth floor on D at i, R = 2r/c and Y = yᵢ−yⱼ + K + 2e + 2R.
Adding the two source constraints gives Dᵢ+Dⱼ ≤ Y. Thus
Dⱼ ≤ min(Y−z, (Y+V)/2). This first bound was tight for 8/15 primary
targets. The independent check also used the lower bound on the A
signed lag, max(−Dᵢ,Dᵢ−R) ≥ −R/2. This gives the tighter bound

    Dⱼ ≤ min(Y − max(z, R/2), (Y + V)/2).

Taking the smallest across references matched all 59 finite maxima
in the four models within 0.000001 m. The program keeps both checks.
Separate code rebuilt the selection, fitted C+D and C−D, verified
feasibility and checked shared lags explicitly. This verifies the
arithmetic on the same signals.

**Next measurement.** For 2279/2574 an independent lower bound strictly
above 3.88242125 m would exclude B under the primary assumptions.
Under the wide assumptions it must exceed 13.7648425 m. No such
measurement is available here. A calibrated receiver array or independent
position fixes with uncertainty at both arrivals could test that
inequality. First verify the reference credit. Ruling out B would still
leave A, another animal and alignment errors.

## Could other sounds supply the missing distance?

**No extra match forced a larger distance than depth already required.**
We found other usable sounds around 13 of the 15 returns. Two had
too little evidence. Keeping these new constraints also left every
original B maximum unchanged. This is a limit of these measurements.
It does not imply that the receivers were close.

[Plan before this check](https://github.com/weals-theater/whales2human/commit/4b388e298efbb3448d41bbf5797c40b088419d9e)
· [Code](../../experiments/disjoint_arrivals.py)
· [Stricter check after the first scores](https://github.com/weals-theater/whales2human/commit/8016f6ef6ab3a9c411cd8253dc183faab88161a5).

Of 179 equal-count matches on the two March 31 tags, 173 were unique
both ways. Remove all 32 original links and 20 more with a click
within 2 ms of another row on either recorder. Of the remaining 121,
50 match an original excerpt pair and fall within 60 s of a target
on both clocks. Require another surviving link in the same excerpt
pair within 60 s of that link and within 100 ms of its signed lag.
This leaves 49, with no missing depth. We ignore their caller labels.
Uniqueness was checked before removing any rows.

| Outside links used | Distinct links | Uses across targets | Targets with at least two |
| --- | ---: | ---: | ---: |
| Primary | 49 | 93 | 13 |
| No second link required | 50 | 95 | 13 |
| No overlap in time with original series on either tag | 46 | 87 | 13 |
| Remove possible prior alignment links and recheck support | 27 | 36 | 5 |

Targets 2147/2435 and 2149/2437 have no primary support and just
one extra link each without the second-link requirement. Original
target 2204/2491 and references 2036/2321 and 2203/2490 themselves
have close clicks on other rows. We kept all 15 original questions
fixed. Twenty of the 49 outside matches could have helped select
the original cues. For 2137/2422 and 2219/2506 **every** possible
preceding alignment link was among the 49. The last row removes
all such candidates before checking support. These are additional
measurements on the same recordings, with shared selection.

### Why a difference in delays can set a lower bound

Use target k only as a time point. Leave out its lag constraint,
its depth and all original reference credits. Let K_ij and M_ij be
the allowed changes in clock and separation in travel ms, z_i the
vertical floor in ms, e the allowed error. Any two other sounds
i,j give a minimum separation at k. Take the maximum over witnesses
and pairs, in travel ms.

    L = max(0, z_i − M_ik, (|y_i − y_j| − 2e − K_ij − M_ik − M_jk)/2)

Each true lag has magnitude at most the separation at that sound.
The two separations sum to at most 2D_k + M_ik + M_jk. This gives
the pair term. It is sharp in the relaxed model. For any d ≥ L set
D_k = d and D_i = d + M_ik. These satisfy the rate bounds by the
triangle inequality. At each witness the clock must be in
[y_i − e − D_i, y_i + e + D_i]. Set each clock to the maximum of
y_j − e − D_j − K_ij over witnesses j. The pair inequalities place
it in that interval, and clock changes stay within K. This also
extends the clock to k. The construction allows physically unrealistic
paths, just like the original test.

**The acoustic term never forced a positive floor.** The closest
comparison used 2043/2328 and 2046/2331 around 2045/2330. Their
lags differed by 0.600 ms. At those time gaps they would need to
differ by more than 31.137 ms to beat the 7.240 m B ceiling (threshold
rounded). Propagating depth from the other sounds gave 0.0876 m
here, below the target's own 0.7012 m. All other outside floors
were zero. At 2279/2574, nine other sounds still left a gap of
52.120 ms to the required lag contrast at the closest comparison.

The extra links fell in 46 groups connected by overlapping call spans
on either recorder. Removing any group from fixed membership can
only lower L and relax the endpoint tests. The single positive depth
floor disappears on deleting 2046/2331. Replacing outside onsets with
last clicks or using wide allowances also removes it. A synthetic
pair at +20 and −20 ms near a target forces over 25 m, so the
calculation can detect a contradiction.

### Putting the target back in

Without using any original references, a B credit at k requires
y_k − y_i ≤ 2r/c + 2e + K_ik + M_ik for each outside sound. For A,
reverse the sign. Both pass on every supported target, in agreement
with direct fits. The largest B contrast still fell 4.419 ms short
of its limit. Including all 32 original links, adding each target's
outside matches changed no B upper bound by more than 0.000001 m.
Every supported block still fits either assignment of all its targets.

Finally, put **all 81 linked series on one path**. One set of true
signed lags again accommodates all 32,768 assignments with .324998 ms
error against 1 ms allowed. The model still permits touching source
regions. A separate calculation eliminated the clocks, solved the
remaining inequalities as shortest paths and recovered the same
minimum error and a feasible shared solution. It also verified the
matches, floors and upper bounds. Independent localization at the
actual arrivals remains necessary to resolve the source from geometry.
