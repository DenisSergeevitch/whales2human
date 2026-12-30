# Which marked calls enter the vessel comparison?

[Result](../theories/failed/missing-mark.md) · [first plan](missing-mark-plan.md) · [code](missing_mark_field.py)

## Screening

Use [S82R](../SOURCES.md#s82r-recording-identifiers) allcodas from Diamant, Gruber, Gero and Beguš and [S01](../SOURCES.md#s01-dominica-dialogues) from Sharma et al., Project CETI and the Dominica Sperm Whale Project. Shane Gero and the DSWP team collected and annotated the calls. We reconstructed the comparison from the published intervals. We did not redetect clicks. The two releases overlap.

Of 3,948 tagged rows on 14 dates and 23 tags, 159 have no S01 catalogue entry, all with at least eleven marks. The workbook has 1,429 focal rows. Every one of the 41 focal fours and 1,152 focal fives matches exactly one catalogue number, calendar date, count, IDN and unit. Use workbook decimals. During implementation we allowed half the last reported catalogue place plus 10⁻¹² s per gap. Even 10⁻¹² s alone retains all rows. Maximum difference is 5 × 10⁻¹⁷ s. Exact decimal equality throughout would retain only four fives, failing the screen. The catalogue lacks tag and REC fields. Verify REC against its own workbook tag prefix. A focal label is an annotation.

Choose the lexically first tag per date before filtering. Across all tags screen both endpoints of same-day focal pairs of equal count with every corresponding gap differing by **less** than 2 ms as in #971. All 54 pairs are fives, 35 on 29 April 2014, eight on 31 March 2015 and eleven on 1 April. They involve 101 rows. Eight pairs disagree in URN. These can include genuine repeats.

Sequentially remove 257 other-tag rows, 28 fives with unknown URN and 49 first-tag fives flagged above. None fails the join or 10 ms minimum. Of 859 eligible rows on 12 dates, 28 are fours and 831 fives, including 670 H. The 12 April 2016 EC2 date has five fours and 33 other fives. Within date, tag, literal REC and floor(5 × span in seconds), 9 of 150 cells contain H under both flags. The required minima were three dates, five recording labels and 20 H per flag. Nothing in 2014 or 2016 contributes to this matched comparison.

## Every matched cell

March 2015. Each fraction counts H retained after all three separate deletions. The final two columns use no averaging.

| Day | REC | Span bin | URN 0 | URN 1 |
| --- | --- | ---: | ---: | ---: |
| 2 | sw061b00 | 3 | 11/14 | 5/5 |
| 2 | sw061b00 | 4 | 36/41 | 14/14 |
| 2 | sw061b00 | 5 | 54/61 | 15/21 |
| 2 | sw061b00 | 6 | 8/9 | 5/5 |
| 2 | sw061b00 | 7 | 1/1 | 2/2 |
| 2 | sw061b001_7223 | 6 | 3/4 | 2/3 |
| 26 | sw085a001_1851 | 4 | 5/5 | 5/5 |
| 26 | sw085a001_2121 | 6 | 17/20 | 3/3 |
| 31 | sw090a001_587 | 6 | 1/1 | 7/7 |

The pooled fractions are 136/156 and 58/65. Equal weighting of dates, recording labels within date and cells within label gives difference 192139/9453780. Leave-one-date differences in table order are +3.75, −0.70 and +3.05 percentage points. Leaving one REC out gives −0.47 to +4.53 points. No confidence interval treating calls as independent is justified.

The first REC abbreviation pools 173 of 221 H. Excluding it leaves four labels with 30 and 18 H, below the screen. As a sensitivity beyond the original plan, join its 189 eligible calls to S01 dialogues by sw061b, local Whale 1, count and start rounded to 0.1 ms. Check start and gaps within 10⁻¹⁰ s. All resolve uniquely into records ending 002, 003 and 004 (20, 157 and 12). An exact onset requirement would retain 78 of 189, giving 71 and 33 matched H overall. With 10⁻¹⁰ s or 0.05 ms onset tolerance there are 138 and 65 H in 11 cells across six REC. The split changes +2.03 to +2.19 points, with the restoration range below becoming +2.18 to +2.50.

The five literal histories have seven 0→1 and seven 1→0 transitions across all focal annotations. Prior focal starts exist for 154/156 and 64/65 H. Median lags are 4.33 and 4.15 s but maxima reach 2,744 and 533 s. The span medians are 1.048 and 1.103 s. Context within each band can still differ. Detection can use surrounding audio (#1084), a partner's assigned flag can disagree (#556), and depth and motion can differ (#345).

## Decoder controls

The fixed 2005–12 catalogue shares no dates, IDs or exact gap vectors with the screened later calls. Dropping every donor of the same count within 2 ms **inclusive** on all gaps removes 19 H and 47 other fives and leaves the primary estimate and restoration range unchanged. Restoring the 49 first-tag cross-tag candidates leaves all nine cells unchanged.

Median nearest H distances for deletion views under URN 0 and 1 are .000733 and .000932 of span, reaching .02814 and .01046. Median rival distances are .00747 and .00808. The strict nearest rule compares the maximum absolute difference in interior fractions. With complete fives compare all three interior times against complete fives. The difference is +0.24 points. Losing rank 2, 3 or 4 separately gives +0.24, +0.61 or +1.42. Averaging over a uniform loss position gives +0.76. Every H has some successful view. With one realized loss selected separately per call the contrast could therefore range from −6.51 to +8.54 points.

Among matched controls one of two fours and three of four other fives can pass, all under flag 0. On all eligible fives outside H, at least one deletion passes for 13/101 and 14/60, with 14/303 and 14/180 successful views. Of 28 fours, 12/17 and 10/11 pass. There is no matched specificity comparison by flag.

**Post hoc timing check.** The planned margin above .010 certifies no H on all three views. For each of 663 views take its closed square of radius .005. At a square center let D be the closest rival distance minus the closest H distance. Both distances are 1-Lipschitz. If D exceeds twice the current radius, the whole square passes. A negative D witnesses failure. Otherwise halve the radius and check four closed subsquares. Stop as inconclusive at depth 12 if needed. Exact arithmetic resolves all views. The numbers passing after losing mark 2, 3 or 4 are 180, 166 and 22. Only 7/156 and 2/65 H pass all three. Their weighted gap is −0.33 points. Each of the other 212 has a strict counterexample.

## What can be restored?

The plan allowed continuous insertion. Two constructive witnesses and one impossibility proof settle the only relevant fours. Both are under flag 0 in sw061b00, in bins 3 and 5, each with cell weight 1/30. Splitting gap two 60/40 or gap three equally admits H completions with gaps at least 10 ms. For bin 3 the recorded four itself is rejected. Erasing any inserted mark returns that view, ruling out all-rank success everywhere. In bin 5 the two splits give failure and success respectively. The replay stops if these witnesses are insufficient.

In a cell with h of n H successes let F and S count recorded fours admitting an H failure and success respectively. Add all possible failures for the minimum h/(n+F), all possible successes for the maximum (h+S)/(n+S). Leave unneeded rows alone. Different cells can attain their endpoints together because flags, support, weights and dictionary stay fixed. For the two cells (h,n,F,S) are (11,14,1,0) and (54,61,1,1). The sharp contrast runs from 24337/1201095 to 270799/12010950.

Allowing up to one observed H **per cell and flag** to leave as a damaged six, while keeping at least one original H, expands the interval to −6.405 through +9.577 points. Remove a success to minimize a mean or a failure to maximize it. Even removing only the failed H0 in sw061b001_7223 globally changes 3/4 to 3/3 in a cell weighted 1/6, reversing the sign. Missing entire calls, endpoint loss, damaged donors or altered flags lie outside the bound.

## How much does alignment matter?

Rotate all eligible labels forward by floor(n/2) places in onset order within recording, breaking ties by catalogue number. The plan left the direction open for odd lengths. Also show the reverse after seeing the first result. Rebuilding support gives +7.77 and +10.67 points, with 230 and 235 H in 11 and 12 cells over seven REC. Restricting the same rotations to the original nine cells and 221 H after the fact gives +3.32 and +3.50. These shifts are descriptive.

In a post hoc stress test, move the only transition among eight eligible rows of sw061b001_7223 later by one record. The two surrounding starts are 30.2028 s apart. Moving one successful call across the label boundary changes (3/4, 2/3) to (4/5, 1/2), subtracting 13/360 from the weighted contrast. It becomes −1.58 points, or −1.585 to −1.357 with restoration. Moving the boundary one record earlier gives +4.81 points. The spacing gives no estimate of detector lag or error.
