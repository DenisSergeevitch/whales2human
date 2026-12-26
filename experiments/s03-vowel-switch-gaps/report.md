# Within-Coda Vowel-Switch Localization Across Rhythm Gaps in 2023 Galápagos Codas (`S03`)

- **Verdict:** **`NULL`** on both pre-registered hypotheses (`gap_duration = NULL`, `edge_localization = NULL`).
- **Status:** Exploratory reanalysis of a familiar public catalogue ([S03](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš 2026; previously analyzed in [T-560](../../theories/failed/prefix-mix.md), [T-639](../../theories/current/spectral-step.md), and [T-769](../../theories/current/dayvoice.md)). Describes within-caller acoustic/timing co-occurrence, not receiver behavior.
- **Label caveat:** Per-click `a`/`i` codes in `autovpkcodastr` are **auto-classified spectral vowel labels**, not ground-truth vocal-tract measurements.
- **Frozen plan:** Pre-registered and frozen in [plan.md](plan.md) at commit `7ca2402b9` before writing or running any scoring code.
- **Summary note:** [theories/failed/s03-vowel-switch-gaps.md](../../theories/failed/s03-vowel-switch-gaps.md).
- **Owner:** @lebedevilya with Antigravity · 2026-12-26.

## Question

In mixed-vowel codas from `S03` (`len(autovpkcodastr) == nClicks >= 3`, both `a` and `i` present, `0.015 <= ICI <= 5.0 s`, within-`(date, nClicks)` `<= 2 ms` deduplication), do click-to-click vowel switches (`s[k] != s[k+1]`) occur:

1. Across **longer inter-click intervals** (`mean(ln ICI_switch) - mean(ln ICI_nonswitch)`), or
2. At **coda edges** (first/last gap vs interior gaps on `nClicks >= 4` codas),

compared to exact within-coda vowel-string permutations (`999` draws, seed `20261226`), with a **terminal-gap exclusion guard** (dropping `ICI_m` so `T-1762` terminal lengthening cannot confound edge or switch gaps) and equal-date cluster bootstrap 95% CIs?

## Primary & Guard Results (`NULL` on both hypotheses)

Of `687` rows in `S03`, `303` mixed-vowel codas across `23` recording dates (`1469` total gaps; `1166` non-terminal gaps; `273` codas with `nClicks >= 4` across `23` dates) passed all pre-registered filters.

Neither pre-registered hypothesis met its threshold (`p_perm < 0.01` and 95% date-cluster bootstrap CI excluding `0`, plus terminal-gap exclusion guard `p_perm < 0.05` and CI excluding `0`). After accounting for coda-length/composition confounding via exact within-coda permutations, switches lean slightly toward **shorter** gaps—the opposite direction from a long-gap vocal-tract reconfiguration hypothesis:

| Metric | Observed | Perm mean | Perm-adjusted (`obs - perm`) | `p_perm` | Equal-date 95% boot CI (adj / raw) | LODO range (adj) |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| **Equal-date `ln ICI` (full, primary A)** | `-0.038665` | `+0.078975` | **`-0.117641`** | `0.0200` | adj `[-0.211475, -0.032845]` | `[-0.1365, -0.0877]` |
| **Equal-date `ln ICI` (no-last guard)** | `-0.034697` | `+0.079611` | **`-0.114309`** | `0.0590` | adj `[-0.295353, +0.006625]` | `[-0.1316, -0.0464]` |
| Equal-date within-coda centered `ln ICI` (full) | `-0.099041` | `+0.000520` | `-0.099561` | `0.0390` | adj `[-0.181129, -0.018786]` | `[-0.1189, -0.0736]` |
| Equal-date within-coda centered `ln ICI` (no-last, `n>=4`) | `-0.137370` | `-0.001336` | `-0.136034` | `0.0110` | adj `[-0.315064, -0.005691]` | `[-0.1569, -0.0629]` |
| **Equal-date edge excess (primary B, `n>=4`)** | `+0.072227` | `+0.033553` | **`+0.038674`** | `0.2840` | raw `[-0.030097, +0.174066]` | `[+0.0158, +0.0629]` |
| Equal-date opening-edge excess (`ICI_1`, no-last) | `+0.134375` | `+0.034119` | `+0.100256` | `0.0230` | raw `[+0.021203, +0.252999]` | `[+0.0664, +0.1272]` |
| Equal-date closing-edge excess (`ICI_m`) | `+0.010078` | `+0.032987` | `-0.022909` | `0.6000` | raw `[-0.091426, +0.110164]` | `[-0.0489, +0.0011]` |
| Pooled `ln ICI` (full) | `+0.028138` | `+0.082996` | `-0.054858` | `0.1810` | — | — |
| Pooled `ln ICI` (no-last) | `+0.042505` | `+0.075962` | `-0.033457` | `0.4790` | — | — |
| Pooled edge excess (`n>=4`) | `+0.072089` | `+0.038198` | `+0.033891` | `0.2050` | — | — |

### Why exact within-coda permutations matter (composition confound)

- **Raw pooled `ln ICI` flips sign under permutation:** Unadjusted `pooled_lnici_full` is `+0.028138`, which could look weakly positive, but the within-coda permutation null mean is `+0.082996` because shorter codas in `S03` simultaneously have higher marginal switch probabilities and longer mean ICIs. Subtracting the exact null mean gives `-0.054858` (`p = 0.1810`), matching the composition-free within-coda centered metric (`-0.058164`, `p = 0.0720`).
- **Raw edge excess is inflated by short codas:** Pooled switch rates on `nClicks >= 4` codas are `p_edge = 0.4139` (`p_first = 0.4579`, `p_last = 0.3700`) vs `p_int = 0.3418`. However, `n = 4` codas contribute 2 edge gaps per 1 interior gap and have higher switch probabilities than longer codas, generating a positive permutation null mean of `+0.038198` (`+0.033553` equal-date). Relative to that null, overall edge excess is null (`adj = +0.038674`, `p = 0.2840`).
- **Terminal lengthening (`T-1762`) is strong in this subset, yet closing gaps do not attract switches:** In these `303` mixed codas, the final gap `ICI_m` is `2.028x` longer than non-terminal gaps (`diff = +0.7070` in `ln` units; last gap longest in `56.4%` of codas), yet closing-edge switch excess is essentially zero (`obs = +0.010078`, `adj = -0.022909`, `p = 0.6000`).
- **Weak opening-gap / short-gap hint (below pre-registered bar):** Opening gap `ICI_1` shows a nominal switch excess (`obs = +0.134375`, `adj = +0.100256`, `p = 0.0230`, `adj_boot_ci = [-0.0138, +0.2195]`), and within-coda centered non-terminal gaps are slightly shorter on switches (`-0.137370`, `p = 0.0110`). Neither clears the pre-registered `p < 0.01` threshold, and both remain consistent with acoustic/classifier effects at the onset of a coda (e.g., first-click SNR or reverberation overlap at shorter ICIs).

## Secondary Diagnostics & Heterogeneity

### Transition-direction breakdown (geometric mean ICI)

| Transition | Full `n` | Full mean `ln ICI` (geom mean s) | Non-terminal `n` | Non-terminal mean `ln ICI` (geom mean s) |
| --- | ---: | ---: | ---: | ---: |
| `a->a` | `396` | `-2.0490` (`0.1289 s`) | `326` | `-2.1730` (`0.1138 s`) |
| `i->i` | `518` | `-1.9369` (`0.1441 s`) | `402` | `-2.1071` (`0.1216 s`) |
| `a->i` | `276` | `-1.8822` (`0.1523 s`) | `221` | `-1.9723` (`0.1391 s`) |
| `i->a` | `279` | `-2.0317` (`0.1311 s`) | `217` | `-2.2183` (`0.1088 s`) |

### Click-count strata (proxy for coda-type heterogeneity)

`codasp.galapagos.20260423.csv` (`S03`) does **not** include vocal-clan, caller-ID, or coda-type labels, so per-clan and per-type heterogeneity cannot be partitioned directly here and is proxied only by click-count strata and recording-date variation:

| Stratum | Codas | Dates | Switch / Non-switch gaps | Pooled `ln ICI` (full) | Pooled `ln ICI` (no-last) | Pooled edge excess | Pooled first excess | Pooled last excess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `nClicks == 3` | `30` | `14` | `34 / 26` | `-0.1971` | `+0.0278` | — | — | — |
| `4 <= nClicks <= 5` | `149` | `23` | `235 / 291` | `+0.0006` | `-0.0142` | `+0.0996` | `+0.1197` | `+0.0794` |
| `nClicks >= 6` | `124` | `20` | `286 / 597` | `-0.0914` | `-0.0404` | `-0.0018` | `+0.0708` | `-0.0744` |

### Per-date heterogeneity

| Date | Codas (`n>=4`) | Gaps | `ln ICI` full adj | `ln ICI` no-last adj | Edge excess (raw) | First excess (raw) | Last excess (raw) |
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

## Hygiene, Sensitivity & Honest Limitations

- **Row-hygiene accounting (`687` rows):** dropped `0` bad dates, `11` out-of-range/malformed ICIs (`< 0.015 s` or `> 5.0 s`), `2` codas with `< 3` clicks, `0` invalid vowel strings, `5` within-`(date, nClicks)` `<= 2 ms` near-duplicates; excluded `133` pure-`a` and `233` pure-`i` codas; kept **`303` mixed-vowel codas** across `23` dates.
- **Label-column cross-check:** `autovbycoda == '?'` holds for `303/303` kept mixed codas (matching [T-560](../../theories/failed/prefix-mix.md)); `mismatchN` distribution: `1`: `166`, `2`: `91`, `3`: `33`, `4`: `7`, `5`: `4`, `6`: `1`, `9`: `1`.
- **Date sensitivity:** Only `8/23` dates had positive permutation-adjusted `ln ICI` (`10/23` non-terminal; `14/23` for edge excess). Top-3 busiest dates: `2023-02-15` (`29` codas, `adj lnICI=+0.0954`, `edge=+0.2587`), `2023-02-17` (`21` codas, `adj lnICI=-0.1921`, `edge=-0.1068`), `2023-02-20` (`19` codas, `adj lnICI=+0.1559`, `edge=+0.0073`).
- **Reanalysis qualification & honest limitations:** This is an exploratory reanalysis of a familiar 23-date Galápagos public catalogue (`S03`) that lacks vocal-clan, coda-type, and individual caller IDs as well as raw waveforms. Per-click `a`/`i` labels come from an automated spectral classifier (`autovpkcodastr`), not direct vocal-tract measurements. Within `S03`, automatic vowel switches do **not** concentrate across longer rhythm gaps or at coda edges beyond exact within-coda permutation expectations. This does not rule out articulatory-timing coupling in clan-resolved or waveform-verified corpora, nor does it settle whether the weak nominal opening-gap excess (`p = 0.0230`) is a biological onset effect or a first-click SNR/reverberation classifier artifact.
- **Next:** Test whether the weak nominal opening-gap excess (`ICI_1`, `p = 0.0230`) and `a->i` vs `i->a` gap asymmetry replicate on an independent corpus with per-click spectral labels, coda-type/clan annotations, and caller-resolved audio (e.g., Dominica `S58B` paired with waveform SNR/reverberation checks).

## Reproduce

Python 3.11+, standard library only. Obtain `codasp.galapagos.20260423.csv` ([S03](../../SOURCES.md#s03-galapagos-codas), SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`) separately.

```sh
python3 -I experiments/s03-vowel-switch-gaps/score.py \
  --s03 "$D/S03/codasp.galapagos.20260423.csv" \
  --out experiments/s03-vowel-switch-gaps/results.json

python3 -I experiments/s03-vowel-switch-gaps/check.py \
  --s03 "$D/S03/codasp.galapagos.20260423.csv"

python3 -I experiments/s03-vowel-switch-gaps/render_report.py \
  --results experiments/s03-vowel-switch-gaps/results.json \
  --out experiments/s03-vowel-switch-gaps/report.md \
  --summary-out theories/failed/s03-vowel-switch-gaps.md
```
