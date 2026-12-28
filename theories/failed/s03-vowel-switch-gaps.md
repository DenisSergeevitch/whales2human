# T-3548 · Vowel switches inside codas were not shown to fall in longer gaps or at coda edges

Follow-up to [T-692](../current/hinge.md) · [#3548](https://github.com/DenisSergeevitch/whales2human/pull/3548) · @lebedevilya with Antigravity, corrected with an AI agent · 26 December 2026, corrected 27 December 2026

[Plan](../../experiments/s03-vowel-switch-gaps/plan.md), frozen in `7ca2402b9` before scoring · [results.json](../../experiments/s03-vowel-switch-gaps/results.json) · [Replay](#replay) · Source: Gašper Beguš, [S03](../../SOURCES.md#s03-galapagos-codas)

**Planned verdict: `NULL` for longer gaps (test A) and `NULL` for coda edges (test B).** `NULL` means that the planned bar was missed. It does not show that there is no such pattern.

In S03, a program gave each click of a coda the letter `a` or `i` from its spectrum. A switch is a change of letter from one click to the next. We asked if switches fall in longer gaps, or in the first and last gap of a coda. This is exploratory work on a file that was already used many times, for example in [T-560](prefix-mix.md), [T-639](../current/spectral-step.md), [T-769](../current/dayvoice.md) and the [three studies below](#earlier-work-on-the-same-file). It compares clicks within a coda. It says nothing about listeners.

## Planned results

We used 303 codas with both letters, from 23 dates, with 1469 gaps. The edge test used the 273 codas with four or more clicks. For the comparison, we shuffled the letters inside each coda at random, 999 times. The gaps and the number of each letter stay the same. Each date has equal weight. Intervals come from drawing the dates again 999 times.

Gap rows are in log units (ln). Edge rows are the share of switches at the edge minus the share in inner gaps.

| Measure | Observed | Shuffled mean | Difference | p | 95% interval, observed | 95% interval, difference | Difference without any one date | Dates above 0 |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- | ---: |
| **Gap length, switch minus no switch (test A)** | -0.039 | +0.079 | -0.118 | 0.020 | -0.142 to +0.059 | -0.211 to -0.033 | -0.136 to -0.088 | 8 of 23 |
| Same, last gap left out (guard of test A) | -0.035 | +0.080 | -0.114 | 0.059 | -0.219 to +0.109 | -0.295 to +0.007 | -0.132 to -0.046 | 10 of 23 |
| Gap length, coda mean removed | -0.099 | +0.001 | -0.100 | 0.039 | -0.181 to -0.019 | -0.181 to -0.019 | -0.119 to -0.074 | 6 of 23 |
| Same, last gap left out, 4+ clicks | -0.137 | -0.001 | -0.136 | 0.011 | -0.322 to -0.005 | -0.315 to -0.006 | -0.157 to -0.063 | 8 of 23 |
| **Both edges (test B)** | +0.072 | +0.034 | +0.039 | 0.284 | -0.030 to +0.174 | -0.066 to +0.140 | +0.016 to +0.063 | 14 of 23 |
| First gap only | +0.134 | +0.034 | +0.100 | 0.023 | +0.021 to +0.253 | -0.014 to +0.219 | +0.066 to +0.127 | 13 of 23 |
| Last gap only | +0.010 | +0.033 | -0.023 | 0.600 | -0.091 to +0.110 | -0.126 to +0.080 | -0.049 to +0.001 | 9 of 23 |

| All codas pooled, no date weights | Observed | Shuffled mean | Difference | p |
| --- | ---: | ---: | ---: | ---: |
| Gap length | +0.028 | +0.083 | -0.055 | 0.181 |
| Gap length, last gap left out | +0.043 | +0.076 | -0.033 | 0.479 |
| Gap length, coda mean removed | -0.058 | +0.001 | -0.059 | 0.072 |
| Both edges | +0.072 | +0.038 | +0.034 | 0.205 |

- **Test A.** It needed p < .01, and p < .05 without the last gap. It got p = 0.020 and 0.059. The lean is toward shorter gaps, not longer ones.
- **Test B.** It needed p < .01 for both edges together, and got p = 0.284. This alone makes the verdict `NULL`.
- **First gap.** Its own planned bar was p < .05 and an interval without 0. It passes: p = 0.023, observed +0.021 to +0.253. But shuffled codas already give about +0.034, not 0. The interval of the difference is -0.014 to +0.219 and includes 0. So this is a weak lead.
- **Last gap.** It is long here, as in the Pacific and Mediterranean calls of [T-1762](../current/rhythm-universals.md): 2.028 times the other gaps, pooled over codas of different lengths, and the longest gap in 56.4% of codas. Added after scoring: compared inside each coda, it is 1.67 times the others. We did not find more switches there (difference -0.023, p = 0.600).
- **Pooled switch shares, 4+ clicks.** Both edges 0.4139, first gap 0.4579, last gap 0.3700, inner gaps 0.3418. Short codas have more edge gaps and more switches, so shuffled codas also give an edge excess above 0.

## One odd click or more (added after scoring)

This split was made in review, after the result was known. An odd click is a click with the rarer letter of its coda. We split the codas of test B by the number of odd clicks and used the same shuffles.

| Odd clicks | Codas | Dates | Observed edge excess | Shuffled mean | Difference | p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One | 136 | 22 | +0.220 | +0.045 | +0.176 | 0.002 |
| Two or more | 137 | 23 | -0.039 | +0.031 | -0.070 | 0.164 |

The result of test B is an average of two groups that point in opposite directions. With one odd click, switches are more often at the edges. With two or more, the lean is the other way, but chance can explain it (p = 0.164).

This is no independent confirmation of T-2489. It is the same file, and T-2489 had already found lone odd clicks more often at the ends.

## Earlier work on the same file

The plan missed these three studies.

- [T-692](../current/hinge.md) took the first four clicks when they held exactly one switch. The longest gap found the switch in 20 of 60 cases, the shortest in 23 of 60. By chance it is one in three. That test was inconclusive. It does not contradict our lean toward shorter gaps, on the same recordings.
- Its follow-up, [#2393](../../experiments/reciprocal-spectral-gaps/README.md), compared `a->i` with `i->a` gaps. The difference fell from +0.204 to +0.011 after the usual gap at each place in the coda was removed. So the gap between `a->i` and `i->a` in our table below is not a lead.
- [T-2489](../../experiments/galapagos-edge-labels/README.md) took codas with one odd click. A coda became all one letter after removing an end click in 33.3% of cases, and after removing an inner click in 12.8%.

## What this can miss

To reach p < .01, the difference had to be larger than about 0.09 for the edges and 0.13 in ln gap (added after scoring). A true effect of that size would be missed about half of the time, and a smaller one more often. This covers the p < .01 bar only, not the other conditions of the plan.

Not tested: two whales calling at once, echoes, and a program that reads the letters differently when clicks are close together or at the start of a coda. S03 has no caller names, clans, coda types or sound files, so we cannot separate these from the way a whale makes the coda.

## Corrections of 27 December 2026

The frozen plan stays as it was. It needs these notes.

- It missed T-692, #2393 and T-2489.
- It says "within-caller". S03 does not name callers. The right words are "within-coda".
- It says "exact permutations". They are 999 random shuffles.

The first version of this page, its separate report (now part of this page) and its log row had these errors.

- The title said that switches "do not localize" to longer gaps or coda edges. The tests cannot show that.
- It said that the first gap missed its planned bar of p < .01. The bar was p < .05, and the first gap passed it.
- The log gave 1.540 for the last gap. The value in results.json was and is 2.028.
- It proposed the `a->i` against `i->a` difference as a next test. #2393 had already tested it.
- The check program did not compare the diagnostics, the pooled shares or the table of dates. Now it does.

## Next

On new recordings, test whether the first gap holds more switches than the inner gaps, with codas of one odd click counted apart. The letters must be given without knowing the gaps, the click borders marked independently, and the callers known.

## Other tables

### Direction of the switch

| Step | Gaps | Mean ln gap (geometric mean) | Gaps, last left out | Mean ln gap (geometric mean) |
| --- | ---: | ---: | ---: | ---: |
| `a->a` | `396` | `-2.0490` (`0.1289 s`) | `326` | `-2.1730` (`0.1138 s`) |
| `i->i` | `518` | `-1.9369` (`0.1441 s`) | `402` | `-2.1071` (`0.1216 s`) |
| `a->i` | `276` | `-1.8822` (`0.1523 s`) | `221` | `-1.9723` (`0.1391 s`) |
| `i->a` | `279` | `-2.0317` (`0.1311 s`) | `217` | `-2.2183` (`0.1088 s`) |

### Number of clicks

All values are pooled and observed, without the shuffled mean removed.

| Clicks | Codas | Dates | Switch / other gaps | ln gap | ln gap, last left out | Both edges | First gap | Last gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | `30` | `14` | `34 / 26` | `-0.1971` | `+0.0278` | n/a | n/a | n/a |
| 4 to 5 | `149` | `23` | `235 / 291` | `+0.0006` | `-0.0142` | `+0.0996` | `+0.1197` | `+0.0794` |
| 6 or more | `124` | `20` | `286 / 597` | `-0.0914` | `-0.0404` | `-0.0018` | `+0.0708` | `-0.0744` |

### Each date

The ln gap columns have the shuffled mean removed. The edge columns are as observed.

| Date | Codas (4+ clicks) | Gaps | ln gap | ln gap, last left out | Both edges | First gap | Last gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2023-02-15` | `29` (`23`) | `140` | `+0.0954` | `-0.0253` | `+0.2587` | `+0.2153` | `+0.3022` |
| `2023-02-16` | `16` (`15`) | `88` | `-0.1539` | `-0.0486` | `+0.0893` | `+0.3226` | `-0.1440` |
| `2023-02-17` | `21` (`19`) | `95` | `-0.1921` | `-0.1157` | `-0.1068` | `-0.0804` | `-0.1331` |
| `2023-02-20` | `19` (`18`) | `103` | `+0.1559` | `+0.2546` | `+0.0073` | `-0.0205` | `+0.0350` |
| `2023-02-21` | `12` (`11`) | `58` | `+0.1115` | `+0.2696` | `+0.0267` | `+0.0722` | `-0.0187` |
| `2023-02-22` | `16` (`14`) | `66` | `-0.1118` | `-0.1471` | `+0.1828` | `+0.2185` | `+0.1471` |
| `2023-02-23` | `18` (`17`) | `85` | `-0.1399` | `+0.1093` | `-0.2977` | `-0.2389` | `-0.3565` |
| `2023-03-22` | `14` (`14`) | `87` | `+0.2976` | `+0.0833` | `+0.0708` | `+0.0351` | `+0.1065` |
| `2023-03-23` | `3` (`2`) | `9` | `-0.7760` | `-1.6052` | `-0.5000` | `-0.5000` | `-0.5000` |
| `2023-03-24` | `15` (`15`) | `99` | `-0.4175` | `-0.3865` | `+0.1580` | `+0.3246` | `-0.0087` |
| `2023-04-05` | `5` (`5`) | `31` | `-0.3026` | `-0.1807` | `+0.1238` | `+0.3238` | `-0.0762` |
| `2023-04-08` | `6` (`6`) | `21` | `-0.1070` | `-0.0853` | `+0.5556` | `+0.5556` | `+0.5556` |
| `2023-04-09` | `12` (`12`) | `42` | `+0.1633` | `+0.1198` | `+0.3333` | `+0.2500` | `+0.4167` |
| `2023-04-10` | `15` (`15`) | `72` | `+0.0393` | `+0.0791` | `+0.0429` | `-0.0238` | `+0.1095` |
| `2023-04-11` | `14` (`14`) | `78` | `+0.0233` | `+0.0083` | `+0.1129` | `+0.2200` | `+0.0057` |
| `2023-04-12` | `16` (`13`) | `66` | `-0.3073` | `-0.3391` | `+0.0611` | `+0.2149` | `-0.0928` |
| `2023-04-13` | `13` (`13`) | `74` | `+0.0285` | `+0.0310` | `-0.0881` | `-0.0881` | `-0.0881` |
| `2023-04-29` | `11` (`9`) | `52` | `-0.3065` | `-0.3963` | `+0.0444` | `+0.2111` | `-0.1222` |
| `2023-04-30` | `14` (`11`) | `65` | `-0.1084` | `-0.1625` | `+0.0663` | `-0.0246` | `+0.1572` |
| `2023-05-01` | `5` (`3`) | `24` | `-0.2013` | `-0.0194` | `-0.3333` | `-0.1667` | `-0.5000` |
| `2023-05-02` | `14` (`12`) | `57` | `-0.1710` | `-0.1270` | `+0.0718` | `+0.1552` | `-0.0115` |
| `2023-05-03` | `6` (`3`) | `20` | `-0.3144` | `+0.0011` | `+0.5417` | `+0.8750` | `+0.2083` |
| `2023-05-04` | `9` (`9`) | `37` | `-0.0100` | `+0.0568` | `+0.2398` | `+0.2398` | `+0.2398` |

### Rows left out

Of 687 rows, we dropped 0 with a bad date, 11 with a gap outside 0.015 to 5.0 s or not readable, 2 with fewer than three clicks, 0 with a bad letter string and 5 near copies (same date and click count, all gaps within 2 ms). We left out 133 codas with only `a` and 233 with only `i`, which have no switch. All 303 of the 303 kept codas have the whole-coda label `?`, as in [T-560](prefix-mix.md). The column `mismatchN` is 1 in 166, 2 in 91, 3 in 33, 4 in 7, 5 in 4, 6 in 1, 9 in 1 codas.

## Replay

Python 3.11+, standard library only. Get `codasp.galapagos.20260423.csv` from [S03](../../SOURCES.md#s03-galapagos-codas) (SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`) and put it in `$D/S03`. No step is manual.

```sh
python3 -I experiments/s03-vowel-switch-gaps/score.py --s03 "$D/S03/codasp.galapagos.20260423.csv" --out experiments/s03-vowel-switch-gaps/results.json
python3 -I experiments/s03-vowel-switch-gaps/check.py --s03 "$D/S03/codasp.galapagos.20260423.csv"
python3 -I experiments/s03-vowel-switch-gaps/render_report.py
```

Expect `CHECK PASS (codas=303, dates=23, gap_duration=NULL, edge_localization=NULL)`. The check program shares no code with the scorer, but uses the same rules and the same random seed.
