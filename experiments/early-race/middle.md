# How far must a solo start differ from a joint start?

T-4977 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**About 6.33 percentage points of freedom in conditional delay
probabilities suffice for all three totals. Less than 6.32 points
cannot work.** Under the alternative S01 onsets the threshold is
about 5.85 points. This is a distance between fitted distributions.
It does not measure an animal's change in behavior.

[First plan](middle-plan.md) · [Follow-up after a miss](middle-follow.md)
· [Sources, clocks and repairs](replay.md) · [Date sensitivity](dates.md)

## What stays fixed

Use all 819 resolved windows from 13 reused Dominica dates. Keep each
side's fitted probability of returning by any time through 15 seconds.
Keep the probability that both return equal to the product of their
return probabilities. Let the timing of a return depend on whether the
other side also starts during those 15 seconds.

For each side, window and status (alone or together), compare the delay
distribution conditional on this status with the side's distribution
among **all** its returns. Limit the total variation (TV) distance to
ε, the same cap throughout. Equivalently, the probability of any set
of delays may change by at most ε. We ask how small ε can be if the
three conditional expected counts must equal their observed values
simultaneously.

| Split clock | ε below which even 41 early wins are impossible | ε admitting 41 early, 100 joined and 326 plain |
|---|---:|---:|
| Accumulated gaps | 0.063298642635344 | 0.063298702239990 |
| S01 onsets | 0.058472573757171 | 0.058472692966461 |

The left endpoints themselves still exclude 41. Each row is certified
separately on **both** readers, conditional on their fitted binary64
inputs. The many digits describe the mathematics of these tables.
The sensitivity to the dates and the repair is much larger.

