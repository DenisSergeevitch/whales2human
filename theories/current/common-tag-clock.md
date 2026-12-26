# Can one time map keep the tags within 20 m in both exchanges?

T-3435 · [#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**Yes, using a rate estimated from clicks outside both exchanges.**
One time map fits every selected arrival pair with smooth receiver
motion, allowing a stationary emitter in each exchange and some
surface reflections. A constant offset fails at 20 m even if the
emitter may change on every click and any one linked series is wrong.

This is a conditional geometry result on one reused date. Actual
spacing and hardware clock drift are unknown. Changes in travel
time also shift the apparent rate.

[Plan](../../experiments/common-tag-clock/plan.md) ·
[Replay, data and credit](../../experiments/common-tag-clock/README.md) ·
[All bounds](../../experiments/common-tag-clock/results.txt) ·
[Separate calculation](../../experiments/common-tag-clock/audit.txt)

## Why a constant fails

Suppose both tags recorded one emission. If they stay within 20 m of
each other, two direct paths can differ little in length. A reflection
may add much more. Near the surface even that allowance shrinks.
In the two passages the tags approach the surface hours apart,
putting separate limits on the same clock offset.

For example, in ms, convert B time to A time as **b + q × B**.
At q = 1, the last selected pair in the first excerpt (A/B lines
2117/2402) requires b above 1,449,748.978. A pair in the second
(2180/2467, index 119) requires b below 1,449,682.018. The gap
exceeds **66.960 ms** after allowing 0.5 ms per mark, 1 m depth
error and receiver motion up to 5 m/s.

This [inequality](../../experiments/common-tag-clock/plan.md#excluding-all-constant-offsets)
allows either ray on each tag. At a reception time difference u ms
the two endpoints can be at most D + 5u mm apart if simultaneous
separation is at most D mm. Mirroring one endpoint for a single
reflection adds four times the product of the depths to the squared
endpoint distance. Even this enlarged distance must cover the path
difference of 1,500u mm. The bound needs no acceleration limit.

| Constant offset, arbitrary emitters | Cap that fails | Cap that survives the inequality |
| --- | ---: | ---: |
| All 76 linked series | 72.182 m | 72.183 m |
| Most favorable single loss, A 2117 / B 2402 | 70.739 m | 70.740 m |

All [76 single-series deletions](../../experiments/common-tag-clock/bounds.txt)
exclude 20 m. Each deletion removes the whole link while keeping the
remaining matches fixed. Surviving this inequality would still leave
a path to construct.

## A line fixed from other times

[#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379)
used separate offsets that differ by 92.3926 ms and left horizontal
spacing free. Here both excerpts use the same line. Take the rough
lag from [#429](../failed/thirty-checks.md) and exclude wide windows
around both excerpts on each tag. From the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
detection lists, 27,885 and 25,287 distinct times remain. Use only
times and tag names. Each 30 s block can vote once. No coda intervals
or caller labels enter this fit. The prior search center and earlier
results were known, including the [−5.65 ppm coda trend](cross-view-callers.md).

Of 443 common blocks, **11 pass**, with 434 matched detections.
Shifting the search origin by ±10, ±30 or ±60 s gives **zero**
passing blocks in each run. These shifts test accidental alignment
away from the expected lag. They cannot separate propagation from
clock error. The median slope over 36 block pairs at
least one hour apart gives (q−1) × 10⁶ = **−5.790517 ppm** and
b = **1,449,828.463544 ms**. The computations retain exact fractions.

At that rate the 20 m inequality admits intercepts from about
1,449,827.198 to 1,449,842.211 ms. The fitted intercept is inside.
Reversing the apparent drift gives an empty intersection even with
a free intercept. The stronger check is to construct both paths.

## Two examples on the fitted line

| Check | First exchange | Second exchange |
| --- | ---: | ---: |
| Linked series | 34 | 42 |
| A / B marks on those links | 173 / 174 | 282 / 283 |
| Unique matches before neighbor exclusion | 160 | 238 |
| Retained pairs fitted | 156 / 156 | 226 / 226 |
| Pressure samples per tag | 1,385 | 1,149 |
| Reflected arrivals on A / B | 0 / 3 | 21 / 7 |
| Stationary source depth, m | 25 | 636 |
| Slant range, m | 993.729–1,009.419 | 1,183.878–1,209.502 |
| Speed upper bound, m/s | 1.682 | 2.105 |
| Acceleration upper bound, m/s² | 0.453 | 1.991 |
| Depth error upper bound, m | 0.204 | 0.946 |
| Local timing error upper bound, ms | 0.474 | 0.492 |
| Shortest emission gap, ms | 31.365 | 11.528 |
| Simultaneous separation upper bound, m | **7.936** | **19.837** |

Both fits use 500 ms cubic splines on the local clocks. Speed,
acceleration and the gap between the tags are bounded in physical
time, including between marks. The separation check covers all 553
and 459 joint cubic pieces from the earliest to the latest possible
reception. The examples use separate source locations and fixed,
nearly parallel bearings per excerpt. Nothing connects the geometry
through the gap.

## Sensitivity and limits

The planned block deletions all retain long pairs, with rates
from −5.796242 to −5.786384 ppm. We then did three **post hoc** checks.

* Holding the fitted line fixed, the second excerpt alone fails the
  inequality at 18.066 m and survives at 18.067 m. The construction
  above works at 19.837 m. In the first excerpt even zero survives
  this weak inequality.
* Keep local paths and reflection choices fixed. Allow emission times
  to change with each deletion map. The first fit still works on
  11/11 deletions. The second works on only 2/11 (one of seven distinct
  maps). Between 14 and 24 pairs fail each time it breaks. A
  [second construction](../../experiments/common-tag-clock/2173-alt.json)
  adds seven reflected arrivals on B and refits both paths once.
  It works on the full line and all 11 deletions, with separation
  bounded by 19.949 m on the full line.
* Those 11 blocks cluster into just three groups of 6, 3 and 2,
  split at gaps of at least one hour. Omitting a whole group gives
  rates from −5.855320 to −5.777927 ppm. All three lines pass the
  20 m inequality. **Neither second-excerpt construction transfers
  to any of these three lines.** Each leaves at least 25 pairs with
  disjoint emission intervals. Feasibility with other paths stays open.

This is sw090a/b on 31 March 2015 off Dominica. [S19A](../../SOURCES.md#s19a-retagged-deployment)
overlaps S01. [#3074 links](https://github.com/DenisSergeevitch/whales2human/pull/3074),
[S06 pressure](../../SOURCES.md#s06-depth-and-posture) and S429C add
no independent date. Removing that day leaves no test. There is no
date-level uncertainty estimate.

The examples allow missing direct paths and short gaps. Sound speed
is fixed and the surface is flat. The emitters are roughly a kilometer
away. Signal strength and echo visibility are unconstrained.
The 20 m comparison comes from the synthetic
scale in [#489](../failed/receiver-bound.md). It gives no evidence
that the real animals stayed that close or that the proposed ray
choices were likely. Caller counts, hearing and responses remain open.

**Next test.** Use independent synchronization and range data through
both near-surface passages. For example, an independent upper limit
of 18 m throughout the second passage would already contradict the
fitted line under these assumptions. Independently marked direct
arrivals could also exclude specific path switches. [#3437](https://github.com/DenisSergeevitch/whales2human/pull/3437)
asks how far a direct-path model can get with different matching.
See the [joint-start guide](joining-summary.md) for the separate question of
how starts are coordinated.
