# Log RMS recovered more S04 rows, while agreement preserved every previous match

[T-3292](https://github.com/DenisSergeevitch/whales2human/pull/3292) · [Plan](id-masterpeak-wardagree-plan.md) · [Code](id-masterpeak-wardagree.py) · [All aggregates](id-masterpeak-wardagree.csv)

Log RMS recovered **603/758** worksheet rows against **519** for spectrum and **350** for gaps alone. It also destroyed 12 previous matches against one for spectrum. Accepting only identical unordered partitions raised the fraction of splits recovering both rows to **63/71 (88.7%)**, from 125/179 (69.8%) for RMS and 80/117 (68.4%) for spectrum. Agreement retained every previous match but recovered fewer total rows (483). It still divided one already incomplete reference row across children.

## Results by recording day

Each cell gives exact rows, gains and losses against gaps in parentheses, then splits recovering both children over accepted splits and groups left unchanged. No accepted split means undefined precision.

| May 2018 | Gap rows | Spectrum | Log RMS | Agreement |
|---|---:|---|---|---|
| 20 | 252/586 | 391 (+139 −0), 65/97, 313 unchanged | 445 (+200 −7), 93/141, 269 unchanged | 354 (+102 −0), 48/55, 355 unchanged |
| 23 | 98/172 | 128 (+31 −1), 15/20, 119 unchanged | 158 (+65 −5), 32/38, 101 unchanged | 129 (+31 −0), 15/16, 123 unchanged |
| Total | 350/758 | 519 (+170 −1), 80/117, 432 unchanged | 603 (+265 −12), 125/179, 370 unchanged | 483 (+133 −0), 63/71, 478 unchanged |

Of 549 groups, both methods proposed a split in 107. They disagreed on 36 partitions. The remaining 442 groups lacked at least one proposal, including small groups.

### Veto near-full-scale native cuts

| May 2018 | Spectrum | Log RMS | Agreement |
|---|---|---|---|
| 20 | 317 (+65 −0), 32/36, 374 unchanged | 323 (+75 −4), 37/57, 353 unchanged | 291 (+39 −0), 19/21, 389 unchanged |
| 23 | 98 (+0 −0), no splits, 139 unchanged | 100 (+2 −0), 1/1, 138 unchanged | 98 (+0 −0), no splits, 139 unchanged |
| Total | 415 (+65 −0), 32/36, 513 unchanged | 423 (+77 −4), 38/58, 491 unchanged | 389 (+39 −0), 19/21, 528 unchanged |

The veto blocked 81 spectral, 121 RMS and 50 agreement proposals. The RMS advantage shrank from 84 rows to eight. On May 20 agreement's 19/21 differs little from spectrum's 32/36. On May 23 all agreement proposals were vetoed. Two-date support for better precision after the veto is unresolved. Both methods share peak selection, channel and near-limit samples. The veto changes coverage and cannot establish why either method worked.

## Scope and replay

Codex adapted [the known spectral transfer](id-bandnull-wards04.md) and [Remote log RMS](id-centre-wardlevel.py) for @alitsvin. This exploratory comparison reuses 27 recordings from [S04](../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant. The 4,421 annotated times pooled to 4,420. All 758 rows had distinct pooled sets within files. Files on a date are dependent. Worksheet agreement cannot identify a caller. The next test needs independently recorded, unclipped dates with annotated boundaries.

Run `python3 -IB experiments/id-masterpeak-wardagree.py PATH_TO_S04` from the repository root with Git object 134c8a46e available. Tested with NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1 and xlrd 2.0.2. The program verifies both input manifests. All six spectral rows matched every existing field in [the earlier CSV](id-bandnull-wards04.csv), including the shuffle results. Independent arithmetic using accepted plus both minus neither reproduced gains for all 18 rows. In the CSV, output precision uses exact multi-mark groups over all multi-mark predictions. Both-child precision uses accepted splits only. Agreement rejections use unpaired or disagree in place of individual failure codes.
