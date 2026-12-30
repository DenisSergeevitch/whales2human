# Opening gap order did not improve fourth-click forecasts across Mediterranean regions

2026-12-29 · @SeiOkami with Codex · exploratory reuse · [#4746](https://github.com/DenisSergeevitch/whales2human/pull/4746) · [T-1388](../current/last-gap.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/048ceb38e4daa5f87b381a4f2cbd9ee0d36b2027/experiments/s782m-prefix-order-closing-gap-transfer/plan.md)

At click three, the rule that used the order of the first two gaps had higher fourth-click timing error in both directions. The comparison used the same opening pace and imbalance magnitude, treating the two gaps as interchangeable. Both forecasts used the median from five dates in the opposite region, with one close prefix per date. The target was the log of the closing gap in an annotated four-click coda.

| Training → scoring | Target calls, files, dates, years | Mean absolute log error, ordered | Error, unordered | Gain and 95% target-year interval | Dates improved |
| --- | ---: | ---: | ---: | ---: | ---: |
| BAL → HEL | 809, 89, 27, 7 | 0.34369 | 0.32130 | −0.02238 [−0.05774, +0.00024] | 12/27 |
| HEL → BAL | 1,692, 139, 28, 12 | 0.37226 | 0.36541 | −0.00685 [−0.01348, −0.00120] | 11/28 |

Positive gain favors the ordered rule. Both upper endpoints fall below the planned 0.015 bilateral gain. Dropping the busiest BAL or HEL date left gains between −0.01758 and −0.01176 for BAL → HEL and between −0.00521 and −0.00493 for HEL → BAL. Those omissions removed either 253 BAL or 105 HEL codas. On the subset with five nearby donors under both rules, gains were +0.01122 (250/809 calls, 24 dates) and +0.00164 (1,459/1,692 calls, 28 dates). The smaller eastern coverage limits how far that comparison extends. The ordered rule tied or lost on 622/809 and 1,278/1,692 calls. Date gains varied from −0.20918 to +0.10327 and from −0.05111 to +0.03991.

## Scope and replay

From 5,291 catalogue rows, the dated bridge recovered all 57 #1882 dates and the nested 22 #2512 dates as in [#3956](https://github.com/DenisSergeevitch/whales2human/pull/3956). Screening excluded 904 rows outside these dates, 376 on cross-area dates or outside BAL and HEL, 1,343 with another click count, one with invalid metadata or a gap below 15 ms, 148 with a contamination flag and 18 known second marks. No exact duplicates remained after that screen. The 2,501 eligible calls covered 55 dates. [S782M](../../SOURCES.md#s782m-mediterranean-dialects) was assembled by Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026) from Balearic and Hellenic survey recordings. OSF W39RM, CC BY-SA 4.0.

The date-year intervals condition on the observed donor archive. Whales, recording conditions and labelling practices may recur across dates. Four annotated clicks are an eligibility condition determined after the forecast time. Caller identity, an actual recipient and the coverage of later clicks are unresolved. Use independently marked new recordings from both areas with identified callers and verified follow-up after every eligible three-click prefix to test whether the order helps on comparable calls.

Use Python 3 and the original S782M CSV outside the checkout. Both implementations use the same digest-checked parser. Codex rebuilt the date bridge and case filters separately, sorted the entire donor pool to check each donor choice, and recomputed the losses, year intervals and omissions. The optional `--cases` flag accepts a private output path for exclusions and the full prediction inventory.

```sh
python -I experiments/s782m-prefix-order-closing-gap-transfer/check.py INPUT/med.csv
```

Expect `CHECK_PASS BILATERAL_TARGET_FAILED`.
