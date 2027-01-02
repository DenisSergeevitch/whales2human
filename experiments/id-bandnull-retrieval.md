# Two different removals explain the two fewer false links in #2227

The [#3162 ledger](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies.csv) identified both affected examples and listed [#2225](https://github.com/DenisSergeevitch/whales2human/pull/2225) and [#2227](https://github.com/DenisSergeevitch/whales2human/pull/2227) as open. Both original conclusions survive the published IPI exclusions. **One secondary statement changes.** With both exclusions the prospective rule in #2227 issues 38 links against 40 under retrospective paired quality, breaking the original volume tie.

## Earlier candidates for later queries (#2227)

| Screen | Queries | Eligible companion | Singleton hits | Wrong with companion | Linked without companion | Precision |
|---|---:|---:|---:|---:|---:|---:|
| Original |107|71|23|3|14/36|57.5%|
| Days |106|71|23|3|12/35|60.5%|
| Geometry |103|68|23|3|14/35|57.5%|
| Both |102|68|23|3|12/34|60.5%|
| Both, at least three candidates |84|57|12|3|9/27|50.0%|

* Removing queries first loses the August 8, 2020 Charleston Bump false link to July 25. Four October–November 2019 Blake queries removed for geometry had no singleton. One lacked a companion, so that removal also changes the denominator.
* Removing competitors next takes May 3, 2020 out of 17 Blake pools. Only June 20 changes its singleton, from a false link to a hold. Its pool shrinks from 18 to 17. No additional queries leave the three-candidate stratum. These are the same recordings as in [the #2246 audit](id-bandnull-lagrival.md).
* The retrospective rule still gives 27 correct, two wrong with companion and 11 false without. Twelve singleton decisions differ between the two methods, down from 14. The prospective rule's 23/68 correct coverage clears 25% overall, but 12/57 misses it in larger pools. Both miss 90% precision and the 10% missing-companion error ceiling.
* In the untouched subset both cuts leave 20 correct, three wrong and 11 missing errors among 95 queries, 34 without a companion.

## Paired ranking in the other direction (#2225)

No flagged species day contributed. Geometry removes Blake October 28, 30 and 31, 2019. All had zero first-place credit and no singleton. Eight eligible groups remain and the Blake group shrinks from twelve to nine. First-place credit stays 36.5 versus eight expected, now on 65 queries instead of 68. The original 9,999 permutations with seed 2222 give the same one-sided 0.0001 and each site or season omission retains positive excess. The untouched result is 34.5 versus eight on 59 queries.

The original singleton still gives eight hits and one error, plus 14 false links in the separate masked comparison. Thus 8/65 coverage, 8/9 precision and 14/65 masked false links still fail the original criteria. Unique nearest errors with the partner present fall from 28 to 25 on query removal, then rise to 26 as the June 16, 2019 Blake nearest tie becomes an incorrect unique match. The analogous masked counts are 55, 52 and 53. Paired ranking admits future candidates. Neither test establishes identity.

## Reproduction

[Plan](id-bandnull-retrieval-plan.md) · [Code](id_bandnull_retrieval.py) · [Stage totals](id-bandnull-retrieval-summary.csv) · [Affected rows](id-bandnull-retrieval-changes.csv). Stages retain original galleries for query deletion, restrict to surviving group sizes, then rebuild galleries. Intermediate chance credits describe retained original queries. For #2225 missing errors come from masking each companion separately. For #2227 they occur in naturally incomplete pools. Empty fields denote inapplicable or removed rows.

Use Python 3.11 with the two original Git objects linked in the PRs, the [#2222 input](https://github.com/DenisSergeevitch/whales2human/blob/6199c3ac02a1cb99457d34ab0731019e24602125/experiments/adeon-wideband-ipi-days.csv) and [frozen #3162 masks](id-bandnull-lagrival-coverage.csv). The script reproduces original text and tables byte for byte and invokes both original checks in isolated temporary directories. It then uses the original scoring functions with filtered row lists. Unknown geometry stays in scope. This cannot reconstruct primary recordings under corrected tracking. Credit to @rskvazh, @lemonleks, UNH and JASCO via NOAA ADEON. No audio.

```sh
python3 -IB experiments/id_bandnull_retrieval.py /path/to/inputs
git diff --exit-code -- experiments/id-bandnull-retrieval-*.csv
```

## Independent coverage

[Catalogue overlap](id-bandnull-makers.md) · No measured excerpt contains a listed #3170 click by nominal UTC. Shared recorder-days do not validate the source.
