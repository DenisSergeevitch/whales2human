# Which dates change assignments under correct histories?

[Plan](id-daypair-plan.md) · [Code](id_daypair.py) · [Paired counts and omissions](id-daypair.csv)

At each [#3496 gate](id-daygate.md), compare updating the assigned
track with [refreshing the true seed](id-daytruth-plan.md) after every
decision. A hit requires the correct assigned seed. A false issue is
any assignment on a mark outside the two initial seeds. Each change
compares the same target. Replacing one incorrect assignment by
another on an outside mark leaves the false count unchanged.

**The joint prediction fails.** On original dates, each gate removes
its only false issue on a single date (29 November 2018 at .95,
3 May 2020 with calibration). Omitting that date removes the benefit.
On repeat dates, false issues decrease but hits decline at both gates.

| Panel and gate | Hits gained / lost | Net hits after omitting one date | False issues own → correct / unseeded |
|---|---:|---:|---:|
| Original .95 | 243 / 167 | +46 to +94 | 1 → 0 / 207 |
| Original calibrated | 302 / 191 | +68 to +143 | 1 → 0 / 207 |
| Repeat .95 | 385 / 542 | −162 to −67 | 7 → 2 / 137 |
| Repeat calibrated | 346 / 429 | −88 to −18 | 3 → 1 / 137 |
| Retained original .95 | 230 / 161 | +39 to +87 | 1 → 0 / 182 |
| Retained original calibrated | 297 / 187 | +67 to +142 | 1 → 0 / 182 |
| Retained repeat .95 | 237 / 329 | −97 to −2 | 7 → 2 / 136 |
| Retained repeat calibrated | 191 / 254 | −68 to +2 | 3 → 1 / 136 |

The [#3168 exclusions](id-bandcopy-adeondays.md) remove 17 April 2019
and 28 October 2019 from evaluation only. On the three remaining
repeat dates, 17 May 2019 contributes 68% and 60% of changed hit
outcomes respectively but **zero unseeded targets**. Dropping it
leaves 332 blocks and net changes of −2 and +2 hits. All repeat false
issues removed come from 26 January and 6 July 2020 (three and two at
.95, one each under calibration). No new false issues appear.
All dates contribute changes in hits. In the retained original panel
no single date contributes more than 18% at either gate.

After [paired replay](id_daytruth.py), run
`python3 -IB experiments/id_daypair.py ../inputs`. All 60 original
[summary rows](id-daygate-summary.csv) matched. First decisions and
perfect-block membership agree across histories. In the CSV, flip
shares divide gross changes by the gate and panel total under that
screen, with a blank for zero denominator. A separate identical-history
check returned zero changes. The fitted models and thresholds still use
their original training dates. Correct histories require offline labels,
and these reused tracks cannot establish caller identity or causality.
