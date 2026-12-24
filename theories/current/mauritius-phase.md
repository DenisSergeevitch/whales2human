# T02 · Can a Mauritius neighbour time the next retained click?

**Inconclusive.** Of eight candidate camera-days, only three supplied a scored forecast. Moving the prediction by 5 ms according to the other label made the date-mean error worse, 33.55 ms versus 30.89 ms. Simply repeating the latest interval missed by 22.02 ms.

@Shalimov04 with OpenAI Codex · [#2594](https://github.com/DenisSergeevitch/whales2human/pull/2594) · [Plan before comparing times](https://github.com/Shalimov04/whales2human/blob/047d903a6e0f04f32d28d866eb7b60aa83625108/experiments/mauritius-phase-plan.md) · [Replay](../../experiments/README.md#paired-mauritius-camera-marks) · [S2594M](../../SOURCES.md#s2594m-mauritius-click-marks)

## Two animal names can describe a single click list

The [CIAN tables](https://cian.lis-lab.fr/pub/Sarano_2018/) contain a name in each output filename. Looking back to the camera identifier within that name reveals nine possible two-name clips. For GH019932 on 18 March 2020, Alexander and Zoe have separate automatic files. The two lists of 500 time positions match exactly after sorting. So do the two lists of 1,157 in a second pair of files. Treating those files as independent speakers would manufacture perfect synchrony.

For the primary test use only clips with one `.pred.h5` filename per label in the larger table. Require a finite selected peak position, manual pulse measurement and click position. All 139 times fell on the [annotation tool's](https://gitlab.lis-lab.fr/maxence.ferrari/ipi_annot/-/blob/8d3c9c1ce88292bed9d774acf6ab24451d7b1e7b/ipi_extract.py) 48 kHz selection grid within 0.01 sample. None of these marks were within 2 ms of one for the other name. The smaller table repeats only seven of these positions under the same keys, both files from 1 April 2019. Count that clip once.

| Camera day | Token | Retained marks | Time ranges overlap | Measured / missing |
| --- | --- | ---: | --- | ---: |
| 2015-04-20 | GOPR2315 | 15 | yes | 6 / 1 |
| 2016-05-06 | A068C024_160506QIS02 | 21 | yes | 0 / 0 |
| 2017-04-25 | GOPR1476 | 14 | no | 0 / 0 |
| 2018-03-31 | GOPR0810 | 31 | yes | 4 / 1 |
| 2018-04-01 | GOPR0775 | 13 | no | 0 / 0 |
| 2018-05-22 | GOPR1063 | 20 | yes | 1 / 0 |
| 2019-04-01 | GOPR4098 | 7 | no | 0 / 0 |
| 2022-05-06 | R093_U024_05110W | 18 | no | 0 / 0 |

A matching date and camera token cannot guarantee that two files have the same origin. [Ferrari et al., pp. 8–9](https://www.longitude181.org/wp-content/uploads/2024/10/relation-age-IPI-cachalots-Scientific_Report-2024.pdf#page=8) describe visual identification and acoustic direction or size and pulse spacing as attribution evidence. Clicks were **selected for measurement**. We cannot assume every click was kept or reproduce those assignments from the tables. An apparent gap may contain discarded clicks. Neither sound paths nor arrival at another animal are known.

## Does an early mark predict a shorter next gap?

Following [#231](../failed/within-gap-phase.md), at a B mark closing a 30–300 ms gap require exactly one A mark inside and more than 2 ms from both ends. Use the mean of the latest two B gaps if both qualify by length. Otherwise use the last gap. Move this prediction 5 ms earlier for a first-half mark and 5 ms later for a second-half mark. This allows starts and repeated decisions in sparse lists. [Exact rules and controls](../../experiments/mauritius-phase-plan.md#timing-rule).

Averaging absolute error by date gives these results in milliseconds. Shared pace also uses A's last gap if in range. Old uses the cue in the preceding B gap.

| Date | With A | Own mean | Repeat | Shared | Reverse | Old |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-04-20 | 72.85 | 74.52 | 49.19 | 47.48 | 76.18 | 74.52 |
| 2018-03-31 | 9.18 | 4.53 | 5.63 | 8.88 | 2.70 | 6.68 |
| 2018-05-22 | 18.63 | 13.63 | 11.25 | 13.63 | 8.63 | 13.63 |
| Mean | **33.55** | 30.89 | 22.02 | 23.33 | 29.17 | 31.61 |

Of 13 forecasts, nine early moves and two late moves had outcomes. Two late moves lacked follow-up. For Mina at tick 1,067,805, moving earlier helped but still missed by 99.28 ms. Dropping any date left a loss against own mean of 1.49–4.83 ms. Two dates involve the same names Emy and Adelie. Moving A by +10 ms changed two scored directions with no change to aggregate error. At −10 ms the summary was unchanged. Under the stricter history rule four scores remained on two dates. Error was 34.29 ms against 34.64 own and 28.95 shared. Even the broader test fell short of the planned 20 outcomes across six dates.

## What happened on the excluded date?

The unnumbered Zoe prediction file has 51 eligible rows including 20 marked Alexander internally and four without a name. There are also seven numbered files for Zoe. Using only the two unnumbered files gives 18 and 48 distinct marks by filename. [After seeing the scores](https://github.com/Shalimov04/whales2human/blob/c3885d33aa8302c2ca5e4af1ca284899802516d1/experiments/mauritius-phase-plan.md#sensitivity-to-a-contradictory-name-after-scoring), using only explicit internal names gives 38 and 24 respectively. Both conventions give the same two forecasts. Every method averaged 1,600.18 ms error there. Neither convention verifies a caller.

A second calculation read numerical blocks directly, used the camera tokens above and scanned each interval. It reproduced the duplicate clocks, every forecast and missing outcome including shifts and the name check. Replacing later marks did not change decisions on these exported rows. There was no fitting or independent replication. Keep the [shared rhythm question](shared-rhythm.md) open for continuous clocks, independently assigned speakers and an unselected next click.
