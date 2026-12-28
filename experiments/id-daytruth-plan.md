# Does correcting the history remove false issues at both cutoffs?

Exploratory follow-up by @alitsvin with Codex on [#3496](id-daygate.md).
[#1570](id-adeonline.md) compared feedback with true updates for a
different fit. [#1584](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id-many.md#five-step-feedback)
reported aggregate true updates at 0.95 across all list sizes. Its
[ceiling](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id-firstoracle.md)
used perfect scores. The [one-step comparison](id-daycontrol.md) changed
the population. None pairs actual unseeded decisions under both frozen
cutoffs on identical two-seed histories. We know the repeat feedback
rates (7/137 and 3/137). Errors might propagate or newly refreshed
histories might enable additional false assignments.

Keep the [original plan](id-daygate-plan.md), dates, extraction, blocks,
opposite-site Weight fits and both policies. Use every retained block
with exactly two initial seeds (840 original, 1,452 repeat). Both
tracks need two latest marks aged 0.05–2.50 seconds inclusive. Choose
the largest track probability, first seed on ties, subject to at least
0.95 or strictly above the [frozen threshold](id-daygate-calibration.csv)
of 0.8061309124177962 testing SAV and 0.9765498087634704 testing BLE
and repeat. No new calibration.

Compare each own-update trajectory with a second trajectory starting
from the same marks. Both score the current mark before any update.
The first updates only the assigned track. The second updates only
the true seed even after withholding, a mistake or an ineligible
history. Neither adds seeds. Unseeded truth never updates the second
trajectory. All five targets stay in the denominator. Verify agreement
through the first error inclusive and invariance of complete blocks.

On repeat require more unseeded issues removed than introduced and
at most 2% issued on unseeded targets at each cutoff. Report paired
false counts, changed hits, issues, dates, step and single test-date
omissions without refitting. Report no rate for empty support. Keep
block logs local. This is a label-assisted diagnostic on the same
offline directional references, with no deployable method, identity,
causal or listener claim.
