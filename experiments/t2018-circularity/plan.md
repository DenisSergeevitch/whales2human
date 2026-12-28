# Plan: do labels with no biological content also pass T-2018's test?

Owner @lebedevilya, with Claude Code. Written 2026-12-26, before any fake label was scored on S02.
Parent: [T-2018](../../theories/current/coda-profile-transfer.md) by @SeiOkami ([#2018](https://github.com/DenisSergeevitch/whales2human/pull/2018)), its [plan](../coda-profile-transfer-plan.md) and [scorer](../coda_profile_transfer.py). Its numbers are not changed here.

## Question

T-2018 found that in the Pacific table the slope of log gap over gap position in a held-out cell is forecast better by donors of the same catalogue form than by click count alone or zero. Its page names the strongest rival: `coda_type` may be made from the same gaps as the slope. It is: the types come from mixture models fitted to the intervals, one click count at a time ([notes in T-3262](../hear-transfer/README.md)). With T-2018's own cells, donor rule, averaging and pass threshold, do labels with no biological content also pass?

This is a control on a published result, not a new forecast about whales. It cannot show that the catalogue forms are or are not real.

## Already seen, so this is exploratory

- All published numbers of T-2018 on this file.
- [#3182](https://github.com/DenisSergeevitch/whales2human/pull/3182) (open, ours) on two other tables, S782M and S01: labels from random centroids passed its rule in 20/20 trials, on real codas and on codas with shuffled intervals.
- In the [review of #3182](https://github.com/DenisSergeevitch/whales2human/pull/3182#pullrequestreview-6514854843) the maintainer's parity label missed the 5% bar on S01. So not every label made from the intervals passes.
- The number of rows per `coda_type` and click count in S02.

No fake label has been scored on S02. I expect arms B, C and D to pass and arms E and F to fail.

## Data

[S02](../../SOURCES.md#s02-pacific-codas) Pacific v2 `pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. One file, no split: each target cell is forecast from other years and other clans. No caller identity.

## Rules copied from T-2018

1. Keep a row if `date` is an ISO date whose year equals `year`, `clan_name` is one of FP, PALI, PO, REG, RI, SH, SI, `loc` and `coda_type` are not empty, `NA`, `#N/A` or `NaN`, `nclicks` is 3 to 10, and ICI1 to ICI(nclicks − 1) are finite and positive. Later ICI columns are ignored.
2. Collapse: rows with the same date, `loc`, clan, label, click count and gaps count once. The first row in file order stays.
3. Slope of a coda: ordinary least-squares slope of ln(gap) on gap position 1, 2, ….
4. Cell: date × `loc` × clan × label × click count. Its value is the median slope of its codas.
5. Donors of a target cell: all cells of other clans in other calendar years. *Exact-form* forecast: donors with the same label and click count, averaged over `loc` within clan-date, then over dates within clan, then over clans. It needs donors from at least 3 clans and 2 years, otherwise the target abstains. *Count-only* forecast: donors with the same click count; first the median over labels within date × `loc` × clan, then the same three averages. *Zero* forecast: 0.
6. Loss: absolute error, averaged within target date, then equally over dates (MAE). Gain: baseline MAE minus exact-form MAE. Reduction: gain divided by the baseline MAE.
7. Interval: list the target years in ascending order; 10,000 times draw as many years with `Random(52052).choice` (one generator for all draws), pool the dates of the drawn years with repeats, average the date gains. Sorted positions 249 and 9749, counted from 0.
8. **Pass**, all of: at least 50 scored cells on 10 dates, 5 years and 4 clans; reduction at least 5% against both baselines; lower interval bound above 0 for both gains; both gains above 0 after leaving out any one year, any one clan or any one date of the scored cells.

## Arms

All arms start from the codas that remain after steps 1 and 2 with the real labels, in file order. Fake labels replace `coda_type`; step 2 is then applied again with the new labels, and steps 3 to 8 run unchanged, including the count-only baseline, which depends on the labels.

| Arm | Gaps | Label | Runs, seeds |
| --- | --- | --- | --- |
| A real | real | `coda_type` | 1 |
| B centroids | real | nearest random centroid | 20, 61000 to 61019 |
| C centroids, order shuffled | the gaps of each coda in random order | nearest random centroid | 20, 62000 to 62019 |
| D centroids, columns shuffled | the k-th gap comes from a random coda of the same click count, each k shuffled separately | nearest random centroid | 20, 63000 to 63019 |
| E parity | real | parity of floor(10000 × first gap / sum of gaps) | 1 |
| F random labels | real | real labels shuffled over all codas of the same click count | 20, 64000 to 64019 |

C keeps each coda's set of gaps, so it still holds whether a coda was even or uneven. It loses only the order. D breaks that too and is the version used in #3182.

**Random draws.** Each run has its own Python `random.Random(seed)`. Click counts are handled in ascending order. Within a click count:
1. C: `shuffle` the list of gaps of each coda, in file order. D: `shuffle` the list of k-th gaps, for k = 1, 2, …. F: `shuffle` the list of real labels, and stop here.
2. B, C, D: `sample(range(N), K)` picks the centroids, where N is the number of codas and K the number of different `coda_type` values among them.
3. Each coda and centroid is the vector of gaps divided by their sum. A coda takes the label of the centroid with the smallest squared Euclidean distance, rounded to 12 decimals. Ties go to the centroid drawn first.

**Parity** is computed exactly from the decimal text of the source, not in floating point.

## Gate

Arm A must give 22,068 codas, 3,304 cells, 195 dates, 21 years, 7 clans, MAE 0.109747 / 0.205440 / 0.198527, intervals 0.086382–0.108274 and 0.065354–0.115317, and 2,434 and 2,235 cells won against count-only and zero. If one differs, stop and report no other arm.

## Reported

For every arm: scored cells, all cells, dates, clans, the three MAE, both reductions, runs that pass and, for failed runs, the first condition of step 8 that failed. For the 20-run arms the mean, lowest and highest.

Arms score different cells, because labels define cells. So the comparison between arms is the reduction against each arm's own count-only baseline. It is not a paired test on the same targets.

## Decision

Arm B decides.

| Arm B passes | Reading |
| --- | --- |
| 10 to 20 of 20 | A pass alone cannot separate whale-specific forms from grouping by shape. T-2018's numbers stand, and this rival stays open. |
| 0 or 1 of 20 | Grouping by shape alone does not explain the pass. T-2018 is stronger against this rival only. |
| 2 to 9 of 20 | Inconclusive. |

C and D say how much of real coda structure a pass needs. If they pass in 10 or more runs too, a pass needs neither the real order nor the real combination of gaps. They do not change the reading of B.

E says whether a label made from the gaps passes when it does not group by shape. One label, so it is an example, not a rate. It has two values per click count, fewer than the catalogue.

F should fail. If F passes in 2 or more runs, the test passes without any link between label and gaps. Then this comes first, and passes in B, C and D are not credited to shape.

**Size.** The real labels *clearly beat* the matched random ones if A's reduction against count-only is above all 20 of B, are *clearly below* if it is under all 20, and are *similar* otherwise. Clearly beating would show that the catalogue groups codas into tighter or more stable slope groups than random centroids of the same number do. It would not show that whales use the forms, because a good clustering of the same gaps would do so as well. Being similar or below would not show that the forms are arbitrary.
