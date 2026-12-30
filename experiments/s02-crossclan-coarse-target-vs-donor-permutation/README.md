# Missing donor libraries explain the change in the Pacific clan-label shuffle

T-680 · @SeiOkami with Codex · 29 December 2026 · [#4918](https://github.com/DenisSergeevitch/whales2human/pull/4918) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/07cb3bfe878633d8a9d2bb85e6fefeb41ae26013/experiments/s02-crossclan-coarse-target-vs-donor-permutation/plan.md)

The [coarse-grid audit](https://github.com/DenisSergeevitch/whales2human/pull/3399) removed recordings with a timing precision flag from both sides of the [original opening-shape comparison](../../theories/current/crossclan.md). We separated evaluation deletions from donor deletions. On the same three area-years and 1,949 calls, deleting coarse donors moved the exact upper tail from **33/288 to 35/288**. Letting eligible groups vary reproduced the much larger change from **64/3,456 to 35/288**, as two area-years lost their local other-clan library. Removing coarse evaluation rows alone left the shuffle unchanged.

## Exact shuffles

Each block contains two or more exchangeable clan labels within one area and year. The gains are local minus same-clan loss, in bits per call weighted equally by date. The null mean averages all complete label assignments, including the observed assignment.

| Roster | Coarse rows removed from | Blocks | Cells | Dates | Calls | Observed | Null mean | At least observed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eligible in that run | Neither | 5 | 14 | 40 | 6,407 | 1.25248 | 0.91228 | 64/3,456 |
| Eligible in that run | Donors | 3 | 9 | 30 | 1,949 | 1.17847 | 1.02786 | 35/288 |
| Eligible in that run | Targets | 5 | 14 | 40 | 6,407 | 1.25248 | 0.91228 | 64/3,456 |
| Eligible in that run | Both | 3 | 9 | 30 | 1,949 | 1.17847 | 1.02786 | 35/288 |
| Shared | Neither or targets only | 3 | 9 | 30 | 1,949 | 1.16157 | 1.01229 | 33/288 |
| Shared | Donors or both | 3 | 9 | 30 | 1,949 | 1.17847 | 1.02786 | 35/288 |

The local alternative lost all 104 eligible donor calls for northern Chile in 2000 and all 97 for Tonga in 2003. The shuffle then kept Ecuador in 1991 and the Galápagos in 2013 and 2014. The tail rose by 10.30 percentage points overall. The fixed-roster donor change contributed 0.69 points, evaluation deletion contributed zero, and the change in eligible groups accounted for the remaining 9.61 points. Omitting each shared block in turn kept the roster contribution largest, at 7.64, 12.79 and 54.17 points across the three omissions. Those omissions describe influence within this archive.

## All qualifying dates

With all eligible forecast cells, including blocks with only one clan label, the mean clan versus local loss was 4.46434 versus 5.53999 bits on 7,347 calls in 59 dates. After both deletions it was 4.54449 versus 5.51638 bits on 2,760 calls in 49 dates. The local library beat the clan library on April 20–22, 1989, April 13, 1991, and March 14, 1999 in both comparisons. It also won on January 19, 2014 before either deletion. The largest initial miss was April 20, 1989, at 6.466 versus 4.807 bits.

## Replay and scope

Use the [S02 Pacific v2 CSV](../../SOURCES.md#s02-pacific-codas) collected and assembled by Hersh, Gero, Rendell, Cantor, Weilgart and colleagues with the Pacific field and archive teams. The program verifies the published checksum. Of 24,237 rows, 2,276 have the coarse flag. The opening eligibility screen excludes 36 incomplete dates, 682 missing labels and 7,326 short or incomplete openings before the cell and library thresholds. Excluding the separate year conflict leaves the reported counts and exact tails unchanged.

```sh
python -I experiments/s02-crossclan-coarse-target-vs-donor-permutation/score.py PACIFIC_V2.csv
python -I experiments/s02-crossclan-coarse-target-vs-donor-permutation/check.py PACIFIC_V2.csv
```

The scorer emits per-date losses and exact permutation totals. The independent calculation uses rational opening thresholds, a recurrence for the sampling distribution and calendar-day counts to check the eight permutation panels and all block omissions. Expect `64/3456 -> 35/288; supported=True; dominant=roster`. The published grid flag selects particular places and years. Catalogue labels and repertoires may be dependent. New earlier surveys with comparable precision at both sites and clan assignments made before target recording would test the geographic interpretation.
