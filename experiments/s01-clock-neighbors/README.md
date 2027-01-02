# T-4716 · Neighboring calls of S01, by the list and by the clock

**The likeness of neighboring calls stays when the calls are put in time order, but it is smaller than in the list.** Nine pages by @kviz781 ask whether a call resembles the next one of the same date in [S01](../../SOURCES.md#s01-dominica-dialogues). S01 has no times, so "next" there means next in the list, as the pages say. The list is not in time order: 2005 to 2010 is sorted by number of clicks ([T-1459](../../theories/failed/session-trend.md)), 2014 to 2016 by whale inside a bout ([#4681](https://github.com/DenisSergeevitch/whales2human/pull/4681)).

For 2014 to 2016 the same calls have a clock in [S19A](../../SOURCES.md#s19a-retagged-deployment). We matched them by `codaNUM2018` and scored the same calls twice, once in list order and once by the clock.

| Page and measure | 2005–2010, list | 2014–2016, list | 2014–2016, clock | Dates | p, clock against zero | p, list against clock |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [T-4158](https://github.com/DenisSergeevitch/whales2human/pull/4158) duration | 0.532 | 0.725 | **0.557** | 14 | 0.0001 | 0.0001 |
| [T-4159](../../theories/current/cross-ocean-seq-nclicks-lag1-perm.md) number of clicks | 0.764 | 0.517 | **0.257** | 14 | 0.0007 | 0.0005 |
| [T-4160](../../theories/current/cross-ocean-seq-mean-ici-lag1-perm.md) mean gap | 0.595 | 0.762 | **0.594** | 14 | 0.0001 | 0.0001 |
| [T-4162](../../theories/current/cross-ocean-seq-ici-last-lag1-perm.md) last gap | 0.466 | 0.672 | **0.485** | 14 | 0.0004 | 0.0051 |
| [T-4201](../../theories/current/s01-113-duration-lag1-perm.md) `1+1+3` duration | 0.468 | 0.785 | **0.681** | 11 | 0.0010 | 0.1152 |
| [T-4203](../../theories/current/s01-113-ici1-lag1-perm.md) `1+1+3` first gap | 0.339 | 0.773 | **0.677** | 11 | 0.0010 | 0.0352 |
| [T-4204](../../theories/current/s01-113-rhythm-ratio-lag1-perm.md) `1+1+3` ratio | 0.353 | 0.668 | **0.491** | 11 | 0.0010 | 0.0156 |
| [T-4205](../../theories/current/s01-5r1-duration-lag1-perm.md) `5R1` duration | 0.251 | 0.380 | **0.267** | 10 | 0.0059 | 0.1816 |
| [T-4206](../../theories/current/s01-5r1-rubato-shape-lag1-perm.md) `5R1` last to first gap | 0.212 | 0.413 | **0.321** | 10 | 0.0020 | 0.0605 |

The score is that of the plans: Spearman correlation of each call with the next one on a date, minus its mean over shuffles of that date, averaged over dates. Both p columns are exact two-sided sign flips over dates. For more than 16 dates `clock.txt` uses 20,000 random flips.

- **All nine stay above zero by the clock.** The pages keep their status: they claim likeness in the list, and that stands.
- **The list is clearly higher for the four measures over all calls.** For the five pages with one coda type we are less sure.
- **The number of clicks changes most.** In 2005 to 2010 the list is sorted by that very number, and sorting can itself make neighbors alike.
- @weals-theater made this comparison first, for the mean gap in [#4160](https://github.com/DenisSergeevitch/whales2human/pull/4160): +0.602 by the clock and +0.767 by the list.

**Limits.** Exploratory, after the scores were known, on dates used many times. One tag per date, 3,071 calls on 14 dates, 14 of them share a start time with another call. Among all 3,774 matched calls 39.5% of neighbors inside a bout are by the same whale even by the clock (#4681), so nothing here says that whales answer each other. For the five pages with one coda type only `P1` is in the table. [T-4169](../../theories/failed/s19a-same-vs-cross-caller-nclicks-lag1.md) compares neighbors by the same and by different whales. We have no clock for 2005 to 2012.

**How it was checked.** `clock.py` was written from the plans, not from the pages' programs, and gives their published S01 values within 0.006. A second program of ours, with 200 shuffles, agrees within 0.01 on the clock column for all but T-4158, which it did not score. Another random seed moves no value of 2014 to 2016 by more than 0.005.

## Repeat it

Python 3.12 with NumPy 2.5.5, SciPy 1.18.1 and pandas 3.1.2, about half a minute. Inputs outside the checkout: `DominicaCodas.csv` (SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`) and `dswp-2014-2016-retagged-maor-2025.csv` (`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).

```sh
python3 -I experiments/s01-clock-neighbors/clock.py "$D/DominicaCodas.csv" "$D/dswp-2014-2016-retagged-maor-2025.csv" | diff - experiments/s01-clock-neighbors/clock.txt
```
