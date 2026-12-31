# Can we recover the middle click after taking tempo away?

29 December 2026 UTC · [S04 pressure and access](may-distance.md) · [endpoint plan](may-rhythm-plan.md) · [motion test](may-bend-plan.md) · [smooth paths](may-smooth-plan.md) · [timing and power](may-tolerance-plan.md)

**One pair, two openings, two receivers.** In these selected recordings, the fractional position of the middle click differs slightly between the two openings. It nearly repeats on the other device for each opening. We can bound when this implies a difference at emission. We can also construct continuous-velocity trajectories that hide the distinction if later peaks are admitted. No independent speaker, perceived difference, response, category or meaning is established.

## Recorded timing

[Gubnitsky et al., 2025](https://doi.org/10.1038/s41598-025-97009-z) · Dominica Sperm Whale Project. R and S identify the two recorder files in [the source ledger](sources.md), `sw140a_Coda_15` and `sw140b_Coda_19`, rows 2 and 6 on 20 May 2018. With the first and third local peaks given, withhold the middle annotation from the timing search. Find the strongest mean-removed 43-sample window at least 20 ms inside both endpoints. Let u be the fraction of total duration elapsed at that center. Reuse u on the other receiver's own first-to-third span to predict its middle. Try the other opening's u instead, or reverse the two gaps. Neither the absolute time origin nor a constant time-scale factor affects u.

| Target recording | Total ms | Middle position, % | Error from same opening, ms | Error from other opening, ms | Reversed, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| R, first | 814.417 | 67.0705 | 0.0104 | 5.481 | 278.040 |
| S, first | 814.233 | 67.0692 | 0.0104 | 5.602 | 277.977 |
| R, second | 753.400 | 67.7573 | 0.1038 | 5.184 | 267.463 |
| S, second | 753.233 | 67.7435 | 0.1037 | 5.069 | 267.404 |

The middle moves by about **0.68 percentage points** after matching the endpoints. All four correct transfers beat both alternatives and stay within 1 ms. The same holds at the three other window widths. A 60 kHz sample is 0.0167 ms. The sub-sample prediction residual is an arithmetic difference between ratios, not timing precision. The energy winner is within ten native samples of the separately picked middle peak at the primary width. It wins by 9.98–15.80 dB over any center at least 5 ms away. A longer window produces a tie in one comparison. Both openings have the **same** coarse negative sign by the [quartet definition](quartet-plan.md), X = log((1−u)/u) ≤ −0.1. Both have a longer first gap.

**Selection already helps this task.** These same full rows were paired in part by requiring every corresponding marked gap to match within 2 ms. For source fraction u and target minus source gap changes Δa and Δb, middle transfer error at the annotations is |(1−u)Δa − uΔb|, necessarily ≤2 ms. The interior scan removes the reference middle mark from that step only. Two directions and four window widths are repeated measurements on two selected openings. The results are neither blind identification nor an accuracy estimate on a population. The original [6 dB contrast requirement failed](may-distance.md).

## Three different timing questions

1. **At the recorders.** Allow independent ±0.5 ms errors at each of the three positions. A common affine map per opening preserves the gap ratio. Intersect the two receivers' ratio intervals on each opening. The possible X values are [−0.716884, −0.705821] and [−0.748091, −0.736571] to six decimals. They are disjoint. They also separate on each device individually. Within each device the first overlap is at 1.344 ms on R and 1.319 ms on S. With *zero* error the two devices disagree slightly on each opening. Empty intersections cannot be used to distinguish openings.
2. **At emission, bounding only speed.** During one opening take homogeneous sound speed c ≥1450 m/s, straight direct paths, source and receiver speeds ≤V, rates independently within 20 ppm. A gap at emission T and its corresponding arrival gap J satisfy c|J−T| ≤ V(T+J). Thus the ratio can change by a factor up to ((1450+V)/(1450−V))² times 1.000020/0.999980. The common outer bounds first overlap at V ≈3.554 m/s with 0.5 ms of mark error. At 5 m/s the overlap is real in the speed-only model. See the first construction below.
3. **At emission, also bounding acceleration.** Set V=5 m/s and require acceleration ≤5 m/s² for each endpoint, slant ≥10 m from each emission to its reception throughout a triple and 0.5 ms per mark on top of each center choice. The primary X intervals still separate. Which part of the recorded pulse is admissible now matters. See the table and second construction below. None of these motion or timing limits is a measurement of these animals or tags.

| Possible timing reference | Common X, first | Common X, second | First overlap as mark error rises |
| --- | --- | --- | ---: |
| Strongest interior window, outer peaks fixed | −0.72267 to −0.70290 | −0.75345 to −0.73387 | 0.9810 ms |
| Three annotation-local strongest peaks | −0.72180 to −0.70201 | −0.75304 to −0.73286 | 0.9752 ms |
| Every detectable center through each peak | −0.72471 to −0.69911 | −0.75058 to −0.73003 | 0.7286 ms |
| Also later detectable centers | −0.73057 to −0.69388 | −0.76077 to −0.72533 | 0.2746 ms |

The [detectability rule](may-energy-plan.md) admits every 43-sample window starting the search 120 ms before the selected peak, at ≥10% of its RMS and ≥6 dB over the measured background. The extension includes centers whose complete window ends before annotation +3 ms. No sign or shape condition. A higher relative floor or a better path label can make the intervals separate again. At 0.5 ms error and the 10% floor, allowing **27** ticks (0.450 ms) after each peak preserves a separation of the two common bounds. At **28** ticks (0.467 ms) they first overlap. A 50% RMS floor preserves separation through the full extension. The greatest relative floors permitting overlap at the tested width are 0.03034 through the peak and 0.36264 with the extension. These are limits of a timing inequality on this particular mixture. Overlap alone does not construct an alternative.

## How to bound distortion within a triple

Write F(t) for the reception time from emission t, D = c(F(t)−t) for the direct path length and n for the unit ray from emission position to reception position. Source and receiver velocities are v_s(t) and v_r(F(t)), with accelerations a_s and a_r. Assume Lipschitz velocities. Differentiating the propagation identity, with the second line valid almost everywhere, gives

```text
F′ = (c−n·v_s)/(c−n·v_r)
(c−n·v_r) F″ = n·(a_r F′²−a_s) + |(I−nnᵀ)(v_r F′−v_s)|² / D.
```

Let m = 1445/1455, M = 1/m, H the lower bound on D and A the acceleration bound. Then m ≤ F′ ≤ M. The last squared term has a sign. Consequently −L ≤ F″ ≤ U for

```text
L = A(1+M²)/1445
U = L + 25(1+M)²/(1445 H).
```

Let p1 and p2 be the averages of F′ on the two consecutive **emission** gaps, and W their total emission span. Average the inequality −L(y−x) ≤ F′(y)−F′(x) ≤ U(y−x) over all x in gap one and y in gap two. The mean y−x is W/2 for any split. Thus p2/p1 ≤ min(M/m, 1+UW/(2m)), and p1/p2 ≤ min(M/m, 1+LW/(2m)). Take W at most the largest measured span with errors divided by (1−0.000020)m. Divide the lower received ratio bound by the former factor and multiply the upper by the latter. Include the extreme ratio of clock rates. Compute each pair of bounds before intersecting across devices. The first-overlap acceleration at H=10 m, e=0.5 ms is about 15.17246 m/s² for the primary centers and 0.26261 m/s² with the extension. These are sufficient-test boundaries.

## Actual ambiguity in arrival times

The following are exact synthetic alternatives using [relative data](may-bend-input.tsv). No inferred coordinates, predictions of pressure shapes or claim about the physical source count. Clocks have exact rates with one fixed offset per device, and c=1450 m/s. All three hypothetical actors have continuous trajectories, including the long gap. Both receivers lie on the same side of one source along a line.

**Strongest interior centers, speed cap only.** [The first construction](maybend.py) matches the twelve positions within 0.5 ms. One model uses two different emitted second-to-first gap ratios, 0.490983 and 0.476006. The other uses 0.483538 both times. On a segment of emission duration T, the increment (c−v_s)T must equal (c−v_r)J at both receivers. The intersection of these intervals fixes allowable T and hence a possible common ratio. The resulting speed never exceeds 3.610 m/s. The equal-ratio construction changes velocity abruptly at the pulses. The acceleration test rules this particular explanation out under its additional assumptions.

**Extended centers, continuous velocities.** [The second construction](maysmooth.py) chooses earliest, latest, earliest admissible windows in the first opening and the opposite extremes in the second. It adds errors of 0.5 ms in those same directions. Now both models predict **exactly the same twelve true arrivals**, the same first and last emissions of each triple and the same timing errors. The middle emissions differ between models by +0.150 and −0.222 ms. One source uses u=0.673906 both times. The other uses 0.673721 and 0.674201. Speeds are below 1.672 m/s, accelerations below 4.100 m/s², and all ray lengths exceed 28.9 m. The bridge joins each pair of arcs at continuous velocity. This particular equal-ratio recipe already exceeds the acceleration cap at 0.45 ms. A failed recipe is inconclusive.

A sharp, validated direct arrival could remove the late alternatives. In particular, if earlier pressure is known to come from the same emission, a later component cannot be the first physical arrival. Our timing stress test deliberately leaves that identity open. No result here shows a difference in communication, the number of callers or the acuity of a whale.

## Local verification

From this directory, the following two commands use only Python 3.12 and the four rows of relative elapsed ticks in `may-bend-input.tsv`. No absolute file times or sound required.

```sh
python -IB maybend.py
python -IB maysmooth.py
```

To rebuild the timing summaries, the center search, all 525 speed and 3,456 acceleration comparisons and the discrete sensitivities, use the [37-output May replay](may-distance.md#reproduce). It recomputes the four-row file from the pinned S04 originals and asserts byte equality. Inspect `may-rhythm.tsv` for the transfers, `may-bend-bounds.tsv` for the ranges and `may-smooth-models.tsv` for both successful and failed constructions. The printed field `common` means an intersection across receivers. Synthetic coordinates and relative durations in the model tables have no common time origin with the original sound files.
