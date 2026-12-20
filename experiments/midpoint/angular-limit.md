# Could the reply have arrived this soon?

[Main result](../../theories/failed/sonar-midpoint.md) · [Other clocks](opposite-order.md) · [Run the checks](README.md)

A large angle between two bearings can constrain the travel time
even if we have no idea how far away the cue originated. If the
candidate recipient is far enough away, the trip from the cue to
the recipient and back to the recorder must take appreciably longer
than the cue's own path to the recorder. We can bound that distance
using a second station's timing of **the recipient train alone**.

These are exploratory necessary conditions on particular assignments
in [S09](../../SOURCES.md#s09-whalesonic). A contradiction rules out the
joint assumptions. It cannot identify which one failed, distinguish
a whale from another source or show that sound was perceived. A
possible timing never implies a response. The formulas are derived
here. The data interpretation is the part most open to error.

## Model

- A4 is the cue. B4 is the last pulse of the candidate recipient
  train before A4 at the primary recorder. B5 is its proposed return.
  B4 and B5 designate pulses, Rec-B a particular station. Times in
  seconds, lengths in metres. Every recorded pick has error ≤ ε = 0.003
  including synchronization, peak selection and component ambiguity.
- Assume a common speed c in [c₀,c₁] = [1440,1510] m/s. The measured
  path equals the Euclidean distance plus a nonnegative excess δ ≤ H
  per path. Try H = 0 and 50 m. No cue can reach the recipient faster
  than straight travel at c. Receiver speeds ≤ u = 10 m/s, the
  recipient's speed ≤ v = 15 m/s, position errors ≤ ρ = 5 m per
  station at the specified times. Treat these as assumptions.
- n is the unit vector from the primary at cue reception toward
  A4's emission position. m points from the primary at B4 reception
  toward B4's emission position, or similarly for B5 when using B5.
  The angle θ is between these geometric vectors **in one frame**.
  Set w = 1 − cos θ. We estimate apparent directions from local
  arrival delays. Reflections can change the direction as well as the
  length. Tilt, rotation between pulses, bent rays, calibration error
  or the wrong matched peak can invalidate θ. H does not bound θ.
- Let a and g be the measured primary gaps B4 to A4 and A4 to B5.
  Write x and z for their true values. Hence |a−x|, |g−z| ≤ 2ε.
  For the simple tests below both measured gaps exceed 2ε. A signed
  comparison uses the bounds only where they imply a positive gap.
  A negative result from a lower bound is inconclusive.

## Range from one extra timestamp

Let D be a lower bound on simultaneous nominal separation at the
measured primary pick of the chosen B pulse. Let h be the **largest**
measured secondary-minus-primary delay for that pulse over the
accepted alternatives and put t = h + 2ε. At true pick times the
station separation is at least D − 2ρ − 2uε − u|h₀|, where h₀ ≤ t
is the true delay. The two direct ranges sum to at least that
separation. The secondary range is at most the primary range s
plus c h₀ + δ, where δ is excess on the primary B pulse. Thus

    s + δ/2 ≥ L = (D − 2ρ − 2uε − max_c(c t) − u|t|)/2.

The adverse end is the largest delay because c > u. Use c₁ at
nonnegative t and c₀ otherwise. The release includes the
[conservative spacings](spacing.txt) for the scheduled pairs.
[spacing.py](spacing.py) minimizes the horizontal separation of
the linearly interpolated tracks, guarding the last unbracketed
second with 20 m of possible relative motion, then rounds down.
The single case below uses the actual interpolated spacing at the
specified pick. No absolute positions are needed in these tables.

## Two checks with different information

**Using B5.** Write X and Y for the A4 and B5 emission positions and
r and s for their direct distances to the primary. Project X−Y onto
n. The primary moved at most u z, so |X−Y| ≥ r − s cos θ − u z.
If B5 was emitted after cue reception, the time between emissions
is at least |X−Y|/c, even with a moving recipient. Add the recorded
path difference s + δ − r − δ_A. Since w ≤ 2,

    (c+u) z ≥ w s + δ − H ≥ w L − H.

If the right side exceeds (c₁+u)(g+2ε), this is impossible. Divide
the positive excess over that quantity by c₁+v to bound how long
**after** B5 emission the cue could first reach the moving source.

**Using only B4 before considering a return.** Let τ be the time
from B4 emission to cue arrival at the moving source, possibly signed.
Project onto n as above, replacing B5 by B4. Allow motion ≤ v|τ|
from B4 emission until cue reception. Moving the primary contributes
at most ux. Therefore

    cτ + v|τ| ≥ (c−u)x + wL − H + (1−w/2)δ.

When the right side is positive, τ > 0. If the source responds any
time T ≥ τ after B4 emission, its range to the primary can shrink by
at most vT + u(x+z). Even if the later wave takes the shortest path,

    (c+u)(x+z) ≥ (c−v)τ − δ.

Substitute, taking δ = H at the worst end. The coefficient of x
after subtraction is −2c(u+v)/(c+v). With q = (c₀−v)/(c₀+v) a
positive exclusion follows when

    q w (L−H/2) − H − 2c₁(u+v)(a+2ε)/(c₁+v) > (c₁+u)(g+2ε).

Such a flag already implies L > H/2 and a positive lower bound on τ.
This check can set a minimum measurable reply gap before matching
B5. Divide the left side by c₁+u and subtract 2ε. These inequalities
allow the same pick errors to hurt twice, which weakens the limits.

## A test on the selected example

In [packet 78](opposite-order.md#one-packet) the possible response
appears 105.43 ms after the cue at Rec-B. Here the second station
is Rec-A. Ignore Rec-C, Rec-D, all surrounding tracks and even the
timestamp of the cue at Rec-A. [bearing.py](bearing.py) truncates
both recordings at 81.0460725 s into the slice for B4. The cutoff
follows from B4 and the preceding gaps. A4 is already present, B5
is absent. The independent detector uses completed half-second
blocks only. All 25 broad B4 histories (two strong) reappear unchanged
with the tail restored. No endpoint is chosen for its agreement.

| Quantity | B4 before return | B5 retrospective |
| --- | ---: | ---: |
| Simultaneous D, m | 550.9165 | 550.9161 |
| Original delay, ms | −24.63 | −24.59 |
| Broad routes | 25 | 40 |
| Full measured delay span, ms | −30.69 to 43.17 | −33.25 to 46.47 |
| Apparent angle, primary tree | 110.7173° | 110.1887° |
| Other edge tree | 110.7106° | 110.1939° |
| With 0.50 m slant, primary tree | 118.5644° | 118.1433° |

Use the primary angle, the entire delay span including the original
and a = 443.32 ms. A true angle above the boundary rules out this
return. The final column gives the secondary delay at which that
exclusion disappears if the apparent angle is exact.

| Check | H, m | Earliest measured gap, ms | Angle boundary | Delay boundary, ms |
| --- | ---: | ---: | ---: | ---: |
| B4 | 0 | 182.655 | 80.764° | 159.661 |
| B4 | 50 | 127.953 | 100.705° | 77.146 |
| B5 | 0 | 198.024 | 74.612° | 184.145 |
| B5 | 50 | 165.130 | 87.221° | 135.235 |

Under the B5 assumptions the cue would reach the moving source at
least 92.29 or 59.50 ms too late. The two direction estimates share a
recorder and a geometry model. Their close agreement cannot certify
a 10° error budget. [Wider travel gates and an earlier deadline](prior.md#packet-78-at-two-deadlines)
keep the same 25 B4 paths at issue, but the stronger deadline
precludes this check.

## Check across the scheduled pairs

Now use the scheduled companion Rec-C (Rec-A on December 1), including
for 78. This is **different** from selecting Rec-A for 78 above.
[survey.py](survey.py) checks each of the 424 original scored packets
with [independent routes](blind-plan.md). Require ≥1 strong path on
the relevant B train. Include every broad endpoint plus the original
paired end if available. Require both edge trees on the primary,
take the smaller angle and subtract the stated angle error down to
zero. No secondary A match required. The strongest caveat is that
even the broad search can omit the true path.

| Reason | B4 | B5 |
| --- | ---: | ---: |
| Checked | 303 | 255 |
| Off edge | 3 | 3 |
| Crowded | 0 | 16 |
| Primary direction | 1 | 1 |
| No timing | 5 | 13 |
| Weak median | 6 | 5 |
| Incoherent delay | 6 | 10 |
| Companion direction | 21 | 23 |
| Broad only | 76 | 97 |
| Missing second edge tree | 3 | 1 |

There are 250 checked by both, 308 by either and 116 by neither.
Of 421 on-record packets, 306 have strong B4, 256 strong B5 and 252
both. With the six displaced comparisons the counts are 85, 14 and
14 among 2,343. Common multipath can survive on the real clock.
Neither strong support nor the time-shift comparison resolves it.

Numbers ruled out conditional on the model, in order **B4 / B5 /
either**. Each row changes only the angle budget.

| Subtract | Direct paths | Up to 50 m extra |
| --- | ---: | ---: |
| 0° | 37 / 42 / 46 | 30 / 36 / 40 |
| 5° | 34 / 38 / 42 | 29 / 34 / 37 |
| 10° | 32 / 36 / 40 | 24 / 34 / 36 |
| 20° | 27 / 33 / 35 | 20 / 31 / 31 |
| 30° | 21 / 30 / 31 | 17 / 25 / 25 |

| Day group | B4 | B5 | Either | Either at 0 m, 0° | Either at 50 m, 30° |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nov 30 | 1 | 1 | 1 | 0 | 0 |
| Dec 1 | 0 | 1 | 1 | 0 | 0 |
| Dec 15 | 34 | 25 | 34 | 4 | 0 |
| Dec 18–19 | 1 | 1 | 1 | 0 | 0 |
| Jan 1 | 49 | 44 | 49 | 2 | 1 |
| Jan 11 | 218 | 183 | 222 | 40 | 24 |

At 50 m and 30° all 17 B4 flags are among the 25 B5 flags.
Five of the 25 also have paired timing links, four of those reverse
order, and seven of the 25 reverse in the independent reconstruction.
The 25 share 198 distinct primary marks across six slices. Greedily
keeping packets in original file order without reusing any of nine
marks retains 19. These are not independent trials. Removing all
25 retrospectively leaves the forecast gain at −2.449 ms on the
remaining 399, or −1.833 ms among the 283 still assessable. This
removal uses the answer and cannot be used to improve a forecast.

## Which half of the beat?

[phase.py](phase.py) uses **no B5 geometry** for this question. Drop
the nonnegative δ term from the B4 lower bound. For wL−H ≥ 0 use
c₁+v to divide that term and for wL−H < 0 use c₀+v. We can replace
L with max(L,0). Retain only positive lower bounds. For a prior
measured gap p on B, motion and differential excess give an upper
bound on the emitted gap. Taking medians, if P is the measured
median and P* its emission counterpart,

    τ ≥ (c₀−u)(a−2ε)/(c₀+v) + (w max(L,0) − H)/(c_adverse+v)
    P* ≤ [(c₀+u)(P+2ε) + H]/(c₀−v).

Divide to get a lower bound on τ/P*. This can rule out an early
arrival at the candidate recipient even with no response of any kind.
It says nothing about the recipient's intention or internal clock.

| B4 subset | Early at Rec-B | Forced past half, direct / 0° | Past half, 50 m / 30° | Past ¾ of all, 50 m / 30° |
| --- | ---: | ---: | ---: | ---: |
| All 303 | 142 | 45 | 25 | 37 |
| Also checked B5, 250 | 122 | 40 | 20 | 32 |
| Complete search by issue, 73 | 36 | 9 | 4 | 5 |

Among the 25 half-cycle crossings, 21 are on January 11, three on
January 1 and one on December 15. These are different flags from the
25 potential replies excluded above. Extending the B4 endpoint list
with all broad B5 penultimate times and the single-track candidates
from the paired search raised the largest delay once. No threshold
count changed in any of the ten settings.

For 73 of 303, even the far end of the search band plus the pulse
matching margin was inside a complete half-second block at issue.
We cut the signals there, reran primary extraction through issue and
repeated the independent B4 search using only those four primary
marks. The same A and B histories, features and the entire set of
B4 arrival tuples with strong or weak labels survived in all 73.
The subset comes from scored cases and was chosen after the outcomes.
This is a truncation test. It is **not** an online replication.
At 50 m and 30° none of these 73 by itself excludes a reply by B4.
The [subsequent masked check](prior.md) removes the scored-return
filter and widens the travel gates, even for the same four examples.

Four nonoverlapping examples in those 73, each from a different
slice. Case numbers are one-based in the [shuffled order](case-order.txt).
The final column is a lower bound at 50 m and 30°, rounded down.

| Case | Day | Broad routes | Distinct ends | Smaller angle | Latest delay, ms | a/P | τ/P* at least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 55 | Jan 11 | 48 | 8 | 128.83° | +62.30 | 0.3643 | 0.5157 |
| 211 | Dec 15 | 35 | 6 | 128.59° | −190.89 | 0.3734 | 0.5560 |
| 241 | Jan 1 | 8 | 2 | 117.00° | −163.94 | 0.4355 | 0.5754 |
| 354 | Jan 11 | 170 | 5 | 110.16° | −349.44 | 0.3335 | 0.6849 |

## Joint error check on packet 78 only

An independent calculation kept correlated timing errors and motion
together. [case78.py](case78.py) uses rounded-down angular estimates
and a lower bound 550.91 m checked between nominal centers at the two
measured picks, for each alternative. Define D′ = 550.91 − 2(ρ+uε),
k = w/2. Let true arrivals equal measured ones plus ξ in [−ε, ε].
Use h for the latest measured secondary delay as before.

For B5 keep the shared pick error in the range inequality. Multiplying
the cue lateness at the B5 emission point by c gives a lower bound

    k(D′−c h₀) + k δ_secondary + (1−k)δ − δ_A − (c+u)z.

The coefficient of the primary B5 error is kc−(c+u) < 0. The
secondary error has coefficient −kc. Both adverse errors are +ε,
so their difference cancels, while the cue error is −ε. For positive

    F = k(D′−c h) − H − (c+u)(g+2ε)

the moving-source lateness is at least F/(c+v).

For B4 let P₀,P₁,P₂ be primary positions at B4, A4 and B5
reception, b the recipient displacement from B4 to B5 emission.
For a causal response |b| ≤ vT. Projection onto n gives

    cT + n·b ≥ cx + k(D′−c h₀) + (1−k)δ + kδ_secondary
                − δ_A + n·(P₁−P₀).

Define η = exp(−2 asinh(v √(k/(c²−v²)))) and R = |m−ηn|.
Then c(1−η) = vR, so cT + m·b ≥ η(cT + n·b). Project the
return path onto m to obtain

    c(x+z) ≥ cT + m·b − m·(P₂−P₀) + δ_return − δ.

The shared motion term is at least −uRx − u|z|. Combining the
two inequalities and choosing the adverse excesses gives

    cz + u|z| ≥ η k(D′−c h₀−H) − (u+v)R x − H.

Let J = η k[D′−c(h+2ε)−H] − (u+v)R a − H. Here even
J−2ε(u+v)R > 0, forcing z > 0. Express h₀, x and z using the
shared errors before minimizing. In the resulting lower bound on
the **measured** gap the B4 and cue errors have positive coefficients,
the secondary and B5 errors negative. Thus g ≥ J/(c+u) − 2ε.

The minimum is at c = 1510 in this example. For B5 differentiate
the linear fraction. For B4 put M = (u+v)a, d = D′−H, t = h+2ε.
The sign of the derivative of J/(c+u) is that of

    (c+u)[η′k(d−ct) − M R′] − ηk(d+ut) + MR + H.

Over the tabulated angle search 60–150°, k ≥ ¼, η ≥ 0.979,
R ≤ 2 and |R′| ≤ |η′| ≤ 0.0000145 from the formula above.
The positive terms total less than 88 m while ηk(d+ut) exceeds
119 m. Monotonicity in k follows from |∂η/∂k| ≤ 0.021,
|∂R/∂k| ≤ 2.01 and d−ct > 400 m. The separate cue-arrival
bound printed by the script uses the same projection at B4 alone.
Its worst B4 pick contributes the term −2ε max(0,ck−c+u)
when minimizing k(D′−c h₀)+(c−u)x−H over the shared errors.

| H, m | Earliest measured gap from B4, ms | Critical θ₄ | Cue late at B5 by at least, ms | Critical θ₅ |
| --- | ---: | ---: | ---: | ---: |
| 0 | 186.516 | 78.196° | 96.515 | 73.722° |
| 50 | 131.716 | 98.654° | 63.728 | 86.110° |

Values rounded to nearest. These sharpen the simple calculation on
one selected packet and were never used for population screening.

**How it can fail.** At 90° and H = 50 m a concrete construction
allows a 0.779 ms wait under just the B4 timing constraints. Take
static stations 550.91 m apart and c = 1510. Put B between them
at distance (550.91 − 1510 × 0.048 − 50)/2 from the primary.
The local B4 path uses the excess allowance. A true 48 ms station
delay fits one whole broad history at the allowed errors. Put the
cue source 8 km from the primary on the perpendicular with 50 m
excess to the primary. The cue reaches B by the direct route and
B5 returns directly. The script checks that the times fit. This
construction drops the apparent angle, the B5 spatial constraint
and the other stations. It establishes the importance of the bearing
assumption. It supplies no acoustic evidence for this particular path.
