# Can even four ideal ray arrival times distinguish two emissions from an echo?

Extension after the shared-plane construction. Timing alone already allows two positions to make the same eight *selected* arrivals per receiver. Now try to change the **number of emissions**. We saw the direct and surface times of the contested start. No unmarked pulse observed. The following is an identifiability test on a specific compatible geometry, not an assertion that unmarked peaks occur in any recording.

Compare the first **two distinct modeled ray arrival times** on each tag. In one explanation a source emits once, and both instruments resolve the direct path and a flat-surface reflection. In the other, two underwater points emit once each. Keep the two original direct arrivals. A second emission travels directly to both instruments at the times of the two reflections. Other paths may be absent from the observations. The latter world need not lack physical reflections. We allow coincident and unselected returns. If the second A arrival is assigned to the added direct ray, the start pair links different emissions. Waveforms and the number of observable local maxima can differ.

1. For the start, fix a second emission 6 ms later. Put its source on the intersection of two range spheres about the two receivers at their respective reflected arrivals. Choose the side opposite the initial source. Certify the strict intersection and the depth. The secondary source could remain at rest. The 2186.1 association would link two different emissions here.
2. Repeat this challenge for all eight local positions. Try to make **one continuous moving second source** fit all eight extra arrivals rather than requiring eight unconnected points. Allow an unknown delay for each event. Use a fixed transverse coordinate and depth, solve for x and emission time, test continuous speeds, accelerations and separation of the two sources. If no such smooth construction is found, the single-event test still stands. Account for all 230 original pairs in their earlier roles outside the eight positions. Ensure no additional source time coincides with any original emission.
3. Distinguish exact equal arrival times from equality merely up to mark error. Enclose real roots rigorously. Report any artificial synchrony of the second source. Do not equate ideal equal times with equal pressure, biological plausibility, or actual two-agent replies. Give an observation on a third channel that would separate these two specific explanations if possible.
## Two points can reproduce eight pairs of ideal times on both tags

See the [verified times](doublets.txt) and [rational check](doublets.py). The positions, motion, emissions and two flat-surface paths are constructed. Only **one selected time** per position is in each original row. Both complete two-path arrival schedules here are hypothetical. We have no measurement of a second peak at all these positions.

Let A and B be at their respective **surface arrival** positions when a click from $S$ reaches them by reflection. Call the arrivals $a,b$. Each is the unique root for its image path. Bisection brackets the roots within one picosecond and the speed bound expands the computed receiver positions over each bracket.

For the first start alone a second emission at $e+6$ ms would need two direct ranges $r=c(a-e-0.006)$, $s=c(b-e-0.006)$. With these receiver positions and separation $D$ the verifier checks $|r-s|<D<r+s$ and $|r^2-s^2|<D^2$. The sphere intersection has its centre strictly between the two receiver positions. Its radius exceeds 6 m, since even the smaller squared range exceeds $D^2+36$. Select the point on the intersection circle in the negative y direction from its centre. Both receivers lie in the same vertical plane, so this point is underwater.

### One smooth second path

For the repeated test, choose $Q(x)=(x,-6,2)$ m, giving it a constant depth and transverse coordinate. Solve

$$|Q(x)-A|-|Q(x)-B|=c(a-b).$$

Between the two receiver x coordinates the left side increases strictly. At each event two rational endpoints 0.2 µm apart straddle the right side, accounting for the full receiver and time boxes. Define the actual x by that unique root. Then $e'=a-|Q(x)-A|/c$ makes **both** arrival times identical to those of the first surface echo. Only its enclosure uses rounding. The second emission lags the first by 5.069–5.271 ms. All eight fall strictly between distinct emissions on the full schedule. There are now 238 emissions in the competing world. The transverse separation of the two sources during this episode is at least 238/29 m.

Use the natural cubic interpolating the eight unknown exact points $(e'_i,x_i)$. Between consecutive knots let $h_i$ be the time difference and $s_i$ the slope. The unknown knot accelerations $m_i$ have endpoints zero and satisfy the standard continuity equations

$$h_{i-1}m_{i-1}+2(h_{i-1}+h_i)m_i+h_i m_{i+1}=6(s_i-s_{i-1}).$$

For the rational proposals in the code, bound the absolute residual in each row over every combination of interval endpoints for lengths and slopes. At the row with the largest absolute acceleration error, strict diagonal dominance bounds that error by the residual bound divided by $h_{i-1}+h_i$. Use the maximum of these ratios. Acceleration varies linearly over each interval, so its absolute maximum is at a knot. With acceleration bounded by $K$, the instantaneous velocity differs from the interval mean by at most $Kh_i/2$, by averaging the Lipschitz bound over the interval. Extend the first and last velocities constantly outside the eight knots. This is a continuous-acceleration trajectory with speed below 0.555 m/s and acceleration below 1.386 m/s². No constraint attaches this second source to another actual animal.

### What the third receiver would see

At the hypothetical fixed point (0,−6,8) m, the extra direct ray comes **between** the first direct ray and the surface ray, at least 2.893987 ms before the latter. Moving the receiver by 0.5 m changes any difference by at most $1/c$ seconds. The order persists with at least 2.227320 ms lead in that ball. This distinguishes the **specific** second trajectory above. The [array extension](separation-array.md) examines other possible second locations.

The eight 20 ms windows are disjoint. Both direct rays and both single surface paths have arrived before each cutoff, including throughout the third receiver ball. All other primary emissions are more than 100 ms outside this local interval. Every receiver coordinate stays below 25 m in absolute value, and the 230 primary emissions occur either within 3.2 m of A or between the two arrival positions. Hence those direct and single surface paths are shorter than 100 m and cannot enter the local episode from outside. This argument concerns just the listed sources and paths.

With the second emitter present, its direct contribution and the reflection of the first coincide on A and B. An additional later reflection of the second, a polarity or amplitude change, or cancellation could expose this construction in a waveform. We claim equality only of the first two distinct **ray arrival times**. A third peak was not fitted. No noise process, bandwidth, propagation loss, receiver directivity, or biological coordination model has been inferred.
