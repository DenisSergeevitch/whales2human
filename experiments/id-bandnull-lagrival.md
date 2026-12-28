# The small rival-peak tradeoff disappears after excluding flagged days

[The #3162 inventory](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies.csv) left [#2246](https://github.com/DenisSergeevitch/whales2human/pull/2246) open. Its negative conclusion survives. On the final season, the weaker rival peak and nearest distance now give **identical totals** at half volume. Their choices still differ.

| 2019–2020 | Queries | Rankable | Issued | Hits | Wrong with companion | Issued without companion | Held |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original rival |39|21|10.5|5|3|2.5|28.5|
| Original distance |39|21|10.5|5|2.5|3|28.5|
| Both exclusions, rival |38|19|9.5|5|2.5|2|28.5|
| Both exclusions, distance |38|19|9.5|5|2.5|2|28.5|
| Both exclusions, main height |38|19|9.5|5|3.5|1|28.5|
| Both exclusions, uniform |38|19|9.5|4|3.5|2|28.5|

## What changed

* Sixteen of the 18 flagged recorder-days intersect the 249 input rows. One was already excluded as development. The six final-season days remove only one eligible query, CHB August 8, 2020, an erroneous link to July 25 without an eligible companion. Each ranking had retained half its weight.
* BLE May 3, 2020 contributed an earlier candidate to 17 surviving queries. Only June 20 changes nomination. Losing its May 3 match converts a missing-companion error to a hold, removing half a distance issue and zero rival weight. The smaller budget halves the rival weight on the June 12 wrong link. Removing SAV now leaves three versus four hits and two versus one missing-companion errors for rival versus distance. Removing BLE leaves three versus two hits and zero versus one such error.
* Restricting both sides to BLIND_UNTOUCHED leaves 31 queries and 12 rankable links. Each rule keeps three hits at six issues. Rival has three present errors and zero missing errors versus two and one for distance. This fails the original no-extra-present-errors criterion.
* Geometry alone leaves final-season decisions unchanged. Six BLE384 days in 2018–2019 have wrong depth status. Four issued distinct links disappear, three wrong with a companion and one missing. November 5 loses five candidates but retains its nomination. In that season rankable links fall from 30 to 26, with 5.5 rival versus seven distance hits both before and after. Neither screen changes 2017–2018.

## Limits and replay

[Plan](id-bandnull-lagrival-plan.md) · [Code](id_bandnull_lagrival.py) · [Station-day coverage](id-bandnull-lagrival-coverage.csv) · [Changes](id-bandnull-lagrival-changes.csv) · [Totals and site omissions](id-bandnull-lagrival-summary.csv).

Use the [#3162 IPI rule](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies/without.py) on the primary recorder-day. The three later clips crossing UTC midnight have no flagged destination. The [#2222 extraction](https://github.com/DenisSergeevitch/whales2human/blob/6199c3ac02a1cb99457d34ab0731019e24602125/experiments/adeon_wideband_ipi_extract.py#L129-L162) selects a primary recording using track counts and minutes. A different calibration could change that choice. Geometry exclusion cannot reconstruct it. All 249 rows have unknown bearing comparison and 107 have unknown depth status, including 37 of 81 final-season inputs. Unknown rows remain as in #3162. A flagged day is not an individual species label. These outcomes concern designated recordings only.

The replay checks original text and both CSVs byte for byte, runs the original checker, then applies each exclusion to queries and galleries before rebuilding the earlier pools and allocating the same fractional budgets. A separate rational-distance and direct rank check verifies the filtered nominations and weights. Python 3.11 with local Git object f8700716b. Use [the two original inputs](https://github.com/alitsvin/whales2human/blob/f8700716b0d1777b971e70259405f4d22f0632da/experiments/id-lagrival.md#replay) and place [days.csv](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/days.csv) and [verticals.csv](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies/verticals.csv) together. Credit to @lemonleks, @rskvazh, UNH and JASCO via NOAA ADEON. No audio.

```sh
python3 -IB experiments/id_bandnull_lagrival.py /path/to/original-inputs /path/to/screens
git diff --exit-code -- experiments/id-bandnull-lagrival-*.csv
```

## T-2225 and T-2227 retrieval

[Replay](id-bandnull-retrieval.md) · T-2225 retains 36.5 credits against 8 expected in 65 queries. T-2227 still links 12 of 34 missing cases and issues 38 links against 40 for retrospective eligibility.
