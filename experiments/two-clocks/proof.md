# Two local intervals and the time available at a source

We test a **particular pair**. A later emission could respond to an earlier part of a train. The test cannot establish listening, intent or animal identity. A pair of microphones on its own cannot provide these angles. At Blake each receiver is an array of four hydrophones.

## Time budget

Let A and B be source positions at emission. Let X denote one array, p and q the ranges AX and BX, s the separation AB, d the time of emission B minus A, and c the speed of sound. Write g for the **upper** bound on the signed difference of arrival times B minus A at X. Allow two pick errors, and any extra delay of the proposed first pulse that could make this difference too short. The zero of the clock cancels. The timebase rate, path and association errors still matter. A later recorded copy of the second pulse gives a weaker upper bound. A late copy of the first demands a separate allowance.

Let l be arrival at the putative listener relative to its B emission. Assume a possible ear offset e and displacement bounded by v times the absolute elapsed time, with 0 ≤ v ≤ c. For any h ≥ 0, hearing by l ≤ h requires

    c d + q − p ≤ c g
    s ≤ c(d + l) + e + v |l|
    s + q − p ≤ c(g + h) + e + v h.

For l ≤ 0, (c−v)l ≤ 0. For 0 ≤ l ≤ h, (c+v)l ≤ (c+v)h. The body allowance appears once. This is not a model of reaction time. To exclude coincidence at both animals, run the inequality with both signs of the measured gap and the corresponding listener ranges. A signed gap already below the timing-only budget in one direction does not settle the other.

## Remove the range of A

At X the two rays form an angle θ. By projection, or by subtracting squares in the cosine law,

    s² − (p − q cos θ)² = q²(1 − cos² θ) ≥ 0.
    s + q − p ≥ (1 − cos θ)q ≥ k q.

Use k ≥ 0 from a lower angle bound. The two local ceilings on q must sum to at least the known station separation D. In the angle-only test let K₁,K₂ be the two k values and U₁,U₂ the upper time budgets in metres. The condition

    D K₁ K₂ ≤ U₁ K₂ + U₂ K₁

avoids division by zero. Negative budgets are tested separately. A zero k is uninformative.

## The extra information in the direction to the other array

At each receiver form the angle to B relative to the inward baseline, α at X and β at Y. The triangle XYB gives q sin(α+β) = D sin β. Let L be a lower bound on sin β and H an upper bound on sin(α+β), over the indicated angle intervals. Then q H ≥ Dmin L, even for a collinear limit. H=0 gives no numerical division. Reject only on a strict inequality

    k Dmin L > H [c(g + h) + e + v h].

Station-specific clock offsets do not enter. The direction to the other receiver is an additional measured input. We estimate it from other dates and state a tolerance, not a survey or a confidence interval. If the nominal angles are impossible in a triangle we abstain. A second requirement is an explicit compatible geometry. A numerical search that fails is not a certificate of impossibility.

In [verify.py](verify.py) rounded input angle intervals extend outwards by at least 0.001°. With fractional arithmetic the sine bounds use Machin’s identity and alternating polynomials on 0–90°. The time budget takes the more permissive speed endpoint for each sign. At h=15 ms the minimum across directions of the larger station slack in metres is a positive reserve M. Since the budget can grow at most 1,570 m/s, 15 + 1000 M/1570 ms is a conservative lower bound for **both** arrivals. A displayed bound uses the smaller of the two remeasurements, rounded down. This arithmetic starts after estimating directions from floating-point data. It cannot certify physical angular accuracy.

## Why two intervals and two angles can be insufficient

Fix station separation at 281 m and speed at 1,500 m/s. Given the two signed gaps Gᵢ and local angles θᵢ, choose a candidate s and d. At each array we must have

    pᵢ − qᵢ = c(d − Gᵢ) = aᵢ
    pᵢ qᵢ = (s² − aᵢ²)/(2(1 − cos θᵢ)).

