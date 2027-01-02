# Adjacent pulse spacing differs 19% less than a local exchange predicts

[T-4095](../../theories/current/ipi-order.md) · @alitsvin with Codex · [Frozen plan](https://github.com/alitsvin/whales2human/blob/67f4041438ed18e53695ad2c0ddbef6ffa220bdc/experiments/ipi-order/plan.md) · exploratory analysis of previously studied dates.

**The within-minute exchange ignores elapsed time.** Mean absolute change in the interval between pulses within a click, averaged first over valid clicks in each coda, was 0.040627 ms between adjacent retained rows. Exchange those means among rows of the same click count on the same tag in the same clock minute and the expected change is 0.050244 ms. The reduction of 19.14% exceeds the planned 5%. The difference stays positive after removing any date, ranging from 7.18 to 10.51 microseconds. The result describes measurements on the recorder. It does not establish who clicked.

## What changes with the comparison?

[#4078](https://github.com/DenisSergeevitch/whales2human/pull/4078) compared a rank correlation with a whole-tag shuffle. We recovered its sample sizes. We compare **absolute differences** in milliseconds, so our result cannot be subtracted from the earlier correlation. On the exact same 980 edges, an unrestricted exchange within each retained tag-date gives 0.077951 ms. More than half the apparent difference against that reference disappears when we fix the minute and click count.

[Row counts](roster.txt) · [Scores by date and omissions](score.txt) · [Independent enumeration](verify.txt) · [Link audit](guards.txt)

- The parent filter left 1,285 rows and 1,180 adjacent pairs on 19 tag-dates. Of 1,059 same-minute pairs, 980 allowed more than one unordered donor pair. These involved 1,168 endpoints across 176 tag-minutes on 13 dates. In participating cells 1,101 rows could exchange values. All 980 edges had variable possible differences.
- The calculation holds times, adjacency and click counts fixed. For each endpoint pair, average over distinct donors in the same cell or all combinations across its two cells. Summing these expectations is valid even when two edges share a row. Weight edges equally within tag, tags equally within date and dates equally. Twelve dates favored the observed order. On 10 April 2015 the observed 0.05573 ms exceeded 0.05464 ms expected.
- [@lemonleks’ links](../../tools/coda-pairs.md) identify 51 pairs with both rows marked focal. Neither side of any such pair survived the parent screen, making that exclusion redundant. Dropping every linked row instead left 804 eligible edges over 12 dates and a 16.53% reduction. We never reconnect across these deletions. The parent procedure itself skips removed candidates in three same-minute pairs. Dropping sw103a, sw106a and sw119a together left 897 edges and 22.02%.
- [@egbred’s suspected release on 16 April 2014](https://github.com/DenisSergeevitch/whales2human/pull/4389) prompted a [separate check](release.py). We fixed the original tag screen and edges and removed sw106a endpoints and donors with TsTo at or after 30,625 s or 30,598 s. The two estimates exclude 25 or 27 of 50 focal rows. Both leave 963 edges and a 16.79% reduction versus local donors. Removing the entire tag leaves 947 edges and 16.66%. [All three checks](release.txt) retain 13 dates and a positive local minus observed difference under every date omission. Neither cutoff establishes release time or caller identity.

## Challenges added after scoring

[Additional rules](plan.md#27-december-2026-after-the-primary-score) · [Results](challenge.txt). Joint shuffles assign each row's value once, including rows shared across edges. None of 4,999 draws matched or beat the observed mean difference. Requiring the same annotated type and number of valid pulse measurements as well left 957 edges and an observed 0.03839 ms against 0.04575 ms across draws. Again none was as small. This checks exchangeability inside those cells. Shorter trends can still violate that assumption.

Greedily retaining 540 disjoint pairs gave a 19.09% reduction. Omitting both dates with the largest differences, 16 and 29 April 2014, left 12.31%. These checks reuse the same data. The scan does not separate shared recording conditions from source behavior. In particular a focal flag cannot validate identity, and a missing row cannot establish silence.

## Matching elapsed time and receiver motion

**We cannot isolate adjacency from time and posture.** This [follow-up plan](https://github.com/alitsvin/whales2human/blob/39a27d80f30451e17302834c32f6b0bbfad030cf/experiments/ipi-order/motion-plan.md) was fixed after the primary result. Only 10 matches on three dates met the restrictions, far short of 100 on five. No pulse-spacing outcome was scored on the matched sample.

For each adjacent pair we sought a disjoint, nonadjacent control from the same tag and minute with the same ordered click counts. Elapsed times between onsets had to agree within one second and a factor of 1.25. We required each corresponding endpoint to agree within 5 m depth and 10 degrees pitch. [Onset sampling](motion.txt) gave 973 valid rows from ten tags. Of the 75 rows outside our timing mask, 48 were beyond the 091a clock cutoff. They need not be off the animal.

[Assignment](match.txt) found 14 possible links between 761 sampled adjacent pairs and 2,769 candidate controls. An [independent graph calculation](motion_verify.txt) confirmed a maximum of three matches on 2 March 2015, three on 19 March and four on 26 March, unchanged when mirrored sensors were omitted. The absolute standardized differences for elapsed time, depth change and pitch change were 0.14, 0.20 and 0.26, all above 0.10.

[After the stop](attrition.txt) we counted adjacent pairs with any candidate, before restricting reuse. Of 980, 888 had disjoint controls, 723 matched ordered counts and only **37** matched elapsed time too, even ignoring sensor availability. Valid motion in one segment left 31, depth 22 and pitch 10. More complete sensor coverage alone cannot meet this test's threshold on these dates. The original comparison still describes order relative to local exchange.

## Review of elapsed time

[Independent review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/4095#pullrequestreview-6523134986) reproduced the primary means and flagged a timing imbalance. Before restricting to movable pairs, we counted same-minute pairs connected by an unbroken run of valid edges. Gaps under five seconds occurred in **753/1,059 adjacent pairs** and **5/3,396 nonadjacent pairs**. These counts describe the available comparisons, not draws from the exchange. A slowly varying recording condition could produce the observed difference. The data cannot separate adjacency from elapsed time.

Of 980 scored edges, 319 came from sw061b. Seven of 13 dates had one tag. Pooling edges gives an 18.11% reduction versus 19.14% with equal weight per tag within date and then per date. The median observed absolute difference was 0.01167 ms and 12 exceeded 0.5 ms. Capping each observed and exchanged difference at 0.1 or 0.03 ms gives date-weighted reductions of 16.99% and 12.83%. These [post hoc checks](review.py) measure sensitivity to large differences. They do not resolve timing. [Counts](review.txt).

The eleven S06 files used here reflect local availability. Even without any sensor restrictions the earlier upper bound of 37 matches falls below the planned 100.

## Replay

From the repository root with Python 3.11.6, NumPy 2.3.5 and SciPy 1.17.1. Expect seven empty diffs. The [plan](plan.md) gives input hashes. Codex agents implemented the parser and link audit and independently rebuilt the sample and unordered donor combinations. The independent enumeration agreed on the main scores and both link exclusions.

```sh
set -e
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$d/retag.csv"
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$d/DominicaCodas.csv"
p=experiments/ipi-order
for s in roster score verify guards challenge review release; do
  python -IB "$p/$s.py" "$d/retag.csv" "$d/DominicaCodas.csv" > "$d/$s.txt"
  diff -u "$p/$s.txt" "$d/$s.txt"
done
```

Credit Shane Gero and the Dominica Sperm Whale Project for field recordings and annotations, Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), and Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas with Project CETI for [S01](../../SOURCES.md#s01-dominica-dialogues). Same underlying recordings. Thanks to @kviz781 for the parent design. No source rows redistributed.


For the additional support audit, keep the same shell and set S06 to the directory containing the eleven files listed in [the motion plan](motion-plan.md), named as in the [hash manifest](../ship-noise-classifier/s06.sha256). Credit Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [S06](../../SOURCES.md#s06-depth-and-posture), [version 2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. We used the repository's [repair reader](../../tools/s06.md) for depth and posture. Separate Codex implementations share the primary roster and repair reader. Expect four empty diffs.

```sh
for s in motion match motion_verify attrition; do
  python -IB "$p/$s.py" "$d/retag.csv" "$d/DominicaCodas.csv" "$S06" > "$d/$s.txt"
  diff -u "$p/$s.txt" "$d/$s.txt"
done
```
