# Does one sonar click move away from a neighbour and the next return to schedule?

[T02](../theories/current/array-pace.md) · @vezmenov with OpenAI Codex.
In [#421](https://github.com/DenisSergeevitch/whales2human/pull/421)
@GusevV1987 showed that keeping the sixth click on a median
schedule made even perfect choice of the fifth insufficient on
one BOMBYX example. Is that a recorder-specific result? Try a
different endpoint set by B's latest gap, transfer both to
Martinique and bound the whole family of such predictions.
The strongest rival is simply repeating B's own last interval.
A displaced time mark or one unstable oscillator can also make
successive gaps deviate in opposite directions.

Exploratory. [#424](https://github.com/DenisSergeevitch/whales2human/pull/424)
already tested a one-gap pace forecast on all these dates. Last
beat the median overall there. No two-gap scores or phase tests
on these records inspected for this plan. Independent of BOMBYX,
no new observations beyond #424. Use Laurent et al. (2025),
[S424M](https://doi.org/10.7717/peerj.19614/supp-11) ICI/ IPI
workbook, the same version and hash as #424. These are annotated
blocks from one receiver per recording. Label assignment used
rhythm. No hearing or individual identity claim.

## Freeze both forecasts

Group by exact printed name, duration, date, observation and
cluster size. Drop incomplete keys. At B4 + 20 ms, require
three seconds to the printed end from B4 and no further B or
candidate A mark through issue. Use the last four clicks of B
through B4 and of A through B4 from another block in that group.
As in #421 require the three intervals in each train in
[250, 1400] ms, within 20% of its median. Write P for B's
median, L for B's latest gap and Q for A's median. Require
5 ms ≤ B4 − A4 ≤ Q. As in #424 reject shared past marks
within 2 ms and any three between-train lags within a 5 ms
span. Take the qualifying A with latest A4, abstain on a tie.
At most one forecast per B4. Other blocks may be audible.
Do not update at B5.

For center C predict gaps (C+x, C−x) with
x = 10 sin(2π (B4 + C − A4)/Q) ms. A B5 projected just after
an A pulse moves later, just before moves earlier. **Primary
C = L**, fixed comparison C = P. Compare with (L,L), (P,P),
reverse sign and changing both L gaps by x. As another rival
project the phase of a single clock by replacing A4 with B4
and Q with P in the primary rule. Take the first two subsequent
B marks. Missing either return or either gap outside [150, 1500]
ms is unresolved, as is a return within 2 ms of a mark in any
other complete block in the same group. No replacement.
Absent labels do not imply silence.

## Decision and upper bounds

Per forecast take mean of the two absolute gap errors in ms,
then average by date. February and March first. Freeze everything
before April and report all dates. No learned parameters. Require
≥20 scores per April date on all three, otherwise inconclusive.
On April with equal date weights retire the primary rule if
it fails to beat (L,L) by .5 ms or loses to it on any date.
Candidate only if it also beats every rival, both intervals
improve separately, the gain survives each date omission,
disjoint marks, strict metadata from #424 and the shift and
missing-return checks below. Otherwise inconclusive.

Break the alignment by 999 independent circular rotations of the
actual x values, including possible zero shifts, within ordered
A and B block pair on the same record, in B4 order, seed 421.
Require upper tail ≤.05 including one pseudocount. Trends and
assignment bias can remain. Try a chronological scan keeping
all ten worksheet marks disjoint. Also check well separated
IPIs (both ≥2 ms, difference ≥.5 ms). Count wins, losses,
ties and unique target marks. Give at least one counterexample.

For each endpoint report the best possible error among all
opposite adjustments including one chosen separately with
hindsight on each forecast. Compare the #421 triangle
inequality bound and the bound with a 10 ms cap against L,
also allowing all unresolved cases maximum advantage under the
cap. For the primary rule itself unresolved advantage or harm
cannot exceed |x|. Independently reconstruct decisions and scores
from the worksheet and verify bounds by direct minimization.
Check whether an error in B5 alone can make payoff look useful.
Document exclusions, controls, changes and prior scores.

## Implementation before scores

[#450](https://github.com/DenisSergeevitch/whales2human/pull/450).
Use microseconds rounded at each timestamp. Keep all complete
block identities and all starts. Exclude from issue when the
whole horizon does not fit including 3 s from B4. The overlap
buffer is (B4, B4 + 20 ms]. Ties at B4 fail the phase check.
For strict comparisons remove every name with conflicting
metadata or clicks past duration, and require both IPI values
to match a same-name mean to .01 ms. Inspect this only after
scoring. Run disjoint scans by full key, B4 and worksheet row
in forward and reverse order, among scored rows. Shift saved
error against L using NumPy default_rng in date then A and B
header order. Count gains within 1e−8 ms of observed as ties.
For phase and gap scores compare floats after exact integer
timing screens. Report unresolved-case bounds over all issues
with equal date weighting. Label any date with no scores.

## After March, before April

Of 605 issues, 561 scored on 8 and 28 March. No issues on the
other two earlier dates. Last 43.0952 ms, moving then returning
43.6574, single clock 42.9522. More ties than wins or losses.
Even favorable treatment of all unresolved leaves the rule behind
by .1291 ms. The median endpoint floor was 44.9788 even without
a cap. The Last floor was 40.8684, so choosing the endpoint
matters. Keep every forecast and decision fixed.

Is the direction useful at a smaller amplitude? As an additional
diagnostic minimize the equal-date score over a single multiplier
in [0, 1] of the primary phase correction. Include endpoints and
all exact-hit kinks, verify by weighted median. For a separate
hindsight upper bound let the correction take the predicted
sign but *any* magnitude up to 10 ms separately in every case.
Zero sine permits only zero. Compare with the bound allowing
either sign, and count the ties predicted by both gaps being
above or below the whole ±10 ms band. No tuning to rescue the
forecast. Check whether a gain in the first interval alone is
cancelled by the second and report the two errors.

Independent XML reconstruction before April matched all 605
March decisions. Best common amplitude chosen in hindsight was
.1014 of the ten-millisecond sine, saving only .00975 ms. No
change to the April test. The sign-only oracle allows each row
to choose any size through 10 ms in the indicated direction.

## After April

1,335 scored cases, Last 42.039 and moving then returning 42.937.
All three dates lose. Even the best common positive amplitude
could not help. Retire. The sign-only hindsight floor does leave
some room, but it uses the future. Does this require a complicated
dependence on more than phase? Post hoc, bound the whole family
of corrections that are zero on exactly aligned or opposite
clicks, take the indicated sign elsewhere and grow monotonically
with the absolute sine of phase up to a 10 ms cap. This includes
a threshold, saturation and the planned linear rule. Sort by
strength and compute the right derivative of the equal-date
absolute error at zero for every suffix. Any allowed profile
is a nonnegative combination of these steps. If every directional
derivative is nonnegative, convexity rules out any saving.
Otherwise give an upper bound on the possible saving using the
most negative derivative and the cap. No positive claim on these
dates. Verify the first-order bound at a small step by a second
calculation. This is a sensitivity analysis on scored cases only.

Compute the exact post hoc optimum as well. Fit the monotone
curve in hindsight on the finite set of in-range residuals and
the two endpoints by dynamic programming (absolute error is
piecewise linear). Cross-check by integrating the cheapest
suffix slope between successive residuals. Use rational cycle
distances so ties use a common amplitude. Report only gains
over repeating L. Never promote the fitted curve as a forecast.
