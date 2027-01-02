# Which observed arrival carries the conclusion?

Post-result perturbation, 28 December. The selected 226 pairs settle the constant-vector 3.20 m question with its original fixed clocks. A shift of +5 µs for the entire B recorder including pressure, or dropping the 2186/2473 start alone, permits 3.20 m. Review of the unguarded tables after that result showed that on **both** recorders the second and third marks of this link occur extremely close to the first and second marks of 2187/2474. In all four cases the time difference is below 50 µs. The elapsed-from-start join retains the latter two subject to its isolation veto, but loses the former two before that veto. The last two on 2186/2473 have no such visible collision. We saw these times before choosing this test.

## Change the association explicitly

Ask whether keeping a credit for one of the disputed early arrivals imposes a **separate and much larger** physical cost. The previous timing argument in [T-3489](https://github.com/DenisSergeevitch/whales2human/pull/3489) supplies the comparison. No contact with new animals or waveforms. Preserve the earlier results exactly. Each change below is a sensitivity, not a correction of the table.

* List all 12 one-to-one pairs vetoed by the ±1 ms within-view guard. Keep all 226 and restore **one** positive A pair at a time. Use the best necessary three-point lower bound over *all* eligible triples. Allow credited points to move freely between emissions. No pressure, floor or direction constraint in an exclusion. The anchor at the start of 2187 is predicted to exclude even a five-metre source if 2186 is still direct. Calculate the same bound if the nearby entries in the other series supply alternative times on either recorder. This tests a single credited emission represented only once. Never count the overlaps as independently confirmed emissions.
* Check how much extra timing slack or how much of a common positive B clock shift can overturn the exclusion. Prove an interval of exclusions by simultaneous inequalities if possible. With a strict bound, test whether restoring the second instead still permits 5 m. Seek a fixed-vector construction including the two early credits if the contested 2186 start alone is absent. Also try retaining that start and allowing one larger radius. Check the original depth and motion conditions for any positive claim.
* Inspect the two later nonoverlapping same-index arrivals on 2186/2473 outside the elapsed join. They are **uncredited**. Can we add both as free direct pairs to the constructions? Show their lags and why using the start lag as the within-row reference loses them. Do not select among these alternatives using how well a trajectory fits.
* A negative answer under a particular association can disqualify that bundle of assumptions. It cannot say which sensor picked an echo, which observer marked a different pulse, whether there was a missed arrival, or how many animals emitted the sounds. Timing alone need not settle the direction of a conversation.
## Why a restored mark can change the answer

Use physical seconds and metres. Denote by $t$ the nominal time on A, $u$ the nominal B time minus $t$, and $e$ the local error budget. The maximum absolute error on B in physical seconds is $b=q e+s$, with the clock rate $q$ and an optional common physical shift bounded in magnitude by $s$. For each pair let $f=u+b$ and $l=u-b$. At $t$, with $c=1500$ and $V=5$, receiver separation must be at least

$$L=\max(0,c(-f-e)-V(e+|f|),c(l-e)-V(e+|l|)).$$

For a credited point no more than $R$ from A **at emission**, the distance to the arriving A receiver is at most $cR/(c-V)$. At nominal $t$ the separation is at most

$$U=2cR/(c-V)+c(f+e)+V(e+|f|).$$

These follow from the reverse and forward triangle inequalities for the ranges and the motion between arrival and nominal time. In the first lag direction the least restrictive endpoints are A early and B late. Reversing the direction reverses the endpoints. Each sound term has slope $c$ in absolute value while motion terms have slope at most $V$. Evaluate each motion term at the **same endpoint** as the sound term. This slightly tightens the earlier 3.068932 m bound on the ordinary sample.

Write $U=2cR/(c-V)+K$. For every middle mark compare $L$ to the upper bound propagated from each credited mark at speed $2V$, including zero time separation. Also compare to the linearly interpolated bounds from any earlier and later credited marks **plus $2ab$**, where $a,b$ here are the two intervals in seconds from the middle to the ends. Project the vector from A to B onto its direction at the middle. Acceleration there and throughout either interval is bounded below by −4 in that direction. Adding $2t^2$ gives a convex function, hence the chord bound. The code only skips a triple when the smallest K already cannot improve the running maximum. This form follows [T-3489](https://github.com/DenisSergeevitch/whales2human/pull/3489).

## What happened

[All vetoes, clocks and fits](overlaps.txt). The full sample gives a necessary 3.070761 m by this elementary test. Of 12 vetoed pairs, five carry positive A credit. Reinstating only 2187.1/2474.1 (one-based indexes) raises this to **5.355968 m**, using the same fifth mark on 2185 and start on 2186. Reinstating only the second gives 4.196206 m. The other three leave the bound unchanged. Restoring no near-neighbour credit was the original design. The comparison does not imply the veto should be removed.

On the first disputed credit, choosing either of the two nearby entries separately on each side gives four possible timings. All four require at least **5.332835 m**. The exclusion of 5 m survives any common B shift up to ±222 µs at the original errors. Separately it survives local errors up to ±611 µs with no additional shift. Each check uses the full interval of errors. The last whole nanosecond satisfying the strict bound was found by bisection. No claim of feasibility follows from losing that bound.

The two final 2186/2473 positions have A minus B lags of 1.212 and 0.988 ms. Relative to the two annotated starts their local elapsed times differ by 8.810 and 9.035 ms, outside the 1 ms join. Both fit as free arrivals without changing any of the three main 3.202075 or 3.20 m trajectories. Include both late pairs throughout the following comparisons.

| Direct paths | Count | From fixed point | Verified offset |
|---|---:|---:|---:|
| Drop start, restore both neighbouring credits | 229 | 72 | 3.20 m |
| Keep start, restore only second | 229 | 71 | 5.00 m |
| Keep start, restore both | 230 | 72 | 5.55 m |

These examples use the actual 2187/2474 marks. They do not also require simultaneous reuse of the two nearly coincident 2186/2473 positions. That extra condition is tested in the [single-reflection extension](shared-plane.md).
