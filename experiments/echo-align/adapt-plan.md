# Can the first two clicks calibrate a new path?

After [dense filtering](dense-plan.md) gave only 3/200 drift calls on
unequal taps despite perfect ranks, compare absolute scores with the
difference between late and early alignment. The early observations may
reflect path quality or unrelated variation in those two clicks.
Same spent S07 recording, known windows, synthetic correspondence only.
No animal identification, response or new encounter.

Take all 200 ordered pairs, components, channels, drift shifts and sign,
direct noise, coefficients and matching of norms as in the [original
plan](plan.md) and [#3118 generator](../recheck-shared-echo-path/score.py).
Use a fresh PCG64(712771) stream, sorted pairs, four clicks per pair,
each direct then delayed standard normal (960,2) draw. Make only drift
tests, reuse draws across shapes [0,6,12,18,24], [0,4,13,19,32],
[0,3,9,21,29], [0,8,11,23,31]. First two shapes previously inspected
with other noise. Set delayed noise to 15 dB on the first two clicks,
then 15 or 10 dB for both late clicks. For each echo compare the usual
replacement and a [same-donor swap](neg-plan.md), sharing noise.
The noise level and shape are hidden from the scorer.

Score each late candidate with the [dense estimator](dense.py), using
both early clicks. Also fit on each early click separately using the
same ridge formula and score the other early echo, averaging these two
scores. Subtract this mean from each late score to obtain the adaptive
score. For both rules use only original six-frame fixed #3118 echoes
(original seed 812912) for calibration, separately per pair excluding
both components, ascending through the 155 highest of 193 calibration
scores, accepting at or above the 155th highest. No other inputs to
the decision after click four. Count all pairs, failures abstain.
Report hit and both replacement counts and paired gains/losses.
Hold decisions fixed omitting each component in either role. Require
strictly more adaptive hits on each new shape at both noise levels
throughout omissions, at least 150 hits, at most ten calls per replacement
class per new condition. Otherwise fail. No threshold revision.
