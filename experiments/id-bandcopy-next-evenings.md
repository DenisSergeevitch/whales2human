# The same-site rule accepts about 28% across evenings

The [reviewer's proposed comparison](https://github.com/DenisSergeevitch/whales2human/pull/3094#issuecomment-8082622511) reproduces at **27.80%**. Holding the actual 116 outside queries fixed and replacing their reference pairs instead gives **27.00%**. The [original next-minute rate](id-bandcopy-next.md) was 53/116 (45.69%). Both cross-evening rates exceed 10%, although the original budget applies to outside bearings within an evening. Different evenings can include the same animal. These rates cannot estimate the fraction of returning animals, the effect of movement or individual identification errors.

## Denominators

The fixed-pair check starts with one vote for each of 116 outside-bearing rows from eight evenings. Those rows use **85 distinct pairs**. For each row, average acceptance of every clear query at that site on other evenings from the original 294 queries, then average the 116 fractions. The donor pool includes 114 present, 116 outside and 64 unresolved queries according to their own original pairs. All original actions reproduce, including 100/114 present acceptances (94 correct). An offer passes when the nearer spacing differs by at most 100 µs, including equality and tied acceptances.

| Site | Outside rows / pairs | Original accepted | Available queries / evenings | Crossed accepts / comparisons | Equal outside rows |
|---|---:|---:|---:|---:|---:|
| A |73 / 51|29|183 / 15|2690 / 9644|28.10%|
| B |43 / 34|24|111 / 5|783 / 2938|27.29%|
| Both |116 / 85|53|294 / 16|3473 / 12582|27.80%|

Pooled comparisons give 27.60% and include three ties. Counting each distinct pair and donor query combination once gives 2560/9230 (27.74%). Giving each donor evening equal weight within each original row gives 28.64%. Giving each original evening equal weight after averaging its rows gives 28.36%. Comparisons reuse calls, pairs and recordings. Sites can hear the same signals.

## Which side is fixed?

Keep each outside query and substitute distinct reference pairs from other evenings at the same site, using all 167 galleries with readable queries. This gives 1965/7279 comparisons accepted, including one tie, and 27.00% with equal query weights (A 26.54%, B 27.79%). Equal donor evenings give 30.26%. In a separate check, cross just the 116 outside rows with each other, keeping repeated pairs. Both orientations give the same pooled 1303/4776. Equal original rows give 27.67% fixing pairs and 27.08% fixing queries.

| Equal original rows | Omit original evening | Omit donor evening | Omit evening on both sides |
|---|---:|---:|---:|
| Fixed pair |25.56–29.44%|26.46–28.74%|22.98–29.42%|
| Fixed query |26.86–27.38%|25.25–30.80%|23.65–32.45%|

Across the 16 omissions on both sides, December 6 gives both minima. December 8 gives the fixed-pair maximum and November 25 the fixed-query maximum. Every retained row still has support. Original acceptance exceeds cross-evening acceptance by at least 14.64 and 11.23 percentage points respectively on the corresponding rows. These ranges describe deletion sensitivity. The comment resamples original evenings while holding donor averages fixed. That interval does not capture uncertainty from donor reuse. Neither comparison supplies independent identity labels or a calibrated mixture model.

## Replay

[Plan](id-bandcopy-next-evenings-plan.md) · [Code](id-bandcopy-next-evenings.py) · [Site and weighting checks](id-bandcopy-next-evenings-support.csv) · [All omissions](id-bandcopy-next-evenings-omissions.csv). Python 3 standard library. The code checks hashes of [choices](id-bandcopy-next-choices.csv) and [voices](who-clicks/voices.csv.gz) at 8700deb52380335fe5b2c0203ea4231c409b580a, using that Git object if files are absent. An independent count by pair multiplicity checks the original-row mean. The reviewer's program was not run. Credit to @sergey-nechaev for the comparison, @gulldan for the #2686 tables and Rychen et al., ETH Zurich for [S09 WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0.

```sh
python3 -IB experiments/id-bandcopy-next-evenings.py
git diff --exit-code -- experiments/id-bandcopy-next-evenings-*.csv
```
