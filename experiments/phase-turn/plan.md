# T-1374 · Can a feasible grid phase reverse the Pacific lag contrast?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory measurement audit

[@boris-timofeenko's T-1374](../../theories/current/inner-clock.md)
reports greater correlation for adjacent gaps than for gaps five apart.
On the **same** 1,629 long even calls on 32 spent dates,
[@SeiOkami's #2314](../inner-clock/quantization-results.md) found
+.03400264 and a bound crossing zero, with no reversal in 150 random
phase trials. The secondary lag 1 minus lag 2 was +.00231736.
These numbers and the [timing error guide](../../theories/current/timing-error-guide.md)
are known. A *realizable* nonpositive result, or a lower bound above
zero over all feasible assignments, would resolve what the earlier
independent-gap box left open. No new data, fit, holdout, speaker,
recipient, future behavior, clock inference or progress claim.

## Recreate the exact panel

Use Hersh, Gero, Rendell, Cantor, Weilgart and colleagues' public
[S02 Pacific v2](../../SOURCES.md#s02-pacific-codas) from
[OSF](https://osf.io/download/9hwmj/?version=2), SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Credit the original field and archive teams. No separate data license
is apparent. Do not publish input rows, phases by call or locations.

Follow [#2314](../inner-clock/quantization-plan.md) including its
decimal correction. Keep date strings of length ten, 5–10 clicks,
positive finite ICI1 through ICI(nclicks−1). Read coda number as text.
Group by loc, date, clan_name, coda_type and nclicks, keeping blank
labels. Drop calls with any gap more than 50% from its column median
within group. Require eight survivors, all columns varying, at least
seven clicks and largest column mean less than 1.3 times the smallest.
Compute from printed decimals, freeze eligibility before rounding.
Check 75 groups, 1,629 calls, 32 dates and both scores within 1e−7
before testing. Coarse rows in [#3399](../pacific-steps/README.md)
remain. This models an extra operation on published times only.

## Feasibility and decision

Rebuild times from zero and successive gap sums in milliseconds.
For each coda choose **one** phase p in [0,1) and replace each time
t by floor(t+p+0.5). Difference again. Enumerate all distinct
outcomes by evaluating zero and every threshold (0.5−t) modulo one
exactly. Choices are independent *between* codas. This is an adversarial
sensitivity question, not a claim about the historical acquisition clock.

For lag h use mean Pearson correlation across all column pairs h apart
within group. Take lag 1 minus lag 5 (primary), then separately lag 1
minus lag 2. Average groups weighted by number of calls on each date
and dates equally. Show per date and single-date omissions. Keep the
two searches separate. Seek a nonpositive witness per contrast by
coordinate descent in source order within group. Start from all zero
phases and from all phases one half. At most five sweeps each, testing
all row choices, keeping the first in phase order on ties. Use the
smaller attained group value. Recheck the final discrete choices by
integer moments and bounded square roots. This does not guarantee a
global minimum.

Also derive a **lower bound** over all choices. For each pair use
centered stored columns rescaled individually to approximately equal
norm with positive integer factors. For perturbed centered sums of
squares A and B and cross product C, take k = 2C₀/(A₀+B₀) before
rounding. Then

    corr = k + [2C − k(A+B) + k(√A−√B)²] / (2√(AB)).

Expand 2C−k(A+B) about the stored means as a sum of changes per row
plus the mean correction. Bound denominator, mean and norm terms
using the actual possible values in each row. Keep the row choice
shared across **all** pairs by summing their signed contributions
before taking each row minimum. Use conservative outward rational
bounds throughout. If the bound remains loose, report the gap to the
witness. Stop the affected test without a verdict on uncertified
positive variance or if small exhaustive examples violate a bound.

A certified positive lower bound supports sign stability. A verified
nonpositive feasible score disproves it. Otherwise the sign remains
open. No statistical claim about drift or marking quality follows.
Run `python3 -I experiments/phase-turn/analysis.py S02_CSV`. Check the
witness independently by direct centered correlations and threshold
enumeration at interval midpoints. Report implementation refinements.
