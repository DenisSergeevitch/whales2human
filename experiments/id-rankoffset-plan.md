# Does a two-group fit improve continuous pulse predictions on transfer dates?

Exploratory follow-up by @alitsvin with Codex. The [sw090 comparison](id-rankmin.md)
beats a median offset in only one direction in the second bout. Raw
catalogue size and [#3327](../theories/current/pulse-anchor.md) are
known. Here assess masked pulse medians on the other dates only.
A low rate of rank disagreement could coexist with large pulse
errors. No new scores viewed.

Use the [transfer plan](id-ranktransfer-plan.md) unchanged, including
the two-tag recording/bout groups, label order, unique links, 1 ms
timing and collision masks, three valid measurements on each side
and full one/two/three-group forward fit eligibility. Retain every
group including those without scores. For each eligible completed
series use training series ending strictly before it starts on both
recorders, within group only. Use both directions separately.

Follow [#3321](paired-profiles/models.py). Sort by predictor median.
Split only at unequal adjacent values leaving at least three per
side. Minimize summed absolute deviation to predictor group medians,
earliest cut wins ties. Choose nearest predictor center, lower on
ties, and predict the paired training target median in that group.
Compare current predictor plus the median of earlier target minus
predictor differences. Use the same training rows for both. Measure
absolute errors in 1/120 ms ticks.

Compare all eligible and, separately, both ranks stable to every
zero, one or two deletions under the [fixed rule](id-rankhold-plan.md).
Stability affects scoring slots only. It needs both current medians,
so the stable comparison is retrospective. Pool by series within
each date and show group counts, means, paired wins/ties/losses and
fixed-score omissions of each contributing group, within date and
overall. Leave zero-support scores blank. Require ≥10 scored series
on each of ≥2 dates per panel and lower two-group MAE in both
directions on each qualifying date, including each supported group
omission there. Otherwise report failure or shortfall. No tuning
or inference about callers or listener behavior.
