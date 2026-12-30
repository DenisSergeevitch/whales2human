# What the tilt timing checks guarantee

[Study](../theories/failed/tilt-warning.md) · [Initial plan](tilt-warning-plan.md) · [Alert replay](tilt_warning.py) · [Crossing replay](tilt_crossing.py)

These are retrospective sensitivity checks conditional on the published signals and the numerical choices in the replay. They give no error guarantee for sensor filters, calibration, wear, drift outside the proposed intervals or extrapolation to new animals.

## Comparing all common odds increases

The original forecast gives probability r = (h+1)/52 with h events among 50 neighbors. Each direction has weight 1/12, each of its n rows weight 1/(12n). On multiplying the alarm odds by 1+u, the probability increases by

    v = r(1−r)u / (1+ru).

The gain in Brier loss is 2(y−r)v−v² for the observed bit y. Multiply the weighted sum by the product of (1+ru)² over distinct alarm risks. The resulting polynomial has zero constant and ten strictly negative coefficients. Thus **every u>0 loses** on this particular nominal forecast. The arithmetic uses exact vote counts after nearest neighbors have been selected. In neighbor selection we standardize using training variation and take the closest 50, blocking 14 seconds either side of each pick within its date. Each pair that day shares at least one tag with any other pair. Even with six directions a pick can block at most 29×6 rows. Check the training size exceeds 49×29×6. Untouched rows with zero score change still count in the denominator.

After the planned test failed we used the pooled training event rate π and reference probability r₀=(1+50π)/52 to recalibrate. Multiply the original odds on every row by odds(π)/odds(r₀). This maps the average vote count to π. It need not make average predicted risk equal π.

Now compare the older and fresh alarms on a common shifted clock. Move the later-letter tag one second earlier, then rebuild all eligible times and training histories. For each distinct odds x let Hₓ be the total signed weight on event rows and Mₓ on misses. The sign multiplier is the older alarm indicator minus the fresh one. Starting at any common odds scale a>0, apply the same multiplier c>1 on alarm rows. The older gain minus the fresh gain is twice the integral from a to ac of

    Σₓ (x Hₓ − s x² Mₓ)/(1+sx)³.

This follows by differentiating the loss reduction with probability sx/(1+sx). Clear the positive denominators. In order of relative drift −10, 0 and +10 parts per million, all coefficients are positive, 14, 17 and 17 on the original odds and 53, 56 and 53 after recalibration. The integral is positive in all six cases. Only one allowed offset is needed to defeat a claim of superiority throughout the clock range. This test permits both forecasts to lose.

## From 45 settings to continuous clock errors

Following [#1546](../theories/current/after-tagging.md), find maximal intervals at or below 10 m in the water column (depth ≥10 m). Require their first sample after 60 file seconds and maximum depth ≥200 m. Use all eight tag pairings from those 13 tags. Count the earlier tag's departure after the later tag begins, with a matching departure within 60 s. Of 21 departures in the first three hours and 37 subsequently, six in each period qualify. The newer release cutoffs leave these twelve matches unchanged. Condition on this roster throughout.

At each tag let C be its crossing time and use the 30 whole-second cutoffs C−30 < t ≤ C. Find the first consecutive pair of angle drops reaching the threshold, with each drop measured against the median of t−12 through t−4. Charge the first second, or require confirmation by charging the next second too. Give the crossing explanation every missing pair, a high first cutoff, missing history or a tie with the earliest crossing. Both tags can tilt at the same time and still precede both crossings.

The planned grid used 5 relative offsets, 3 drift choices and 3 angles. After scoring, we allowed **any grid phase** and all offsets in the stated intervals. Every contributing file has 10 Hz samples and continuous history over the relevant window. Use the actual 12.5 Hz for 133b in the alert analysis. It contributes no joint deep departures.

In microseconds let the corrected sample interval be p in [99999,100001] on the moving clock and 100000 on the other. The last grid cutoff at or before crossing is f microseconds before the crossing sample, with 0≤f<10⁶. Each earlier boundary j=0,…,42 is

    floor((f + j×10⁶)/p)

samples back from that sample, for a left-inclusive and right-exclusive interval. Assignments change only at f = mp − j×10⁶. For p=100000 these lines group at multiples of 100000. Each moves by at most 431 microseconds at either extreme. Distinct groups cannot change order, and lines inside a group have fixed order for either sign of the drift. Include the phase endpoints as well. Hence enumerating p at both extremes and the center covers every assignment. For each assignment lower-bound f by the smaller of its left edge at the chosen extreme and the limiting left edge at zero drift. This gives ten patterns on the first clock and 851 on the second.

If any first cutoff is already high at 15° or a pair is missing at 25°, leave that episode unresolved. Otherwise the latest first qualifying cutoff occurs at 25° for any threshold from 15° through 25°. Subtract the lower bound on f from that cutoff relative to the final grid boundary. Maximize over assignments to bound each tilt relative to its crossing by U and V. If g is nominal second minus first crossing time, let d be the offset allowance plus 10⁻⁵ times the absolute separation of the second crossing from the overlap midpoint. A lower bound in seconds on the first crossing minus the later tilt is

    min(−U, −V, g−d−U, −g−d−V).

Subtract one second to require confirmation. Under ±1 s, eight pairs have a positive bound even with confirmation, at least .41196 s. Under ±3 s, six pass at the first qualifying cutoff and four at confirmation. Their smallest bounds are .33970 and .60083 s. Subtracting another 100 ms for a pressure sample preserves the counts. These numbers concern the recorded pitch signal. A previous brief dip can pass this definition.

To show the guarantees cannot be enlarged, choose 25° throughout. The nominal clock leaves eight pairs. For ±3 s shift 061c by −3 s and 091b by +3 s. This leaves six for the first cutoff. Also give 091b −10 ppm to leave four at confirmation. Each example uses one clock per tag throughout.
