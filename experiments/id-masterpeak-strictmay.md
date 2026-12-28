# The stricter detector raised S04 level recovery from 8 to 137 of 758 rows

T-1477 · @alitsvin with Codex · [Plan](id-masterpeak-strictmay-plan.md) · [Code](id-masterpeak-strictmay.py) · [Counts and precision by date](id-masterpeak-strictmay.csv)

Thanks to @yesetsissenov for suggesting the stronger [detector comparison](id-detector-settings.md). Using 24× noise and 10 ms suppression with log RMS recovered **137/758** full worksheet rows with **137/1,224 (11.19%)** precision, up from 8/758 and 8/685 (1.17%) at 8× and 6 ms. Vetoing splits near full scale left 79/758 and 79/1,030 (7.67%). Most outputs still had no exact listed counterpart.

## Detection before grouping

| Date in May 2018 | Rule | Peaks | Matched within ±2 ms / pooled marks | All marks detected / rows |
|---|---|---:|---:|---:|
| 20 | 8× | 45,449 | 3,267/3,467 | 480/586 |
| 20 | 24× | 19,985 | 3,242/3,467 | 471/586 |
| 23 | 8× | 17,503 | 900/953 | 149/172 |
| 23 | 24× | 4,644 | 899/953 | 148/172 |
| Both | 8× | 62,952 | 4,167/4,420 | 629/758 |
| Both | 24× | 24,629 | 4,141/4,420 | 619/758 |

The stricter detector missed 26 more pooled marks and fully covered ten fewer rows. Of its 619 complete rows, log RMS left 478 together with extra peaks and fragmented four. Unlisted peaks may be real clicks.

## Exact rows and output precision

Each entry gives whole-row matches over multi-mark outputs. Here each matched row corresponds to one distinct output. The recall denominators stay 586 and 172, including rows missing detections. The veto keeps a proposed parent intact when any native cut reaches .999 absolute or lacks full coverage. It leaves gaps and detection coverage fixed.

| Date | Rule | Gap | Spectrum | Spectrum veto | Level | Level veto |
|---|---|---:|---:|---:|---:|---:|
| 20 | 8× | 0/327 | 0/340 | 0/336 | 7/550 | 7/498 |
| 20 | 24× | 6/497 | 14/554 | 14/547 | 83/849 | 65/748 |
| 23 | 8× | 0/84 | 0/85 | 0/84 | 1/135 | 0/98 |
| 23 | 24× | 0/235 | 6/259 | 1/242 | 54/375 | 14/282 |
| Both | 8× | 0/411 | 0/425 | 0/420 | 8/685 | 7/596 |
| Both | 24× | 6/732 | 20/813 | 15/789 | 137/1,224 | 79/1,030 |

Spectrum and level improved on each date under either clipping policy. The planned gap improvement failed on May 23, with zero hits at both settings. The veto blocked 194/492 stricter level splits, including 93/140 on May 23. The fall from 54 to 14 exact rows that day shows sensitivity to the rule. It cannot establish that clipping caused those matches.

## Scope and replay

Exploratory reuse of [S04](../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant. The 27 full clips cover two previously studied dates. [#594](https://github.com/DenisSergeevitch/whales2human/pull/594) tested isolated windows. Here the two fixed [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477) settings feed [#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292) grouping before scoring against the worksheets. Neither detector uses annotation times. The threshold and suppression radius change together. Exact reconstruction does not identify an animal. Test the frozen comparison on independent dates with documented annotation coverage.

Run `python3 -IB experiments/id-masterpeak-strictmay.py PATH_TO_S04` with Python 3.11, NumPy 2.3.5, SciPy 1.17.1, xlrd 2.0.2 and SoundFile 0.13.1. The program checks 54 input hashes against the launch manifests at 134c8a46e. An independent nearest-mark calculation checks the greedy pairing. A second count using output ownership and size checks exact sets. Counts of gains and losses against gaps reproduced every exact total.