Hence pᵢ+qᵢ is the positive square root of aᵢ²+4pᵢqᵢ. In coordinates along AB the array is at axial distance (s²+pᵢ²−qᵢ²)/(2s) from A and transverse radius pᵢqᵢ sin θᵢ/s. Rotate the second array around AB until the station spacing matches. Keep only numerical examples that reproduce the original measurements. [twins.py](twins.py) searches, [distance.py](distance.py) challenges short and long ranges, and [verify.py](verify.py) measures the constructed points again. Each pair has its own model. The four scalar summaries are the observations preserved. These examples do not fix the vertical, baseline heading, the unobserved clock offset, pulse shape, or the locations from other episodes.

## Extension to horizontal layers

This is a post-score development of [T-4400, section 3](https://github.com/astandrik/whales2human/blob/41f80edb3670dda03b3fe97bd3f2598d5bb10b9f/experiments/before-reply/proof.md). Let u=1450, w=1550 and m=u/w. Speeds are in m/s. The medium is isotropic and static, with c depending only on depth and u ≤ c ≤ w. Assume the straight chords and deformed paths below stay in water. There are no obstacles, currents or horizontal gradients. Let T be fastest travel time. As above, reaching B by h requires

    U + m b − a ≤ u(g+h) + e + v h,

where U=uT(A,B), b is the slant distance BX and a=uT(A,X). This follows by adding a straight segment from the actual hearing point to B and using T(B,X) ≥ b/w. If l ≤ 0 the extra time cannot exceed e/u after cancellation, since v ≤ u.

Write x,R for the horizontal ranges AX,BX and φ for the difference in horizontal bearings. For a regular direct ray with no horizontal reversal, Snell's invariant cos(elevation)/c gives chord length divided by horizontal range at most C = 1/[m cos(maximum absolute elevation at the receiver)]. Thus a ≤ C_A x and R ≤ b ≤ C_B R. Turning in depth does not invalidate the slope bound. The angular heading test is now horizontal. We use a separate lower bound on horizontal station separation. With observed elevations ≤30°, a 5° directional cap fits inside 6° in azimuth since sin(6°)cos(30°) ≥ sin(5°). Likewise for 10° and 12°.

**Use exactly R for the new horizontal endpoint.** Put X′ at B's depth, on the azimuth of A at horizontal distance R from X. The horizontal distance L from A to B satisfies

    L² − (x−R)² = 2(1−cos φ)xR ≥ 2 k xR.

Rotate and shrink the horizontal part of any A-to-B path about A by factor λ = |x−R|/L, keeping each depth. The result ends at X′. For L=0 take λ=0. Along a path with horizontal and vertical elements df and dz, write its time element as the norm of the two-vector

    ( √(λ²df²+dz²)/c(z),  √(1−λ²) |df|/c(z) ).

The norm of its integral is at most the time along the original path. The first coordinate integrates to at least T(A,X′) ≥ max(0,(a−b)/u), since X′ is b away from X. The second integrates to at least √(1−λ²)L/w. Take the infimum over the original paths. It follows that

    U² ≥ max(0,a−b)² + 2 m² k x R.

Set G=min(1,m² k/C_A) and t=G R. Then 0 ≤ t ≤ b and U² ≥ max(0,a−b)²+2ta. If a ≥ b, the right side exceeds or equals (a−b+t)² because 2bt ≥ t². When a < b and a−b+t is positive, it is bounded by both a and t, so its square is at most at. A nonpositive target holds automatically. Hence

    U + m b − a ≥ [G − (1−m) C_B] R.

A negative coefficient contributes no positive range bound. The travel-time triangle alone still gives the zero bound for fastest direct arrivals. As before, substitute the two-bearing lower bound for R, and check both directions. [layers.py](layers.py) uses conservative rational trigonometric bounds. The loss of a perpendicular component, unknown first paths and calibration tolerances are physical limits. The homogeneous examples count only as admissible profiles, not evidence for that profile.

## Verification boundary

[TwinArrival.lean](TwinArrival.lean) proves projection, the motion budget, the two-station combination, the sine-rule implication and the strict deadline implication over a linearly ordered field. [LayerArrival.lean](LayerArrival.lean) verifies the shortening inequality and the algebraic elimination after contraction. Analytic propagation, trigonometric interval generation, sound associations, timing limits and array calibration are external inputs. No theorem equates an array direction with a named animal. [CheckTwin.lean](CheckTwin.lean) and [CheckLayers.lean](CheckLayers.lean) bind all eight signatures and check their axiom reports.
