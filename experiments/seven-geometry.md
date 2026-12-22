# Could two callers produce the same four arrival trains?

Post hoc follow-up to the [seven-click comparison](seven-repetition-plan.md) on [S04](../SOURCES.md#s04-may-recordings). @ZabelinK with OpenAI Codex. The peak offsets, a static construction and a motion bound were known before writing this report. These calculations are explanatory checks on one selected event. They do not update the earlier decision rule. The direct-arrival check asks what a pair of direct arrivals would require if the late peaks really do match across recorders.

[The earlier timing review](arrival-review.md) showed that an entire annotated train could line up with a delayed sound. It left open closely coordinated production. The [voice check](w03-voices-plan.md) also allows two whales of similar size to have similar spacing between the pulses inside a click. A repeated gap pattern or even equal pulse spacing cannot resolve source count here.

## Checks

1. Keep all seven positions at all four peak centers defined in the seven-click plan. Use D and L as earlier and later locators on tags A and B. B has no separate L annotation. Its L peak is selected within a search interval. An absent path can still supply a peak.
2. With equal clock rates, unknown clock origins and static paths, allow arbitrary emission times plus one constant offset per view. Bound the smallest possible worst error per peak, exhibit a fit and realize it with both one reflected source and two direct sources. Check sensitivity to unequal clock rates.
3. Separately allow movement under an ideal flat stationary surface. Bound how sharply the delays can turn as a function of endpoint speed, acceleration and peak error. Compare the worksheet version on A to the two centered versions. The rate, speed and error values are sensitivity settings. Nothing here measures them, validates marine propagation conditions or identifies a hearing organ.

## Static paths have a sharp timing limit

At a tolerance of **0.50556 ms per peak**, a single source with a surface reflection and two direct sources with a 52.33 ms stagger fit the same 28 centers. Even two sources emitting simultaneously work. Below the exact threshold of 91/3 samples at 60 kHz, **all** models with fixed offsets and equal clock rates fail. A second source varying its stagger falls outside that family.

Write each true center as a free time for its rank plus an offset for its view. Form these differences in samples. No time origin is needed.

| Difference | Rank | Observed |
| --- | ---: | ---: |
| AL − BD | 1 | −68,148 |
| BD − BL | 7 | −3,082 |
| BL − AL | 4 | 71,412 |

The model sum is zero. The observed sum is 182. Six errors bounded by ε imply 6ε ≥ 182. This is attained. Use offsets 0, 71,343, 9,403/3 and 71,343 + 9,428/3 for AD, BD, AL and BL respectively. At each rank subtract the offsets and take the midpoint of the extreme values. The [calculation](seven_geometry.py) verifies the largest absolute residual in integer sixths of samples.

### Letting the two clocks run at different constant rates

**Even arbitrary constant clock rates cannot lower the tolerance below 30 samples per peak**, measured on each recorder's own clock. On B alone the late minus early delay is 3,202 samples at rank 1 and 3,082 at rank 7. A fixed delay requires these to agree. Four errors must absorb a 120-sample discrepancy.

Let one B tick span λ A ticks. A tolerance of 30 is possible precisely when

    81416/81425 ≤ λ ≤ 54927/54929.

For necessity, the rank 1 to 7 span is 81,476 samples for AD and 81,365 for BL. Thus 81,476 − 81,365λ ≤ 60(1 + λ). The three differences above now sum to −54,867 + 55,049λ and must total at most 60 + 120λ. These give the two endpoints.

For sufficiency, set each file's observed first D mark to zero. Use offsets 0, b, 3,129 and b + 3,142λ in A ticks, where b = 30(λ − 1). At each rank convert B times to A ticks and subtract the offsets. Allow ±30 on A and ±30λ on B. The [calculation](seven_geometry.py) verifies by exact fractions that all four intervals intersect and successive rank intervals are strictly ordered at both endpoint ratios. Every bound is affine in λ, so the same inequalities hold throughout.

For example, 59,997 Hz on A and 60,000 Hz on B suffice. Both the ±100 and ±1,000 parts-per-million allowances therefore give an exact minimum of 30 **local ticks**. At the example rates this equals .500025 ms on A and .500000 ms on B, rounded. We have no measurement of the actual rate difference.

### Three geometries with the same predicted times

Take a flat surface at depth zero, a uniform 1,500 m/s and a stationary source at depth 44 m. Set both direct ranges to 10 m. Absorb the difference in file clocks into BD's offset. The fitted delays require extra lengths of 78.35833 and 78.56667 m. For direct length d and reflected length H, mirroring the source gives H² − d² = 4 times the product of source and receiver depths. This gives tag depths 43.79088 and 44.00031 m in this example. Put the two receivers at azimuths 60° apart as seen horizontally from the source. Their separation is 10.00110 m.

In general the static excess satisfies H − d ≤ twice the **shallower** endpoint depth by the triangle inequality. Thus each endpoint has a **lower** depth bound of half its path's excess. The chosen depths are examples. Greater depths with a different direct distance may also fit. Moving endpoints require separate treatment.

Keep those receivers and the first direct source. A second source emitting 3,140 samples later needs direct ranges H minus 78.5 m, approximately 9.858 and 10.067 m. The two range spheres intersect below the surface. The script constructs a point 17.276 m from the first source. With simultaneous emissions use radii H themselves. A point 96.979 m from the first source works. This shows ambiguity of the four modeled arrivals alone. It leaves out amplitudes, directionality, other paths and whether any expected arrival was actually recorded. The construction imposes the same stagger at every rank. It provides no evidence that a whale can or did reproduce that rhythm.

The same construction works for the example with unequal rates, using the physical delays 3,129/59,997 and 3,142/60,000 s. Its tag depths are 43.66103 and 43.98354 m. The two-source separations are 17.190 m at the same physical stagger of 3,140/60,000 s and 96.904 m for simultaneous emissions. Each construction checks the selected arrivals only. Other reflections could occur in either model.

## How much motion would a fixed surface need?

Assume the same emitted feature on direct and reflected paths, a stationary homogeneous medium, specular reflection on one fixed plane, straight rays, constant sound speed c ≥ 1,450 m/s and continuous endpoint trajectories with speed ≤15 m/s and bounded acceleration. Allow one constant clock rate per tag within 100 parts per million. The table gives necessary lower bounds on the **larger** peak acceleration of the emitting point and the receiving hydrophone, in m/s². Values are rounded. Each column in this first table uses only one recorder. Unknown clock origins cancel.

| Per-center tolerance | A worksheet | A peaks | B peaks |
| --- | ---: | ---: | ---: |
| Exact | 17.87 | 10.03 | 12.40 |
| One sample | 16.89 | 8.70 | 9.71 |
| 0.05 ms | 14.92 | 6.07 | 4.82 |
| 0.10 ms | 11.98 | 2.11 | 1.87 |
| 0.15 ms | 9.63 | 0 | 0 |
| 0.30 ms | 5.02 | 0 | 0 |
| 0.50 ms | 0 | 0 | 0 |

Zero means this test no longer excludes motion at constant velocity. The exact A worksheet, A peak and B peak bounds come from ranks 2–3–4, 3–4–5 and 5–6–7 respectively. The locator changes a later A center by as much as 92 samples. Neither a fractional-sample error budget nor a common physical feature is assured. Treating every annotation as an exact arrival would substantially change the conclusion. Moving reflectors, different pulses or changing paths can invalidate the bound.

### Derivation

For any three ranks i < j < k let x, y and e denote true direct arrival, reflected arrival and emission time. Use weight t = (xⱼ − xᵢ)/(xₖ − xᵢ), w = t(1 − t) and define Δf = (1 − t)fᵢ + t fₖ − fⱼ. Then Δx = 0. Write g = Δy and u = Δe. Only g > 0 is tested. Let X, Y, E be the corresponding elapsed times from i to k. With endpoint speed at most v < c, the change in direct range satisfies c|X − E| ≤ v(X + E). Thus E ≤ rX for r = (c + v)/(c − v). Emission order is preserved for subsonic endpoints.

If the norm of the acceleration is bounded by a, the position at the interpolated time differs from linear interpolation by at most aw times the squared time span divided by two. This follows by integrating the second derivative in the direction of the error. Define P = wE²/2, R = wX²/2 and S = wY²/2.

* For the direct path, the displacement vector at the middle rank differs from the interpolation of the outer vectors by at most a(P + R) + v|u|. Convexity of the norm gives −cu ≥ −a(P + R) − v|u|. Thus cu + v|u| ≤ ra(P + R), also when u < 0.
* For the reflected path use the mirrored source. The interpolation error of its displacement vector is at most a(P + S) + v(|u| + g). Its two outer vectors differ by at most v(E + Y). Let h be a positive lower bound on both outer reflected ranges, available from c times the smaller outer delay. Set Q = wv²(E + Y)². The weighted mean of the two norms exceeds the norm of the weighted vector by at most T = Q / (h + √max(0, h² − Q)). Indeed the difference of their squares is w times the squared vector difference minus w times the squared difference of the norms. Hence c(g − u) ≤ T + a(P + S) + v(|u| + g).

Combining the two gives

    (c − v)g ≤ T + a [ r(P + R) + P + S ].

For timing errors bounded by δ in local seconds, use the measured weight plus or minus 2δ divided by the measured direct span. To see the extreme weights, vary the middle direct time one way and both outer times the other way. Maximize w on that interval. Lower-bound g using the smaller weight and subtract another 2δ for the three late times. Bound each elapsed span above by adding 2δ and each outer delay below by subtracting 2δ. Divide positive lower bounds by the maximum clock rate and upper bounds by the minimum rate, both relative to nominal. Substitute the sound speed floor everywhere. Larger c increases the left side while decreasing r and the upper bound on T. Take the largest positive acceleration floor across all 35 triples per view. This is a necessary condition only.

### Can the two late trains come from the same feature?

If AL and BL are reflections of the same seven emissions, use **BL as x and AL as y**, then exchange them. The mirrored source has the speed and acceleration bounds of the real source. The interpolation argument for x used only a straight path and bounded motion. It works unchanged for this mirrored source and the first receiver. For y use the same mirrored source and the second receiver. Bound h using the L minus D delay **on the y recorder**. The weight uses one clock, g uses the other and each delay is local. No clock origins have to agree. Exchanging recorders changes the weights and can reverse the sign of the curvature.

The next table uses both sets of centered peaks. The acceleration columns bound the largest acceleration among source and both receivers under the reflection assumptions above. The final column tests a **different** model of direct arrivals, derived below. A dash means no strictly positive bound was obtained.

| Per-center tolerance | BL to AL, m/s² | AL to BL, m/s² | Largest L minus D emission lag, lower bound in ms at a ≤ 5 m/s² |
| --- | ---: | ---: | ---: |
| Exact | 19.34 | 10.62 | 43.00 |
| One sample | 18.02 | 9.64 | 42.26 |
| 0.05 ms | 15.38 | 7.67 | 40.36 |
| 0.10 ms | 11.42 | 4.71 | 35.50 |
| 0.15 ms | 7.47 | 1.76 | 23.57 |
| 0.25 ms | 1.39 | — | — |
| 0.30 ms | — | — | — |
| 0.50 ms | — | — | — |

### If both late peaks are direct arrivals, must the emissions be staggered?

Assume one moving L emitter and two moving receivers. For each rank, AL and BL must mark the **same emitted feature** reaching both receivers along direct straight paths. Keep the constant sound speed, clock, speed and error assumptions above. Cap the accelerations of these three points by a. Pair each L arrival on the target recorder with its D mark at the same rank, with nonnegative D travel time and the same timing tolerance. D and L emission times may differ by any signed amount at each rank. In particular we cannot assume a lower bound h from the measured delay.

Let m be the weighted mean of the two outer target ranges and b the norm of the weighted mean of their displacement vectors. Put C = r(P + R) + P + S. The derivation before substituting T gives

    (c − v)g ≤ m − b + a C,     m² − b² ≤ Q.

Use the same conservative lower bound on g and upper bounds on C and Q as before. Let K = (c_min − v) g_lower − a C_upper. If K > 0 then b ≤ m − K and m ≥ K. Hence

    2mK − K² ≤ m² − b² ≤ Q_upper,
    m ≤ U = (Q_upper + K²) / (2K).

At least one outer L range on the target recorder is at most U. At that rank the signed L minus D **emission** lag equals the local arrival delay minus L travel time plus D travel time. It is at least the smaller outer local delay after timing and rate allowances, minus U / c_min. Take the largest positive bound over all triples and both directions. This bounds the maximum lag across ranks. It provides no lower bound for every rank.

At 0.10 ms tolerance, x = BL and y = AL, ranks 3–4–5 give U ≈ 24.093 m at a ≤ 5 m/s². At rank 3 **or** 5 the L emission must then lag D by at least 35.49 ms. With a ≤ 10 m/s² the figure falls to 16.88 ms, and at 15 m/s² the test gives no positive bound. At 5 m/s² and 0.10 ms, lowering the sound speed floor to 1,400 m/s and widening the clock tolerance to 1,000 parts per million still gives 33.81 ms. At 0.25 ms the original 5 m/s² test already loses its positive bound. The simultaneous static examples above use still wider tolerances.

### Does any direct pair fit that tight tolerance?

This first example sets aside the B worksheet credit. See the [fixed-offset follow-up](#what-if-d-must-stay-with-tag-b) for the additional constraint.

**Yes, as moving points with a varying stagger.** With 0.10 ms allowed per peak, a speed cap of 15 m/s and acceleration cap of 5 m/s², the reflection model above fails. Two direct sources and two receivers can meet all 28 windows with those same caps. A synthetic example uses 1,450 m/s and nominal clocks. The seven L minus D emission lags in milliseconds are 44.346, 47.886, 49.874, 52.428, 52.426, 50.953 and 49.806. The points stay at least 1.25 m apart. These are mathematical paths found by fitting the chosen peaks. They assume no body dimensions, orientation, other paths, amplitudes or production constraints.

The [exact check](seven_geometry.py) needs no optimizer. Put the first AL center at zero and add 2.510/1,450 − 71,350/60,000 s to B after subtracting that same file index from both tags. Keep the two receivers at depth 44 m and the sources at 45.25 m. For each horizontal path start with the affine term p + v(t − 0.90). Add the double integral of the listed piecewise constant accelerations starting at −0.10 s. Smooth each internal acceleration step by a linear ramp of half-width d = 0.01 s. Specifically an acceleration change at time u multiplies the position term

    [max(0, t − u + d)³ − max(0, t − u − d)³] / (12d).

The acceleration stays within the cap by convexity. Smoothed velocity is the mean of the original piecewise linear velocity over [t − d, t + d], so the unsmoothed speeds at the knots suffice. The checked interval [−0.09, 1.46] s is inside the knot range by d on each side. Equal-depth pairs stay more than 1.40 m apart on a 10 ms grid and can approach by at most 0.15 m from the nearest grid time. For each emission and receiver, the squared distance traveled by sound minus squared source-to-receiver distance has opposite signs at the two limits of the window, both after emission. The unique crossing lies inside because receiver speed stays below sound speed. All these checks use rational arithmetic.

The example establishes feasibility under the stated point model only. Peak selection alone cannot guarantee either the required accuracy or a shared emitted feature, especially on BL. Even a guaranteed positive emission lag could belong to a motif prepared well before either train. It would establish neither a reaction nor the identity of a listener.

### What if the dominant scattering site changes?

The mirror argument needs specular reflection on one fixed plane. A different model can fit the 28 times within 0.10 ms even with a stationary source and receivers. Allow several fixed scattering points on one plane. At each rank suppose **one site supplies both selected late peaks**, but which site dominates can change. Assume a common emission for all four arrivals of a rank, constant sound speed, straight paths and no processing or scattering delay.

At least **six distinct sites** are required in this static model. A reused site would give a constant late minus direct delay on each recorder. With six samples of error per mark the measured delay can change by at most 24 samples. Among ranks 1–6 every pair violates this on at least one recorder except 2 and 5. For that pair the A direct span and B late span must measure the same elapsed time. Even with affine rates within 100 ppm of nominal the intervals are disjoint, since (37039 − 12)/1.0001 > (37005 + 12)/0.9999 in nominal samples.

Six also suffice. Put X=(0,0,40), A=(−10,0,40), B=(10,0,40) in metres with sound speed 1450 m/s and nominal clocks. Set B's clock offset q to the midpoint of the extreme measured BD − AD differences. At each rank take the direct arrivals to be t=(AD + BD − q)/2 and t + q, within 5.75 samples of their marks. Both direct paths are 10 m, fixing a common emission. Set H_A=10 + 1450(AL − t)/60000 and H_B=10 + 1450(BL − t − q)/60000. To reach the late marks via S=(x,y,0), solve for r=|X−S| using |S−A|=H_A−r and |S−B|=H_B−r.

    r = (H_A² + H_B² − 200) / (2(H_A + H_B))
    x = (H_A² − 2 H_A r − 100) / 20
    y² = r² − x² − 1600

All seven solutions have y² > 0 and 0 < r < min(H_A,H_B). With these seven sites fixed, switching the dominant site each rank matches both late marks exactly. Averaging each H over ranks 6 and 7 for one shared site there gives six sites and at most five samples of late error. The construction permits nonspecular scattering. It fits selected times only. It assumes changes in dominance without predicting amplitudes or checking arrivals from the other sites. It gives no evidence that these sites existed.

## What if D must stay with tag B?

**Review follow-up.** The original note omitted a relevant credit. Row 7 of sw140b_Coda_19 has Focal = 1. Row 7 and row 8 of sw140a_Coda_15 both have Focal = 0. BL comes from an unmarked search and has no separate credit. Taking the B label as given makes a fixed short D–B distance a useful additional constraint. It does not specify the location of the sound source on that animal.

The original moving example sets that constraint aside. A, B and L each reach about 14.7 m/s, as seen even in 0.1 ms secants of the paths. L comes within 1.263 m of A at 0.935 s. The D–B distance changes from 11.600 m at −0.090 s to 4.236 m at 0.731 s. That geometry cannot represent a source rigidly attached to B. The first fixed-site example put the source 10 m from B. Keep both calculations as timing comparisons.

### Slower direct paths

The [rigid-offset check](seven_wearer.py) provides two fitted alternatives at **5 m/s and 5 m/s²**. D follows B with a constant displacement (0,d,0). Use c = 1,450 m/s and clock rates of 60,006 Hz for A and 59,994 Hz for B. These are choices inside the original uncertainty box. The two fits use distinct paths and origins.

| d | Closest simultaneous L–A distance | Minimum for every other pair | L after D |
| --- | ---: | ---: | ---: |
| 5 m | 224–225 mm | >1.440 m | 52.11–54.91 ms |
| 3 m | 192–193 mm | >0.475 m | 50.28–53.29 ms |

The times alone permit the two-emitter interpretation with the early emitter moving with B. Both fitted examples require a very close pass by L. We model points, without body dimensions, orientation, occlusion, or dynamics of the tags on the animals. We have no reason to infer that a whale actually made such a pass. The numerical search favored greater separation near rank four. Neither example proves the largest attainable clearance.

For reproducibility, the script contains the fitted parameters from numerical search and checks them independently by rational arithmetic. Use axes x,y,z relative to depth 44 m. Apply the earlier integrated acceleration formula separately to each axis with the grid in the script and 4 ms smoothing half-width. The affine intercept is at .90 s. Tabulated coefficients use units of 10⁻⁵ m, m/s or m/s². Emission offsets use 10⁻⁷ s. Subtract the first AL index from every nominal arrival, subtract 71,350 further samples for B, divide by the corresponding rate and add the listed B origin times 10⁻⁵/1,450 seconds. The last term represents the fitted path correction in units of 10⁻⁵ m divided by sound speed.

The knot speeds and acceleration norms are below 4.998 in SI units. The same convexity argument as before applies. For each of 28 arrivals, bracket the crossing within 5.98 samples of its mark. Start no earlier than emission. The propagation distance minus source-to-receiver distance increases strictly with arrival time. For each interval of width h seconds the distance between two moving points can fall by at most 5h metres from its midpoint value. Bisect until this proves the listed lower bounds over the full interval. One explicit time proves each L–A upper bound.

### Must L pass that close?

The example distances above are **not** necessary bounds. A weaker proximity conclusion applies to all direct fits within this model. Use the same BL-to-AL triple 3–4–5, 0.10 ms errors, c ≥ 1,450 m/s, clock rates within 100 ppm and acceleration cap a = 5 m/s². Let M be the rank-four L-to-A propagation range. Let u be interpolated outer emission time minus the middle emission time. With the earlier symbols,

    M = m − c(g − u),     c u ≤ a c(P+R)/(c−v).

The second inequality follows from c u ≤ a(P+R)+v|u| when u ≥ 0 and holds trivially otherwise. Use upper bounds for m, P, R and a lower bound for g. For larger sound speeds the error terms decrease. The upper bound on m also decreases while K² ≤ Q, since (Q+K²)/(2K) decreases with K there. If K² > Q a fit is impossible. At v = 5 the range M is below 2.018 m. During propagation A can travel at most vM/c, so the **simultaneous L–A distance at that emission is below 2.025 m**. The rank-four emission lag exceeds 50.10 ms by subtracting M/c from the lower local AL minus AD delay. At v = 4.2 the simultaneous distance must be below 1.267 m. These results leave a wide gap between required and achieved proximity.

### A stationary alternative with D three metres from B

Use the same six-site construction with D = (0,0,25), A = (−a,0,25), B = (b,0,25), a = 20 m and b = 3 m. Keep q as the apparent BD minus AD delay. B's additive clock offset is now q + (a−b)60,000/1,450 samples. Replace the first 10 in each total path length formula by a or b respectively. For the new sites use

    r = [b(H_A²−a²)+a(H_B²−b²)] / [2(bH_A+aH_B)]
    x = (H_A²−2H_A r−a²)/(2a)
    y² = r²−x²−25².

The six positive solutions give direct errors at most 5.75 samples and late errors at most five samples. The transmitter can remain at a fixed short distance from B throughout. As before, selecting a different dominant nonspecular path by rank is a modeling assumption. This does not rescue the single fixed mirror.

## Replay

Use Python with NumPy and assertions enabled, the S04 A15 and B19 worksheets and FLAC files in D, and a trusted FLAC executable in DECODER. The script verifies the [peak reader](seven_repetition.py) and reuses its pinned inputs. It also prints sensitivities for a lower speed of sound, a wider clock tolerance and slower endpoint motion.

```sh
python3 -I -B experiments/seven_geometry.py "$D" --decoder "$DECODER"
python3 -I -B experiments/seven_wearer.py "$D" --decoder "$DECODER"
```