[Earlier independent work by @vivogf](https://github.com/DenisSergeevitch/whales2human/pull/4977#issuecomment-8185846802)
derived the minima for the single early count at ε=0 and without any
TV restriction. [#4985](https://github.com/DenisSergeevitch/whales2human/pull/4985)
keeps the same conditional delay distributions and shares one joint
rank law within each recording. Here the pairing may vary with the
two fitted curves. The three counts are fitted after seeing them.

## A sharp lower bound for the early count

Use the [notation of the first audit](plan.md). Set k=wc and
d=w+c−k. For a side with raw return mass a, take any set of delays
carrying raw mass x. If the part in the joint status is j, its departure
from kx/a must be at most εk. In the solo status the departure has the
opposite sign and must be at most ε(a−k). Thus

    j ≤ H(a,x) = min(k, x, kx/a + ε min(k,a−k)).

Write g=G(3). For an early C return to lose to W, both must start.
At **any** time u through 3, either W started by u or C started after u
and by 3. The two corresponding sets can cover at most
H(w,F(u))+H(c,g−G(u)) of raw probability. Hence the minimum early
C win probability conditional on seeing a return is at least

    L = max over 0≤u≤3 of [g−H(c,g−G(u))−H(w,F(u))] / d.

To attain the bound, place W's return times in increasing order.
Place C's early times in decreasing order, followed by later times
in increasing order. Allocate H(a,x) to the joint status on every
prefix of raw mass x. This is feasible. Its slope starts at most at
one, decreases and stays nonnegative. It ends at mass k. The excess
over kx/a increases then decreases to zero. Its largest value equals
the total positive mass displaced and is within both TV budgets.
The rest stays in the solo status.

In chronological order the joint sub-distributions are

    X(u) = H(w,F(u))
    Y(u) = z−H(c,g−G(u)) through 3, then H(c,G(u))
    z    = H(c,g).

The solo contribution is g−z before conditioning. In the joint status
use a uniform C rank V on [0,k] on the original mass scale. Pair it
with W rank (V−q) modulo k for q=max(Y−X) through 3. C loses for
q<V≤z, since W's assigned rank is at most X at the time of C's
return. Award ties to W. This allows at most q joint early wins
before conditioning. Adding g−z gives dL, proving sharpness.

At ε=0 the numerical minima summed over 266 joined windows are
42.18594210 and 42.11641514. At ε=1 they are 40.08103833 and
40.01879766. All four agree with @vivogf. Continuous maxima can
slightly exceed [maxima taken at the rate edges](result.txt).

## Can the other two totals hold at the same time?

Use [the four interval translations](corners.md#construction) on
**joint** ranks of mass k, replacing the full rank length 1 there
by k and the early endpoint by z. For strict upper bounds B on
Y−X through 3, D on Y−X after 3 and A on X−Y after 3, choose

    q = min(z, B+b)                              b = 0 or 0.05
    h = min(k−z, max(0,D−q))                     low total
    h = max(0, min(k−z,k−q−z−A))                high total.

In C rank order, map the four intervals of lengths q, z−q, h,
k−z−h by translation onto W intervals starting at k−q, 0,
k−q−h and z−q respectively. They cover the W ranks exactly.

* Among joint starters the first interval wins at least
  min(q,k−X(3)) in early mass. The second loses, so at most q win.
* In the low map, the last interval loses because the W rank is
  V−q−h, or that interval is empty. At most q+h win overall.
* In the high map, the third interval wins because W's rank is
  V+k−q−h−z ≥ V+A there. Add h to the early lower bound.
* Add solo probabilities g−z for early and c−k overall, then
  divide by d. These translations have no finite ties of positive
  mass. On a stretch with constant rates and fixed nonzero slopes
  of H, an interval of ties would require equal positive rates
  by differentiating the two exponentials. The program checks
  that no such rates occur. Flat CDF parts carry no return mass.

**First attempt.** Reserving the same early ranks on the 553 plain
windows too gave high-total guarantees of only 269–288 near the
threshold and below 291 even at ε=1. Our sufficient bounds missed
326. [The first output](middle.txt) includes the failed threshold
comparisons. This does not exclude a fit.

**Follow-up.** The [new plan](middle-follow.md) omits the reservation
in selected windows. Use X=cF, Y=wG, TV zero and q=z=0 there with
A and D taken over all 15 seconds. All other windows use the earlier
maps. Taking all plain windows as the selected set first gave a
bracket with low totals ≤254.70 and high totals ≥457.50 on both
repairs. This used the group flag.

A common single cutoff on one curve at one time did not certify the
eight required signs. The planned greedy search selected the union
of these four regions on **both** readers and repairs.

1. G(3) > .22 and G(15) ≤ .93
2. G(3) > .47 and G(15) ≤ .97
3. G(2) ≤ .11 and G(3) > .32
4. G(3) > .67 and G(10) ≤ .99

This selects 455 of 553 plain and 0 of 266 joined windows.
The search used those labels and known targets. Applying a chosen
map now requires only F and G. The same recipe can therefore behave
very differently between groups. No within-file common copula is implied.

| Conditional total | Low choice at most | Target | High choice at least |
|---|---:|---:|---:|
| Joined C wins by 3 s | 40.99999978 | 41 | 53.962 |
| Joined C wins by 15 s | 67.927 | 100 | 146.696 |
| Plain C wins by 15 s | 280.483 | 326 | 422.364 |

These outward summaries cover both repairs and readers. Choose the
early boost, outside-region total map and inside-region total map
separately. The eight resulting triples fall strictly on all eight
sides of the target in the three coordinates. Pair the two selected
region maps to hit 326 for each outside choice. Pair the resulting
low and high joined totals to hit 100 at each early boost. Mix these
last two laws to hit 41. All maps have the **same** d within each
window, so one vector of mixture weights per fitted analysis works
throughout. Mixing preserves the fixed masses and the TV bound.

After this test the first two regions alone also sufficed, selecting
394 windows and giving plain low totals ≤300.281 and high totals
≥394.895. The first region alone missed in this calculation.
No minimality of the recipe is claimed.

## Replay and precision

Use the [same pinned inputs and command](replay.md) three times,
substituting the following filenames for `reproduce.py`.

* [middle.py](middle.py) → [first attempt](middle.txt)
* [middle_more.py](middle_more.py) → [follow-up](middle_more.txt)
* [middle_check.py](middle_check.py) → [independent numerical check](middle_check.txt)

The first two use [integer CDF arithmetic](enclose.py) with 10¹⁵
units per probability. They enclose the minimum by expanding the two
minima in H into nine affine choices. For each, maximize aG−bF
plus a constant, with a in {0,1,w} and b in {0,1,c}. On a segment
with C hazard increment v, the maximum is no greater than the larger
endpoint plus v²/8. This follows from the lower bound −v² on the
second derivative after rescaling to unit length. Bisect until every
upper bound is within 10⁻⁹ of a retained lower value, then bisect ε.
For late bounds compare right and left CDF endpoints on each rate
segment. Add a unit to make upper bounds strict. The follow-up removes
redundant edges between identical rates, retaining the 3 s boundary.
Its `joined` rows give both relevant one-sided bounds for each boost
and outside choice. Its `plain by curves` rows take a low upper
bound and a high lower bound using the two inside choices.
Thresholds in these outputs use the same 10¹⁵ scale.

The last program independently checks the sensitivity formula by
testing all possible interior stationary points of the exponential
differences plus their endpoints. It then integrates a nearby
construction on the original grids with 10⁻¹² added to the exact
numerical early peak and 10⁻¹⁰ to endpoint bounds after 3.
It splits at every change of rate, allocation slope and rank
translation, then at stationary points. It solves for crossings on
each monotone piece and sums joint C probability on winning parts.
Each output label gives three bits in order of boost, outside total
and inside total. The weights reproduce all three counts to 10⁻⁹
before printing. These floating checks are separate from the integer
existence proof. No fitted law supplies a coherent joint chronology
across overlapping windows or demonstrates communication.
