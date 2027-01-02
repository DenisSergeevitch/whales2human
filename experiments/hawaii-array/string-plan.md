# A stronger test that lets the competing source move off the fitted circle

29 December 2026 UTC. [The previous comparison](vertical-plan.md)
gave a 0.237 ms separation at a 15 m offset **only for exact
line-equivalents**, across seven fitted examples. An underwater
competitor at a different distance could match the measured cable
times approximately. Test a separate prospective design with
**no constraint at all from the original cable on the rival**.
No new audio. Pressure on three additional synchronized sensors is
predicted under each of the same seven image-source models.

## Setup

Consider a local vertical string at the horizontal position of a=15 m
on the modeled line at t=9.7 s. Its middle sensor is at that nominal
point, the upper one 20 m vertically above the middle, and the bottom
one b metres below the upper one. Require nominal upper depth in (0,6]
metres for all seven examples. Primary b=75 m, sensitivity b=30,40,
50,60,90,120 m from the top. No choice from these results. The
absolute pose and sound profiles at sea would have to be established
independently. The exercise concerns *one corresponding later
component* per sensor, not the within-microphone gap. Assume all
three times refer to a single wavefront from one point, measured
against a common time base. No condition on the earlier branch,
no distance or depth cap for the direct rival, no prior cable fit,
no angle or azimuth observation.

Truth scenarios are exactly the seven fitted image points. Test
whether a **single direct pulse from any point at or below the
surface**, with arbitrary emission time, could give the same three
measurements in uniform straight-path water with any one c between
1450 and 1550 m/s. Stationary nominal stations with actual positions
at arrival within e=0.10 m Euclidean of their nominal positions.
This includes any motion within the budget. Individual timestamp
errors <=t=0.10 ms after synchronization (including drift), additive
common unknown offset cancels. Allow adversarial errors **both**
when generating observations and when asking if the rival fits.
In a real deployment candidate peaks, clocks, coherence of the
component, depth, cable shape, position and refraction all require
separate validation. No assumption that this vertical line existed.

## Necessary conditions for the direct rival

Let z be nominal top depth, a=20 m, b>a. Write m and n for the
middle minus top and bottom minus top distance differences in
metres at the nominal positions under a direct rival. For either
rival difference convert from the ideal predicted image delay by
first allowing ±(2e/c_image+2t) for observation error, then ±2t for
the rival time error, multiplying by its allowed sound speed, then
allowing ±2e for its receiver positions. Preserve signs and round
interval roots outward. Ignore beneficial correlations.

For source depth Z and range r from the top, squaring gives
`2rm+m² = 2a(z−Z)+a²` and `2rn+n² = 2b(z−Z)+b²`.
Thus `2r(n/b−m/a) = b−a−n²/b+m²/a`. If m lies above zero and
the right side is bounded below by a positive number, the left
factor n/b−m/a must be positive. Its upper bound gives a lower
bound on r, then an upper bound on Z. Use z<=6 m. A strictly
negative upper bound excludes every single homogeneous direct
underwater competitor. If the denominator cannot be positive
the model is already impossible. Report where this sufficient
test does not decide. Classification is conditional on the same
source, component and path being measured in all three places.
An inverted component, two different pulses, refraction or a path
with other reflections need not obey that premise.

Keep the worst bound across all seven predictions for each b.
Sensitivity e=0,.05,.10,.25,.5,1 m and t=.05,.10,.25,.50 ms.
Check the formula also on deterministic underwater direct fixtures,
including an on-axis and a very distant one, and verify that none
are excluded when the assumptions hold. No comparison changes the
original field or lookup decisions.
