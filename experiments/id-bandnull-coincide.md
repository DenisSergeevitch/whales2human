# Cross-tag repeats account for 312 of 492 S01 all-date near matches

[The #3183 all-date sensitivity](https://github.com/lebedevilya/whales2human/blob/3d04683ad7536fedb926dcb35b8d81dcb93c047f/theories/current/near-collision-cross-ocean.md) includes both printed date formats. **312 of its 492 BASE hits (63.4%) are direct [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) links to the same event on another tag**, representing 312 linked events. With one row per listed event the excess drops from +1.743 to +0.530 percentage points. The slash-only primary comparison is much less affected, +0.511 to +0.485 pp. This qualification concerns Dominica. It does not reassess other basins or establish the mechanism of the residual.

## Holding the comparisons fixed

| BASE all dates | Hits / eligible pairs | Exact expected hits | Excess pp |
|---|---:|---:|---:|
| Original |492 / 22,150|105.863|1.743|
| Remove same-event comparisons only |180 / 21,775|100.722|0.364|
| Surviving comparisons, original vector pool |143 / 17,112|73.054|0.409|
| Same surviving comparisons, one row per event |143 / 17,112|52.268|0.530|

Of 448 published links, 375 pass the BASE pair restrictions, including 63 outside the 2 ms limit. The #3074 removal rule drops 445 distinct lines, 440 otherwise admissible. Beyond direct comparisons it removes 4,661 pairs involving a discarded endpoint (37 hits) and two pairs losing panel support (zero hits). The final two rows above use exactly the same observed pairs. The change in their expected count comes from changing the pool of eligible vectors. On the rebuilt panel, the observed rate is 0.836% versus 0.305% expected.

| Additional conditioning | Original hits / pairs | Linked hits | Rebuilt hits / pairs | Original → rebuilt excess pp |
|---|---:|---:|---:|---:|
| Unit |262 / 18,052|87|140 / 15,079|0.526 → 0.306|
| Unit and IDN |122 / 9,574|5|107 / 8,390|0.390 → 0.383|

## Which days and labels contribute?

| Date | BASE hits | Linked hits | Rebuilt hits | Rebuilt expected |
|---|---:|---:|---:|---:|
| 2014-04-29 |73|73|0|0.120|
| 2015-03-19 |11|11|0|0.099|
| 2015-03-31 |168|164|1|0.863|
| 2015-04-01 |110|58|18|4.990|
| 2016-05-12 |9|6|3|1.041|

These are all dates with linked BASE hits. Across all dates, different nonzero IDNs account for 58 hits, **50 linked to the same event**. The mixed zero/nonzero subset has 162 linked hits out of 195. Both zero gives 100/193 and equal nonzero gives 0/46. Zero means unassigned. Different labels on linked records cannot identify the emitter.

Independently rebuilding BASE on nonzero IDNs gives +1.862 → +0.888 pp, or +1.867 → +0.895 using only single four-digit codes other than 0000 and 9999. Zero-only gives +1.192 → +0.547 pp. These restricted panels have their own support. Within Unit and nonzero IDN the corresponding excess is +0.668 → +0.609 pp.

## Method and limits

[Plan](id-bandnull-coincide-plan.md) · [Code](id-bandnull-coincide.py) · [Summary](id-bandnull-coincide-summary.csv) · [Dates and IDN](id-bandnull-coincide-days.csv) · [Pair accounting](id-bandnull-coincide-losses.csv).

Use #3183's clan, coda type, count and summed-gap 10 ms half-up bin, then optional Unit and IDN. Require 3–10 clicks, gaps of at least 15 ms, two dates and a repeated date within panel. All corresponding intervals must differ by at most 2 ms. Use original line numbers including the header. Check dates after normalizing separators. Drop the click_twice line when indicated, otherwise the later line, before applying admission rules. There are no partial links in this ledger subset. Verify one retained row per connected component.

For each eligible same-date pair slot the exact probability under uniform within-panel vector assignment is the fraction of all unordered panel pairs within tolerance, including across dates. Sum over the slots actually evaluated. For complete panels this equals the #3183 date-permutation expectation. For fixed slots, retain original vectors and ignore removed slots even under reassignment. Summary panel counts there describe the vector pool. Daily and IDN breakdowns partition slots under the same null. The losses table uses original probabilities. A second integer-grid calculation independently recovered both full BASE totals.

The fixed-slot diagnostic still contains repeated vectors. #3074 uses clock alignment and click coincidences with interval-based initialization, so links are evidence of repeated recording with imperfect coverage. Unlinked pairs may also share an event. No tag wearer is assumed to be the source. Same-day pairs reuse rows. Positive excess alone does not establish significance, copying or individual convergence.

Use Python 3.11 and the pinned [S01 DominicaCodas.csv](../SOURCES.md#s01-dominica-dialogues) from Sharma et al., Gero and the Dominica Sperm Whale Project and [coda-pairs.csv](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv) from @lemonleks. Credit to @lebedevilya and @SeiOkami for the cross-ocean and Pacific definitions. Only derived counts are included.

```sh
python3 -IB experiments/id-bandnull-coincide.py /path/to/DominicaCodas.csv /path/to/coda-pairs.csv
git diff --exit-code -- experiments/id-bandnull-coincide-*.csv
```
