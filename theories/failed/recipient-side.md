# T-612 The recipient contrast tracks shared motion and is ordinary under rotation

[T-612](https://github.com/DenisSergeevitch/whales2human/pull/612)
· @TeaOwl with Codex · 2026-12-21 · exploratory
· [plan](../../experiments/recipient-side-plan.md)

**Inconclusive. Retire this test of who followed whom.** The
observed contrast met the frozen rule but fell near the middle of
the label rotations. Its sign on each untied opening follows from
the shared change in vertical speed. Neither result supports a
recipient-specific interpretation.

[#599](https://github.com/DenisSergeevitch/whales2human/pull/599)
found that moving the recipient forecast toward the caller's previous
speed lost to shifting the fast labels. Here we score the same rule
on **both** animals at the same opening. The question is whether
the putative recipient gains more than the caller, especially after
fast clicks. That comparison has a mathematical limitation.

Both analyses share all 97 links, A and B prior speeds, B targets
and within-direction rotations. The single March 19 fast opening
cannot move. The [plan](../../experiments/recipient-side-plan.md)
acknowledged the earlier scores. Across links, B's error reduction
from always using the midpoint correlates at r = .772 with D below,
which contains that reduction. This is one sample and no independent
replication. See the [review of #599](https://github.com/DenisSergeevitch/whales2human/pull/599#pullrequestreview-6440231752)
for the shared-descent alternative and the leverage of that one opening.

## A counterexample that works for any pair of speeds

Let A and B have earlier downward speeds x and y. They change by
u and v respectively. Compare keeping each animal's earlier speed with
using the same midpoint for both. Define D as the reduction in absolute
error on B minus the reduction on A. Positive D favours B even if both
predictions worsened.

Write d = (x − y)/2 and f(t) = |t| − |t − d|. Then

    D = f(v) − f(−u).

For positive d, f is flat, then increasing between 0 and d, then flat.
For negative d the direction reverses. Whenever D is nonzero its sign
therefore equals the sign of (x − y)(u + v). With squared errors the
contrast equals that product exactly. The sum u + v is twice the
change in **mean** speed. Closing the speed gap depends on the
**difference** of the changes.

For example, let A and B descend at 1.2 and 1.0 m/s, then both speed
up by 0.1 m/s. The midpoint 1.1 misses A by 0.2 and gets B exactly
right. D is +0.2 m/s even though the gap stays 0.2 m/s. More generally
replace both changes with (u + v)/2. The new D is u + v clipped to
±|x − y| and multiplied by the sign of x − y. Every nonzero original
direction survives. Removing the common change instead makes D zero.
These are diagnostics using the outcomes, never available forecasts.

## What the paired tags showed

Reuse [T01's paired openings](../current/paired-descent.md) on seven development
dates. A is the provisional caller, marked role 1 on its own tag.
At the fifth click on each recorder, forecast that wearer's next
five-second vertical speed from five-second speeds ending one second
before click one on each tag. Use the [paired reader](../../experiments/paired_descent.py)
and its trailing five-sample pressure medians at 10 Hz. Begin the target
five samples after the floored fifth-click index. Fast means the four
gaps total under 500 ms on both tags. No model fit or new holdout.

Of 3,030 [S01](../../SOURCES.md#s01-dominica-dialogues) rows on 13 tags
(17,053 marks), 2,697 had usable openings. Matching four gaps within
2 ms gave 283 candidates. Four lacked a clock anchor and six missed
the dominant one-second offset bin. Of 273 one-to-one links, 45 credited
both wearers, 114 neither and 17 had competing marks. The remaining
97 agreed on tempo and had coverage in both windows. Each link counts
once. The two views share an encounter.

Mean D in m/s by caller and possible recipient. B wins count positive
contrasts. Ties within 1e−12 are in parentheses.

| A to B | Fast N | Fast D | B wins (ties) | Slow N | Slow D | B wins (ties) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 119a to 119b | 0 | — | — | 6 | −.00162 | 1 (1) |
| 119b to 119a | 0 | — | — | 15 | −.01260 | 5 (3) |
| 078a to 078c | 1 | +.04076 | 1 (0) | 0 | — | — |
| 078c to 078a | 0 | — | — | 3 | .00000 | 0 (3) |
| 090a to 090b | 15 | −.00167 | 8 (2) | 44 | +.00577 | 18 (6) |
| 090b to 090a | 9 | +.07284 | 7 (0) | 4 | +.03744 | 2 (0) |

April 29, 2014 had no fast cases. Average over openings within each
tempo on the two remaining dates, then give the dates equal weight.
Shift the fast flags by every nonzero offset in time order within
each directed pair, leaving singletons fixed. Use B's onset order.
The rotation mean is invariant to ordering because each position
receives every other label once over all nonzero shifts. The joint
exceedance count can change with order.

| Date | Fast D | Slow D | Fast minus slow | Mean rotated | 15 s earlier |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 19, 2015 | .040763 | .000000 | .040763 | .040763 | −.036438 |
| March 31, 2015 | .026272 | .008406 | .017866 | .016517 | .026365 |
| Equal dates | | | .029314 | .028640 | −.005036 |

Fast D was positive on both dates. The difference exceeded .01 m/s,
the earlier window and the rotation mean as specified. Removing either
date leaves the other row and fails the two-date support floor. On
March 19 tempo and direction coincide exactly. Only March 31 contributes
to the .000675 m/s excess over rotation. Overlapping targets and four
descents supplying 24 fast calls preclude an independent-call interval.

## Why the original threshold was insufficient

The first report called this a narrow pass because the plan compared
against the rotation mean. After [independent review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/612#pullrequestreview-6439331534),
we withdraw that interpretation. Of 696 joint shifts, 339 reached
or exceeded the observed value. Their median was .02884 m/s,
standard deviation .01180 and 95th percentile .04712. The observed
value sits only .057 standard deviations above the mean. March 19
contributes half the score even though its fast singleton never moves.

On March 31 group links as in [T01](../current/paired-descent.md)
by the number of completed five-second windows in the top 10 m
of water on 090a at click five. This gives 26 episode
keys. Shallow windows can advance that key without a separate dive.
Only four keys contain fast openings (3, 4, 8 and 9). The four largest
fast D values share a key. Giving each represented key one vote per
tempo changes fast minus slow from .01787 to **.00063 m/s** (.02261
minus .02198). Resampling 26 keys together with replacement 10,000
times left 9,865 draws with both tempos. Their central 95% range was
−.04711 to +.04829 m/s. This sensitivity range uses one date and
cannot quantify uncertainty across independent encounters.

The gap actually narrowed on 10/24 fast and 35/48 slow March 31
openings. Those raw counts do not account for prior separation.

## Attempts to disprove the interpretation

- B won on 16 fast openings. The speed gap widened in seven of those
  wins. At S01 rows 2479/2191 the gap grew by .09384 m/s yet B led
  by .10489 m/s. In the [post-score check](../../experiments/recipient-side-check.md),
  preserving only common motion produced a fast minus slow contrast of
  +.14148 m/s. It preserved all 23 fast and 59 slow non-ties. The
  other 15 were originally tied. The formula constrains individual
  signs, not the magnitude or the sign of a difference of averages.
- Reversing a credit negates D. Swapping the single March 19 fast link
  1350/1501 reverses its result. On March 31 the two largest fast D
  values, .29889 and .13634 (2481/2193 and 2482/2194), suffice.
  One cannot suffice because twice the largest is below the sum
  of the 24 contrasts. Removing one fast link there leaves March 31
  **mean fast D** between +.01442 and +.03310 m/s. The corresponding
  fast-minus-slow range is +.00601 to +.02469 on March 31 and
  +.02339 to +.03273 across the two dates. These are sensitivity limits, not evidence
  that either credit is wrong.
- Require unique [S19A](../../SOURCES.md#s19a-retagged-deployment)
  marks within 1 µs on each tag, matching four gaps within 2 ms,
  explicit focal 1 on A and 0 on B. Only two slow links drop.
  A's third gap differs by about 217 and 187 ms at 2231/2519 and
  2288/2576. On 95 remaining links the difference is .028145 vs
  .028299 rotated. Enumerating joint shifts after scoring gave
  350/672 at least as large, compared with 339/696 originally.
  These are rearrangements of the same data.
- Limit each forecast rise to the available depth at click five divided
  by five seconds, assuming zero surface depth and no change during the
  half-second delay. D on 1350/1501 goes from +.04076 to −.09477.
  The two-date difference becomes −.03802. Pressure offsets limit
  this check. Dropping that call leaves just March 31 for comparison.

[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues),
[Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) and
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) supply
annotations, motion and overlapping credits respectively. Shared marks
cannot independently verify roles. Echoes, delay and whole-record
alignment remain concerns ([T-297](../current/pair-range.md)). A recording cannot
show that B heard the call. Missing marks do not establish silence.

On new independently located pairs, test whether the **speed gap**
shrinks more after fast than slow openings with comparable prior gap,
mean motion and depth. Require both tempos in each direction. Check the
same contrast before arrival. Even a smaller gap alone cannot identify
who responded.

[Replay](../../experiments/README.md#t-612-reciprocal-speed).
Codex independently linked marks with a four-dimensional gap search,
read pressure windows directly and checked the scores, shifts, minimum
swaps and clipped expression on the same records.
