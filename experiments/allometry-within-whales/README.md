# Inside single whales the slope is below 1, largely because of one slow coda type

**The planned rule reads Holds both inside single whales and inside regular codas. This does not show that whales compress long codas. Inside a whale, the negative slope comes from setting the slow 5-click `1+1+3` coda beside other types: without it the slope goes from −0.23 to 0.39 (post hoc). Regular codas have a slope below 1 in seven of nine clans; none is shown in REG or FP.**

T-5002 follow-up · `@lebedevilya` with an AI agent · 2027-01-02 · [#5648](https://github.com/DenisSergeevitch/whales2human/pull/5648) · **exploratory**, recordings and clan slopes seen before · [plan](plan.md), committed before any slope · [scorer](score.py) · [second program](check.py) · [all numbers](results.json) · [simulation](power.csv) · added later: [post hoc program](post_hoc.py) and [numbers](post_hoc.json)

## What was compared

α is the slope of ln(duration) on ln(clicks − 1) among codas of one group on one date. α = 1: duration grows in proportion to the number of gaps. Below 1: longer codas are compressed. Below 0: longer codas are shorter in seconds. [T-5002](../../theories/current/coda-duration-allometry.md) found about 0.506 across 12 clan groups.

| Question | Groups | Codas used | Dates | Random-effects α (95%) | Pooled α, dates resampled (95%) | Reading |
| --- | ---: | ---: | ---: | --- | --- | --- |
| A. Inside single named whales | 7 whales | 1,098 of 2,642 named | 22 | −0.23 (−1.23 to 0.78) | −0.25 (−0.64 to 0.16) | **Holds** |
| B. Inside regular codas | 9 clans | 11,849 of 12,008 regular | 209 | 0.54 (0.19 to 0.89) | 0.77 (0.62 to 0.89) | **Holds** |

"Holds" needed both intervals to end below 1 and every leave-one-group-out mean below 1. Leave-one-out means run from −0.47 to −0.12 for A and from 0.47 to 0.62 for B. Plain means of the group slopes with t intervals also end below 1: A −0.24 (−0.84 to 0.37), B 0.51 (0.14 to 0.87).

## Every named whale

Only `IDN` values that are one number count, without 0 and 9999. 50 codas that two views give to two whales are left out. A whale enters with 3 dates that have two or more click counts, 30 codas on them and 10 codas off the commonest count.

| Whale (IDN) | Codas | Dates | Usable dates | Off commonest count | α | Standard error | Enters |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 5151 | 316 | 7 | 6 | 44 | −0.80 | 0.07 | yes |
| 5722 | 278 | 13 | 3 | 31 | 1.15 | 0.05 | yes |
| 5560 | 273 | 14 | 5 | 29 | −0.71 | 0.25 | yes |
| 5727 | 204 | 10 | 4 | 33 | −0.41 | 0.18 | yes |
| 5979 | 151 | 4 | 4 | 18 | −0.46 | 0.38 | yes |
| 6035 | 68 | 3 | 3 | 22 | −0.29 | 0.34 | yes |
| 6058 | 57 | 4 | 4 | 16 | −0.12 | 0.09 | yes |
| 5586 | 333 | 1 | 1 | 23 | −0.18 | – | no |
| 5978 | 134 | 6 | 2 | 4 | 0.55 | 0.04 | no |
| 5987 | 121 | 8 | 4 | 7 | 0.57 | 0.29 | no |
| 5981 | 119 | 8 | 1 | 3 | 0.74 | – | no |
| 5561 | 100 | 8 | 1 | 12 | 1.42 | – | no |
| 5562 | 76 | 5 | 3 | 4 | −0.03 | 0.14 | no |
| 5759 | 74 | 3 | 2 | 4 | 0.01 | 0.32 | no |
| 5720 (1) | 58 | 2 | 1 | 25 | −0.96 | – | no |
| 5726 | 48 | 1 | 1 | 3 | 0.11 | – | no |
| 5719 | 47 | 2 | 1 | 15 | −1.71 | – | no |
| 5703 | 42 | 4 | 2 | 22 | 0.49 | 0.00 | no |
| 5130 | 28 | 4 | 1 | 2 | 2.43 | – | no |
| 5126 | 23 | 1 | 1 | 8 | −0.13 | – | no |
| 6070 | 20 | 1 | 1 | 3 | −1.04 | – | no |
| 6052 | 19 | 1 | 0 | 0 | – | – | no |
| 5563 | 17 | 2 | 2 | 8 | 0.78 | 0.18 | no |
| 5125 | 11 | 1 | 0 | 0 | – | – | no |
| 5589 | 8 | 1 | 0 | 0 | – | – | no |
| 5973 | 5 | 1 | 0 | 0 | – | – | no |
| 6069 | 5 | 1 | 1 | 3 | 1.05 | – | no |
| 5133 | 4 | 1 | 1 | 2 | −0.39 | – | no |
| 59871 | 2 | 1 | 0 | 0 | – | – | no |
| 6059 | 1 | 1 | 0 | 0 | – | – | no |

(1) 24 of its codas were recorded [after its tag came off](../tag-off/late-codas.md). It does not enter.

Six of the seven entering whales have α below 0. Whale 5722 is at 1.15, on 3 dates. The whales differ a lot (SD about 1.06), so the combined interval is wide.

## Regular codas by clan

Regular: max gap / min gap at most 1.5 ([T-3513's cutoff](../../theories/failed/cross-ocean-coda-final-lengthening.md), applied per coda).

| Clan | Regular codas | Usable dates | α regular | Standard error | α all codas (T-5002) |
| --- | ---: | ---: | ---: | ---: | ---: |
| EC1 | 1627 | 58 | −0.35 | 0.29 | −0.16 |
| EC2 | 806 | 6 | 0.44 | 0.04 | 0.30 |
| FP | 316 | 15 | 1.06 | 0.18 | 0.98 |
| PALI | 338 | 11 | 0.34 | 0.15 | 0.06 |
| PO | 419 | 13 | 0.15 | 0.03 | 0.32 |
| REG | 7541 | 50 | 1.11 | 0.03 | 1.05 |
| RI | 126 | 9 | 0.25 | 0.26 | 0.62 |
| SH | 567 | 32 | 0.75 | 0.11 | 0.64 |
| SI | 268 | 15 | 0.82 | 0.02 | 0.61 |

Seven of nine clans are below 1. **REG (7,541 of the 12,008 regular codas) is at 1.11. In FP compression is not shown (1.06, standard error 0.18, 316 codas).** "Holds" describes the average over clans, not every clan, and not most regular codas.

## Descriptive comparisons, no verdict

Pooled slopes with the same date resampling.

| Codas | Codas used | α (95%) |
| --- | ---: | --- |
| The 7 whales' codas, whale ignored (cells by clan and date) | 1,249 | −0.11 (−0.59 to 0.29) |
| Regular codas inside the 7 whales | 199 | 0.11 (−0.19 to 0.59) |
| Codas that are not regular, S01 and S02 | 13,918 | 0.36 (0.27 to 0.46) |
| S01 label family R (regular) | 2,426 | 0.70 (0.06 to 1.33) |
| S01 label family i (increasing) | 651 | 0.21 (−0.02 to 0.45) |
| S01 label family D (decreasing) | 291 | 1.20 (1.09 to 1.32) |

Fixing the caller changes the slope of the same whales' codas little (−0.11 with the whale ignored, −0.25 inside whales; different cells, so not a paired test). By the annotators' own labels, the R family cannot be told from proportional, and the D family is slightly above it.

## After the score (post hoc)

Added after review. No verdict rests on it. Codas of the seven whales on the dates used above.

| Kind of coda | Codas | Median duration |
| --- | ---: | ---: |
| `1+1+3` (5 clicks) | 532 | 1.19 s |
| Other 5-click codas | 243 | 0.34 s |
| Other codas of 6 or more clicks | 263 | 0.70 s |

The common `1+1+3` is much slower than the longer codas, which pulls the slope below zero. Without it (565 codas, 21 dates):

| Whale | 5151 | 5560 | 5722 | 5727 | 5979 | 6035 | 6058 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| α without `1+1+3` | −0.09 | 0.22 | 1.17 | 0.65 | 0.43 | 0.31 | 0.04 |

Random-effects α 0.39 (95% −0.20 to 0.97), pooled 0.44 (0.14 to 0.72), leave-one-whale-out 0.17 to 0.47. The planned rule would still read Holds, by a narrow margin on the first interval. Other types are still mixed in these codas.

## What the test could detect

Made-up durations on the real counts, 1,000 worlds per row. [power.csv](power.csv), run before the score, gave groups a spread (SD) of at most 0.2. The observed spread is about 1.06 for whales and 0.41 for clans, so [power_post_hoc.csv](power_post_hoc.csv) (post hoc) uses those. Share of worlds reading Holds:

| True α | A, planned spread | A, spread 1.06 (post hoc) | B, planned spread | B, spread 0.41 (post hoc) |
| ---: | --- | --- | --- | --- |
| 1 | 1 to 3% | 2% | 1 to 2% | 2% |
| 0.5 | 88 to 100% | 15 to 17% | over 99% | 83 to 85% |
| 0 | 100% | 48 to 49% | 100% | 100% |

**The planned 88 to 100% does not apply to these whales.**

## What this cannot show

- **A law of coda production.** Inside a whale a mix of call types gives a low slope by itself. Regular codas are a mix too: EC1's 1,627 regular codas are mostly 5R1 (788), 4R2 (298) and 5R2 (238), with α −0.35, so a slope there can also come from types.
- **Replication.** These recordings and clan slopes were seen before; [T-1298](../../theories/current/longer-faster.md) had the flat Regular clan. Dates of one social unit are not independent.
- **Marking errors.** A missed inner click pushes α down ([T-1554](../../theories/current/missed-click-slope.md)). Not screened here.
- Nothing about meaning, intent or listeners.

## How to repeat

Python 3.11+ with numpy (used: numpy 2.6.0). Put the two tables outside the checkout in `$D`.

```sh
A="--s01 $D/DominicaCodas.csv --s02 $D/pacific_coda_data.csv"
python3 -I experiments/allometry-within-whales/score.py $A --out "$D/out" --power
python3 -I experiments/allometry-within-whales/score.py $A --out "$D/out"
python3 -I experiments/allometry-within-whales/check.py $A
```

Then run the post hoc part:

```sh
python3 -I experiments/allometry-within-whales/post_hoc.py $A --out "$D/out"
```

`check.py` prints `match: N values, A HOLDS, B HOLDS`. The score stops unless T-5002's nine clan counts and slopes are reproduced first. `check.py` was written from the plan by the same agent, does not import the scorer and does not redo the simulations. Fixed after the score: the scorer's output had overwritten the per-group table with a list of names (one key renamed), and the checker counted codas of dates with one click count (now the effective dates only, as the plan says). No α, interval or verdict changed.

| Input | SHA-256 |
| --- | --- |
| `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` |
| `tools/coda-pairs.csv` | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |

## Credit

- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), with Project CETI and the Dominica Sperm Whale Project.
- [S02](../../SOURCES.md#s02-pacific-codas): Hersh and colleagues and the Pacific field teams.
- Earlier studies: [T-5002](../../theories/current/coda-duration-allometry.md), [T-1298](../../theories/current/longer-faster.md), [T-1489](../../theories/current/longer-faster-caribbean.md), [T-5492](../watkins-opening-gap-test/README.md), the [coda pair list](../../tools/coda-pairs.md). The Menzerath framing follows Youngblood (2025) and Bond (2026) as cited in [T-1298's plan](../longer-faster-plan.md).

No source rows are included.
