# A check from local time differences alone

[Failed forecast](../../theories/failed/sonar-midpoint.md) · [Plan](../sonar-midpoint-plan.md#can-the-sign-be-checked-with-no-bearing-angle-at-all) · [Phase from bearings](prior.md)

Suppose that the two series really come from moving animals. Can a
pulse that gets to the recorder early in the beat reach its intended
recipient only late in the beat? We can sometimes check this using
**neither a bearing angle nor the last pulse at the second station**.
The geometry behind this calculation uses one leg of each train's
earlier trip to that station. No response has to exist.

This is an exploratory check on the [same Norwegian views](../../SOURCES.md#s09-whalesonic).
The detector still uses directional *consistency* to form candidate
tracks. The primary selection still uses the 0.40 m assumption
despite the [calibration shortfall](audits.md#calibration). The
following bound needs no angle in degrees, relative buoy orientation
or projected ranges. Unknown constant offsets between clocks cancel
inside the formula. Finding the right pulses and searching the right
band in time still require alignment. A misidentified train or
omitted path can defeat the argument.

## What is measured

At the primary recorder P, mark A1–4 and B1–4. No B5 is used.
Choose one earlier mark Aj and one earlier Bi, i,j in {1,2,3}.
At the companion Q, match **only earlier marks**. Use three gaps.

- On P, p is the time from Aj to A4 and r from Bi to B4.
- On Q, d is the measured time from Bi to Aj **minus** 2ε.
  The actual gap y can have either sign, with y ≥ d.
- Also take P's median M of B's three previous gaps for the
  denominator, as in the original forecast.

Use the [same model](angular-limit.md#model) and allow **both**
sources speeds up to v = 15 m/s. Recorder speeds are at most
u = 10 m/s, common sound speed c between c₀ = 1440 and c₁ = 1510 m/s.
Each pick error is at most ε = 3 ms. Each path can independently
have an excess between 0 and H = 50 m. No path to the candidate
recipient is faster than direct travel at speed c.

## Why the sign can be bounded

Let α, β be the emission gaps Aj to A4 and Bi to B4, and M* the
median emitted B gap. With motion and excess as in the
[earlier derivation](prior.md#measuring-distance-before-the-fourth-pulse-arrives),

    α ≥ L(p) = [(c₀−u)(p−2ε) − H] / (c₀+v)
    β ≤ U(r) = [(c₀+u)(r+2ε) + H] / (c₀−v)
    M* ≤ U(M).

All earlier emission gaps are positive by the minimum 308 ms
primary interval. For the lower bound, the range increase from
an earlier arrival to the fourth is at most vα plus u times the
true recorder gap. Excess can increase by H. This gives L(p),
which is positive on this sample. For the upper bounds allow
the opposite changes. All three inequalities relax at c₀.

Let τ be the elapsed time from B4 emission to A4 reaching B.
At P the true B4 to A4 gap x is at least 0.25 × 0.35 − 2ε =
0.0815 s. The triangle through B at reception yields
cτ + v|τ| ≥ (c−u)x − H > 0, so τ is positive. This also justifies
clipping a negative lower bound at zero.

At Q compare the two earlier paths. The direct distance from
Aj's emission point to Q when it receives Aj is at most the sum of

1. A's movement to A4, at most vα,
2. direct distance from A4 to B when the cue reaches B, at most
   c times the travel duration,
3. B's movement back to its Bi emission point, at most v(τ+β),
4. direct distance from that point to Q on receiving Bi,
5. Q's movement between the earlier receptions, at most u|y|.

Write each direct distance to Q as speed times travel time less
the individual excess. After subtracting the common terms,

    (c+v)(τ+β) ≥ c y − u|y| + (c−v)α − H.

This uses **one** differential excess at Q. There is no A4 or B4
path to Q in that inequality. The right side increases with y.
For d ≥ 0 the smallest (cd−u|d|)/(c+v) is at c₀. For d < 0 it
is at c₁ since v ≥ u. Denote that endpoint by c′. A conservative
lower bound for the fraction of the beat is then

    bᵢⱼ = max(0, (c′d−u|d|)/(c′+v)
                  + [(c₀−v)L(p)−H]/(c₀+v) − U(r)) / U(M).

The fact that the same unknown speed applies to all legs can only
tighten this calculation.

## What counts as a match

[localpair.py](localpair.py) reads only day, file and primary
locators from the [masked lists](prior.md). The cutoff, measured
side of halfway and histories are reconstructed in integer ticks.
Use the previous [waveform matcher](blind-plan.md) independently
for each earlier three-mark train on the companion. Only full
half-second blocks through the pre-buffer cutoff enter. Require
the full search band and at least one strong route **for each
train**. Use the past upper spacing and the same 50 m travel
allowance separately for each train. Repeat with ±1 s for both
regardless of station spacing. Use the same three backward shifts
as before. A coverage failure and a search without any strong
pair are different reasons to abstain.

Keep every combination of broad A and B routes, even conflicting
ones. For each choice take the maximum of the nine bᵢⱼ. Take the
minimum over choices, requiring that one complete pair of routes
is correct. With one bad mark allowed in each, take the minimum
over all two-by-two submatrices of their largest entry instead.
With just one correct individual match per train, allow all the
separate candidate times, even outside complete paths. The smallest
gap for a given pair uses the earliest Aj and latest Bi. Apply
the same entry criterion to all three calculations.

The bound decreases as any Aj gets earlier or any Bi later on Q.
This permits discarding dominated routes for the minimization.
[localcheck.py](localcheck.py) compares all three calculations
with rational enumeration on 250 synthetic sets, including either
ordering and both excess budgets. The shifted comparisons pair a
true and a displaced search only if **both** could cover the whole
band. The same real opportunity can enter up to three comparisons.

### A sharp example and a separate check

[aligned.py](aligned.py) starts with source and receiver trajectories.
It solves backwards for previous emissions and forwards for the
arrival at a moving recipient. In 200,000 artificial scenes the
1,800,000 bounds stayed below the true phase, including 693,509
pairs with d < 0. Every hundredth scene checks both calculations.
The scenarios exercise the inequalities. They do not model a full
detector or typical field frequencies.

A one-dimensional example at 1440 m/s attains equality. The primary
B gaps are 970, 880 and 900 ms and A4 comes 400 ms after B4.
The companion gaps track both earlier histories with **zero drift**.
The true fraction is 0.4800. The largest of the nine bounds is
0.4800. Dropping the 50 m allowance just once would move it past
half, to 0.5159 if omitted at Q, 0.5152 if omitted in L(p) or
0.5167 if omitted in U(r). This example checks timing and motion.
Collinear sources need not pass the local direction tests.

## What the earlier pairs show

A local-time check is often possible. Firm attribution is the
obstacle. Of all 527 B and 693 C opportunities, the past spacing
search could cover both earlier histories in 281 and 400. The
start removed one and six, the cutoff another 245 and 285, and
a companion was missing in two C cases. The fixed ±1 s search
lost two and nine at the start, 495 and 656 at cutoff and the
same two C cases. No strong or weak analysis in either band hit
the 100,000 combination limit, even with displaced anchors.

| View, band | Covered | Both strong (early) | Past half, H = 50 | Past ¾, H = 50 | Past half / ¾, direct |
| --- | ---: | ---: | ---: | ---: | ---: |
| B, past spacing | 281 | 192 (102) | 11 | 10 | 14 / 24 |
| C, past spacing | 400 | 277 (155) | 8 | 12 | 15 / 21 |
| B, fixed | 30 | 27 (24) | 2 | 0 | 2 / 2 |
| C, fixed | 26 | 20 (18) | 1 | 0 | 1 / 1 |

Half-crossings are counted only on early primary observations,
¾ on all tests. In the first two rows, one early case per view
also passes ¾. Allow one bad match in each route and the first
two rows become **8 / 10** and **8 / 9** at 50 m, **14 / 18**
and **14 / 16** at 0 m. The two fixed rows retain their 50 m
counts, with 2 / 1 and 1 / 0 for direct paths. Allow the correct
marks to be isolated anywhere in the candidate lists and **all
four rows drop to zero** for both thresholds and both path models.

The past spacing tests cover five and six day groups, six and
seven source files, 14 and 15 slices. January 11 supplies 8 of
11 B and 5 of 8 C half-crossings, 6 of 10 B and 11 of 12 C
¾-crossings. Without it, 3/36 and 3/54 early tests cross half,
4/86 and 1/96 tests cross ¾. The half-crossings within either
view share no primary ticks. A greedy disjoint selection on the
¾ check keeps nine and ten. Every fixed-band half-crossing is
on January 11. Nine B and five C half-crossings in the past
spacing search had a scored return. One B returned during
processing, one had a rival and three C had no detected return.

Among those 11 and eight early cases, the [three-mark angle
check](prior.md) forced the same sign in four and five. The
four-mark version had coverage and support in four and three,
and crossed in **zero** and **three**. A weaker lower bound
can miss a crossing. The calculations share measurements.

### Same recording, different alignments

Each row compares actual / displaced, using only jointly covered
pairs. Crossings use the primary angle-free timing calculation.
The controls can themselves satisfy the threshold.

| View, band | Pairs | Both strong | Early among strong | Past half | Past ¾ |
| --- | ---: | ---: | ---: | ---: | ---: |
| B, past | 773 | 543 / 49 | 282 / 28 | 33 / 3 | 30 / 3 |
| C, past | 1040 | 716 / 62 | 404 / 39 | 23 / 1 | 36 / 5 |
| B, fixed | 82 | 76 / 14 | 67 / 13 | 6 / 1 | 0 / 1 |
| C, fixed | 60 | 45 / 4 | 39 / 4 | 3 / 0 | 0 / 0 |

## Did any of the actual returns come too early?

Only now use the originally assigned B5, with no new choice of
targets. Let s be the observed primary gap B4 to B5. To test
whether the cue reached B **after** B5 emission, subtract U(r+s)
in place of U(r) above. The difference is the same for every i
and j. If F is a positive phase floor, the lower bound on how
late the cue arrived, measured from B5 emission, is

    F U(M) − s (c₀+u)/(c₀−v).

Counting requires more than 0.000001 ms excess. Zero-clipped
floors never qualify. A nonpositive value is inconclusive.
[returntime.py](returntime.py) does this join. [timingcheck.py](timingcheck.py)
checks every 50 m positive, or the highest margin where none
qualified, using direct rational enumeration from Bi to B5.
It also reopens the pressure prefixes and checks all the
[earlier tick alternatives](earlier-ticks.json) for the positives.
The JSON stores 100 kHz sample offsets from B4. Primary arrays
hold A1–4 and B1–3 plus B5. Companion rows give three earlier
offsets and a strong indicator, by train. These are our derived
matches from [S09](../../SOURCES.md#s09-whalesonic).

| View, band | Scored in view | Tested | Excluded at 50 m | Two correct per route | Excluded at 0 m, three / two |
| --- | ---: | ---: | ---: | ---: | ---: |
| B, past | 424 | 148 | 1 | 1 | 3 / 3 |
| C, past | 563 | 233 | 2 | 2 | 5 / 4 |
| B, fixed | 424 | 21 | 0 | 0 | 0 / 0 |
| C, fixed | 563 | 17 | 0 | 0 | 0 / 0 |

All 50 m positives are on January 11. Excluding that date gives
0/66 and 0/76 with past spacing. Allowing isolated individual
candidates gives zero even on the full test. On matched coverage,
the past spacing comparison is 3/421 against 0/41 for B and 6/601
against **4/56** for C among scored strong pairs (616 and 853
scored opportunities counting shifts). Those six are two records
counted up to three times. With one bad match per route the
shifted C count drops to two. The fixed band gives 0/62 against
0/12 and 0/37 against 0/4 on 68 and 49 paired scored opportunities.
The fixed-band closest misses are −214.37 and −659.55 ms.

### Check the assignments before believing an exclusion

[pulsecheck.py](pulsecheck.py) reopened every strong comparison,
including shifted ones. Do any strong choices use distinct raw
companion peaks? Do any also separate both trains by over 100 ticks
on both clocks and give a fitted side-delay difference ≥6 samples
at the midpoint of the respective third marks on **each** station?
Use the [same fitting rules](blind-plan.md) and retain all original
bounds. Uniqueness permits no broad rival differing by over 100
ticks at any mark on either route.

| Strong pairs | Distinct raw peaks | Also separated | Individually unique on both |
| --- | ---: | ---: | ---: |
| B, past, 192 | 191 | 191 | 0 |
| C, past, 277 | 277 | 270 | 0 |
| B, fixed, 27 | 27 | 27 | 0 |
| C, fixed, 20 | 20 | 19 | 0 |

The original past-spacing half-crossings remain, but ¾ counts
become 9 and 11. Of the scored returns, **0/147 B** and **2/229 C**
remain excluded at 50 m. On the paired C searches the counts are
6/589 real and 3/50 shifted among scored separated pairs. Even this
extra direction screen leaves false alignments possible.

The three initial positives are the key cases. Labels C1 and C2
identify examples on Rec-C. All three use the January 11 file
starting 08:00:48 UTC. The last two columns give the minimum
signed delay of cue receipt after B5 emission in ms, at 50 m.
All combinations are counted, even when two marks share a peak.

| Case | Primary offset, s | B4 sample | Broad A × B | Strong pairs with different peaks / all | All three | Allow one error each |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B 98 | 9900 | 9891620 | 4 × 2 | 0 / 2 | 188.01 | 152.76 |
| C1 | 6300 | 7926477 | 8 × 12 | 4 / 4 | 431.69 | 406.01 |
| C2 | 6300 | 14402014 | 6 × 124 | 30 / 30 | 125.79 | 90.30 |

For **98** the adjusted forecast actually improved on P by 2.094 ms.
The two best train assignments use the same raw peak at 9820046.
The fitted A2 and B3 times 9820025 and 9820047 are only 22 ticks
apart. Peak extraction requires 120 ticks and waveform refinement
can move each time at most 28. Only two of eight broad combinations
use different raw peaks. A2 at 9820706 is possible on a weak route
but its three side delays are the same as those of the shared peak.
An isolated wrong pulse need not overturn the timing arithmetic.
A different train can.

For **C1** the timing changes by more than 450 ms under another
assignment. [Check this alternative and its limitations](slip.md).
The timing inequality survives. The inference that the recipient
must have clicked before hearing a signal does not.
