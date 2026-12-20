# Which pulse came first?

[Forecast](../../theories/failed/sonar-midpoint.md) · [Run it](README.md) · [A check that ignores the disputed clock](angular-limit.md)

A pulse and its alleged reply changed order between two stations.
A direct causal sequence cannot do this in a common uniform medium.
Choosing different pulses could. We therefore asked how many other
assignments the same [Norway recordings](../../SOURCES.md#s09-whalesonic)
allow. All of this is retrospective, uses the exploratory 0.40 m
scale and leaves every forecast unchanged.

## The original links

For each of 424 scores at Rec-B, [paired.py](paired.py) sought each
four-pulse history separately in the companion's stable tracks.
Require the [travel limit](limits.txt) at every mark, absolute delay
slope ≤15 ms/s and maximum residual ≤2 ms about a fitted line.
Require a unique history for each, distinct local directions on both
edge sets, no common pulse, and the first potential return within
5 ms of the B extrapolation, inside both timing and direction gates.
The two histories need not still be interleaved on that station.

- 377 incomplete, 7 ambiguous, 7 return mismatches, 2 rivals and
  **31 matches**. The 31 split 4 on December 15, 2 on January 1,
  25 on January 11. No links at any of the 48 shifts of the entire
  reference by ±k√2/2 s for k = 4…27. Some shifted histories fall
  off the recording. Development had 1/131 real and zero shifted.
- Only 11/31 cues stayed in the middle half of the other clock's
  interval. 18 changed side of the midpoint, including cues outside
  that window. Nine B5 minus A4 gaps fell below −10 ms, all on
  January 11. At 3 ms per pick the [timing-only constraint](arrival-bound.md#a-one-sided-test-of-the-predicted-direction)
  puts 8 of 13 apparently early cues beyond half at the recipient
  and 10 of all 31 beyond three quarters. At both 0.25 and 1 ms
  these counts are 9 and 11.
- Compare the two B anchors, two A cues and two B returns using
  1.41 ms filtered waveforms and absolute normalized correlation over
  ±0.80 ms. Require an interior peak ≥0.60 with margin ≥0.08 outside
  ±60 µs. Respectively 8, 5 and 7 passed. **Zero passed all three.**
  The signals may differ with aspect and propagation. Timing alone
  cannot tell a direct pulse from a reflection or a one-cycle slip.

## A second search without seeing the companion links

A second analyst using Codex received just the shuffled primary
histories, targets, station mapping and travel limits. The
[separate plan](blind-plan.md) was fixed before inspecting pressures
or the results of the first matching procedure. This masks the
secondary timing decisions. The supplied target and shared samples
preclude a blind prospective test of the forecast.

[blind.py](blind.py) reproduces the packet hash and all 2,968 real
or shifted rows of the independent calculation. The SHA-256 of
`independent_matches.csv` in the recorded environment is
`2230280fbb1f6075234c82b3f8dbd8668e25759e3354aa7d8f7bac9d57fd3b88`.
It evaluates separately A1–4, B1–4 and B1–5 using another peak list,
cross-station waveform correlation and evolving local delays. For
sign, retain **every** broad alternative once A1–4 and B1–5 each
have a strong solution. If any combination can get within 2 ms of
zero or give the other sign, count it as uncertain. A unique link
also needs compatible, isolated histories including B1–4 alone.

| Decision | Real | ±7.311, ±17.073 and ±29.917 s |
| --- | ---: | ---: |
| Edge | 3 | 201 |
| Missing | 86 | 2,332 |
| Crowded | 16 | 0 |
| Broad only | 136 | 10 |
| Strong, all positive | 130 | 0 |
| Strong, unclear sign | 33 | 1 |
| Strong, all negative | 20 | 0 |
| Total | 424 | 2,544 |

That is 183/421 strong vs 1/2,343 in bounds. **Zero unique.**
The 20 with only negative lags include 17 on January 11 and three
on January 1. Of the earlier nine reversals, three have only
negative strong-supported assignments, two admit both signs and
four have broad support only. A stable echo can be hard to match
under artificial shifts and still fool both methods.

On the 31 original matches [witness.py](witness.py) also checks
other buoys. Of 29 with Rec-A available, seven each have single
cue and return links and one a joint match. At Rec-D the counts
are four, three and zero among 31. Neither gave a joint link on the
development packet. These are more views of the same events.

## One packet

The only joint match at three stations is shuffled case **78**,
recording `2024-01-11--08-00-48--04-35-27.hdf5`, slice beginning
at 6,300 s. Times are zero-based ticks of 10 µs within the slice.
A and B name putative trains. Rec-A and Rec-B are instruments.

| Station | B4 | A4 | B5 | B5−A4 |
| --- | ---: | ---: | ---: | ---: |
| Rec-B | 8053015 | 8097347 | 8107890 | +105.43 ms |
| Rec-A | 8050552 | 8112545 | 8105431 | −71.14 ms |
| Rec-C | 8017603 | 8130965 | 8072479 | −584.86 ms |

The independent Rec-A search gives 13 broad A and 40 B5 routes,
covering −92.77 to +5.07 ms. Rec-C has 21 broad A and 129 B5
routes, spanning −603.02 to −564.90 ms. Rec-C has no strong B4
route on its own. All three original waveform checks fail here.
The following implications are conditional on the assignments.

### A distance and time implication independent of the bearings

Suppose the emission points are distance d apart. Let Δ be B5
emission time minus A4 emission time. For constant speed c ≥1400 m/s,
receiver speed ≤u = 10 m/s and pick errors ≤ε, a negative measured
gap of magnitude G > 2ε implies

    d − cΔ ≥ (c−u)(G−2ε) − excess of A4 path.

Indeed the direct ranges can differ by at most d plus receiver
motion during the true arrival interval. Rearrange the two arrival
equations, allowing all extra delay on A4. A positive gap of size G
gives the reciprocal inequality for d + cΔ with the excess on B5.
If B waited for A, d ≤ cΔ. For a single reflection off a flat surface
the excess is at most twice receiver depth by reflecting the receiver
and applying the triangle inequality.

At ε = 3 ms, waiting requires ≥804.6154 m excess on A4 at Rec-C and
≥90.5446 m at Rec-A. In reverse, waiting for B requires ≥138.2077 m
excess on B5 at Rec-B. With depth ≤25 m and only direct or single
surface paths, the Rec-C and Rec-B constraints give d ≥421.41 m by
addition. If the recipient can move at 15 m/s, the cue needs at
least (d−cΔ)/(c+15) after B5 emission to reach it when that numerator
is positive. The bound from Rec-C is ≥533.29 ms, decreasing to
519.54 and 490.07 ms if pick errors are 10 or 25 ms each. The
minimum over c is at 1400 because the expression from the measured
gap increases with c. More complicated paths are unconstrained.

The [constructed cases](checks.py) intersect wavefronts with moving
receivers and optional surface images. All 100,000 artificial scenes
obey the corresponding inequalities, including 30,873 with opposing
constraints. This checks the arithmetic, not whether these are the
paths on the recording.

## Search for another chronology

Drop the local direction screen on Rec-C. Keep every Top peak of
21-sample running band power maximal over ±4 ms and greater than
eight times the previous 100 ms block's median, plus the original
core picks. Enumerate all disjoint four- and five-pulse paths within
the travel limits. Seven of nine reversals admit nonnegative order
with the 15 ms/s and 2 ms linear gates. **All nine do** at 30 ms/s
and 5 ms. In 78, this changes zero of 70 possible pairs with
nonnegative order to 124 of 10,402.

[continuity.py](continuity.py) checks the next and previous eight
seconds outside each train. Use all corroborated Rec-B marks within
0.105 of that train's endpoint direction, including irregular ones.
Project each candidate delay line to these marks, counting any
nearby Rec-C peak. For 78 there are 13 before and 11 after for A,
10 before and 14 after for B. The original lines explain 48/48
within 5 ms, the best nonnegative alternative 36/48. At 15 ms the
counts are 48 and 40. Requiring the same narrow cone at Rec-C
reduces the 5 ms counts to 11 and 9. See `witness.csv` for
one-period shifts and all other cases, including rival wins.

A fixed line could unfairly suppress changing speed. For each
adjacent pair on one moving source, a gap between emissions Δt
and a gap at a station p satisfy |c(p−Δt)| ≤ up+vΔt for direct
propagation. Hence between stations the ratio of true intervals is
in [1/Q,Q] for Q = 1410 × 1415 / (1390 × 1385). This uses c ≥1400,
u ≤10 and v ≤15 in m/s. It need not hold if paths switch.
[flexible.py](flexible.py) relaxes pick errors independently at
each end of every interval and allows cross-role peak reuse. At
3 ms it finds full matches even on 32 of 169 shifted tests of the
31 links. A timing fit alone is weak evidence.

[assign.py](assign.py) instead requires a single continuous true
time within ε of every pick at each station, the true travel gates,
adjacent interval ratios in range, and a distinct observed peak per
mark. Hold the nine core marks, include all exterior marks. Compare
a reversal of ≥10 µs with a nonnegative true gap. Solve with mixed
integer linear programming and recheck the selected peaks, time
boxes and inequalities directly. All nine retain the original order
at every budget. The last three columns show whether a complete
alternative with **nonnegative** true gap also exists.

| Case | Original gap, ms | Exterior marks | Original / rival within 5 ms | 0.25 ms | 1 ms | 3 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 306 | −290.32 | 16 | 16 / 12 | No | Yes | Yes |
| 274 | −216.34 | 32 | 30 / 30 | Yes | Yes | Yes |
| 216 | −389.78 | 47 | 47 / 36 | No | No | Yes |
| 74 | −335.92 | 48 | 48 / 38 | No | No | Yes |
| 78 | −584.86 | 48 | 48 / 36 | No | No | Yes |
| 182 | −324.62 | 52 | 39 / 43 | No | No | Yes |
| 333 | −347.81 | 48 | 47 / 39 | Yes | Yes | Yes |
| 367 | −422.59 | 48 | 35 / 40 | Yes | Yes | Yes |
| 235 | −441.44 | 36 | 36 / 24 | Yes | Yes | Yes |

The first comparison counts matches from straight extrapolations.
The right three permit nonlinear adjustments. `assignments.csv`
records feasible solutions. Multiple optimal assignments exist.

## Fourth station and the geometry of the alternatives

At 1470 m/s, a scan over both depth branches using the three
stations in case 78 can reproduce the estimated angles between
the sources (110.19°, 93.14°, 114.46°) to within 0.702°. Changing
the slant edges to 0.50 m gives a fit within 4.583°. These are
attained discrepancies from a numerical search with free ranges.
They do not prove global optimality, an upright buoy or a common
animal trajectory. The code also runs at 1440 and 1510 m/s.
See [triangle.py](triangle.py) and `geometry.log`.

After Rec-D failed the original search, the [follow-up plan](../sonar-midpoint-plan.md#fourth-station-predictions-before-a-second-search-there)
at `5f5d2d6` fixed an independent waveform prediction. Each
A arrival on D should lag Rec-B by 318 ±20 ms and B should
lead by 195 ±20 ms. The A train did fit. All four pulses on all
20 broad routes including five strong ones fell within the band
(317.99–330.96 ms), with no full A route under any of six shifts.
**The joint prediction failed.** Neither B4 nor B5 passed the
independent direction screen at the true offset.

### Use only the other stations' time envelopes

One nonnegative Rec-C assignment without extra stations used
ticks 8073324 and 8075324, putting its A4 240.23 ms before Rec-B's.
Every broad Rec-D cue then lies too far away in time for the 424 ms
C–D allowance. Instead of fixing one fit, give every core event its
full measured range over all broad Rec-A routes and the original
assignment, and all Rec-D cue routes. Require true times compatible
with these ranges allowing pick error. Use A–C 389 ms, C–D 424 ms,
B–C 494 ms from [the geometry gates](witness-limits.txt).
Treat envelopes independently, allowing intermediate times even
where no peak was found.

With either extra station alone, a full nonnegative fit fails
at 3 ms. With both, the original assignment remains feasible
at all three budgets. The latest possible Rec-C B5−A4 using
both at 3 ms is **−520.558 ms** with all 48 exterior marks,
**−468.350 ms** with one omitted, taking the maximum across
omissions. Replacing the peak list with 13,638 candidates from
the independent detector also gives no full nonnegative solution.

With two exterior omissions the result breaks. **Two of 1,128
pairs** allow nonnegative order, dropping Rec-B ticks 7667773
and either 8161628 or 8308063. One construction puts Rec-C
A4 at 8126161 and B5 at 8129030 with a true gap of +29.552 ms.
It need not satisfy a full physical or waveform model. An omitted
peak or a misassigned exterior pulse is plausible. There is no
empirical guarantee that all 48 are correct.

A separate rational calculation checked the latest gaps. To
reproduce its logic for each fixed observed pick, intersect the
box of allowed primary time p and companion time q with the
travel strip and any additional interval for q. From the preceding
polygon carry forward min(q−p/Q) and max(q−Qp). At the next
primary time p′ these give lower and upper limits after adding
p′/Q and Qp′. The intervals in primary time are strictly ordered.
The reachable set is convex for each discrete history. Keep
different histories separate, discarding a pair of limits only
when another history contains the entire interval at every
continuation with the same omission budget. Repeat on reversed
negated times and intersect at the endpoint. Optimize the two
tracks separately. If the solutions share a peak, branch on
forbidding it in one track or the other. The independent check
obtained the same extrema. The published replay uses the joint
integer program, with direct substitution and small exhaustive
tests, and does not need this second implementation.

### Do the three stations require an order on Rec-D?

This final check conditions on the original assignments at Rec-B,
A and C. It uses no observed Rec-D pulse. For each pulse freeze
these three receivers at their own measured picks, D at the
measured Rec-B time. Use track depths, a position allowance ρ
at each of those instants and either the receiver or its image
across a flat surface. Check all 16 choices independently per
pulse. Let c ∈ [1440,1510], κ = u/1440, ε = 0.003, and

    E = 2[ε(1+κ) + ρ/1440].

The lag vector x from Rec-B to A and C has error at most E per
component at the frozen nominal positions. Let x* be the actual
lag there, M the two corresponding baseline vectors as rows and d
the baseline to D. Here d is a vector, unrelated to the earlier
source separation. Write d = λM + h n with n a unit normal to
the plane of M. Put r for the range from B to the source, U its
unit bearing and z the D minus B lag for the frozen receivers.
Expand squared ranges to get

    F(z) = z + c z²/(2r)
         = λ x* − h n·U/c + [K/c + c λ(x*²)]/(2r)
    K = |d|² − λ (row norms of M squared).

Products with λ denote dot products. F is increasing on z ≥ −r/c.
For a trial lag t, let σ = +1 for a lower bound on the cue
and σ = −1 for an upper bound on the return. A lower bound on
σ[F(z)−F(t)] is

    S + [σK/c + cJ]/(2r)
    S = σ(λx−t) − (sum |λᵢ| + |sum λᵢ|)E/2 − h/1440
    J = σ(λ b − t²).

For bᵢ take max(0,|xᵢ|−E)² if σλᵢ > 0 and (|xᵢ|+E)²
otherwise. The absolute sum accounts for the shared B error.
The code requires S and K positive. For a positive cue trial
it also requires J positive. For the return, 2r ≥ |M_C|−c(x_C+E)
by the triangle inequality. Check positivity of this lower bound,
the domain of F and positivity of

    S [|M_C|−c(x_C+E)] − K/c + cJ

at both speed endpoints. This last expression is concave in c.
The lower domain test on negative t is also sufficient at those
endpoints because the bound on −r/c is monotone. A 0.1 ms grid
finds sufficient margins. This gives no claim to sharpness.

For a moving D, let ℓ be its true arrival time minus the measured
B time. Then |ℓ−z| ≤ ε(1+κ)+2ρ/1440 + κ|ℓ|. Apply this at each
pulse and allow another 2ε on the measured D gap. The resulting
upper bounds for that gap, rounded to nearest 0.001 ms, are

| ρ per station | 0 m | 2 m | 5 m | 6 m | 7 m | 10 m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D gap at most, ms | −51.993 | −36.843 | −14.267 | −6.642 | +0.789 | +23.262 |

A 7 m allowance already removes this contradiction. The absence
of a reliable B train at D means that the prediction could not be
checked there. Neither this calculation nor the [separate bearing
test](angular-limit.md) repairs missing identities or direct paths.
