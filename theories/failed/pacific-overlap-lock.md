# Two-whale physical overlap lock (`dt == 0 s` vs `dt == 1 s`) on Pacific timed codas (T-4488, `FAIL` pre-registered / post-hoc simultaneous match note)

**Pre-registered verdict: `FAIL` against frozen gates (`ccfa838f60`).** Causal jump from `dt == 0 s` to `dt == 1 s` did not occur (`paired dt1 - dt0 = -0.0143`, 95% CI `[-0.0701, +0.0392]`), and the frozen `<= 10 ms` near-duplicate filter on `dt == 0 s` grazed zero (`+0.0411`, 95% CI `[-0.0028, +0.0892]`).

**Key post-hoc finding (explicitly separate from the failed pre-registered verdict):** Same-second Pacific annotations (`dt == 0 s`, caller identity left open) match coda type far above session chance (`+0.0579 [+0.0137, +0.1057]`, `LOYO = [+0.0410, +0.0805]`, `26/43` days positive) and far above Dominica's true cross-whale rate (`-0.1264`). Post-hoc diagnostics show `0 / 1,325` pairs within `2 ms`, higher `<= 10 ms` and `<= 20 ms` matching rates than codas `61-300 s` apart (`10.4% / 48.4%` vs `8.7% / 38.6%`), `+0.1401` excess conditional on `same_nclicks` (`0.630` vs `0.490`, `n = 706`), and positive `Duration` correlation (`r = +0.1902`) even across **different click counts** (`n = 619` pairs; caller identity remains open because a missed click or click-sorting error can still align a shorter annotation onto a longer one, seen in `67` of the `619` pairs within `15 ms` under a common shift).

- **Accountable owner:** `@kirill-developer` (scripted execution and checks with Antigravity).
- **Plan (frozen before downloading `S02`):** [plan.md](../../experiments/pacific-overlap-lock/plan.md) (`ccfa838f60`).
- **Artifacts (derived aggregates only, zero raw coda rows redistributed):** [score.py](../../experiments/pacific-overlap-lock/score.py) · [recount.py](../../experiments/pacific-overlap-lock/recount.py) · [pacific_days.csv](../../experiments/pacific-overlap-lock/pacific_days.csv) · [dominica_benchmark.csv](../../experiments/pacific-overlap-lock/dominica_benchmark.csv) · [results.txt](../../experiments/pacific-overlap-lock/results.txt).
- **Sources:** [S02 Pacific codas](../../SOURCES.md#s02-pacific-codas) (SHA-256 `96bbf264...`), [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403) `times.csv` (`@crimeacs`, SHA-256 `8a3c75b2...`), [S19A](../../SOURCES.md#s19a-retagged-deployment) (SHA-256 `17b37605...`), and [tools/no_answer.py](../../tools/no_answer.py) (`20` `turned` + `20` `family` worlds).
- **Progress bar:** No change (`assets/progress.json` untouched).

## Closest results & why this test differs

- [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403) (`@crimeacs`, `T-4403`) joined `16,219` clock times to `S02` and reported `+0.103` (`+0.083` to `+0.125`) same-type excess at `1-10 s`, rising from `+0.047` at `1-2 s` to `+0.131` at `6-10 s`. It omitted `dt == 0 s` and mixed same-whale self-repetition with cross-whale pairs.
- **Physical impossibility lock:** A single sperm whale cannot emit two codas inside the same second (`Duration ~ 0.7-1.2 s`). On Dominica `S19A` ground truth, `dt == 0 s` is **`100.0%` cross-whale (`595/595`)** and `dt == 1 s` is **`99.2%` cross-whale (`523/531`)**, whereas `dt == 2 s` drops to `79.5%` and `dt == 3 s` drops to `66.8%`.

## Pre-registered Pacific results (`S02` + `#4403` `times.csv`, `10,566` rows, `31` doubled days dropped)

Equal weight per qualifying day, `10,000` day-level bootstrap resamples (`seed = 20261228`).

| Lag / filter | Days | Pairs | Same | Chance `c0` | Excess `[95% CI]` | LOYO range | Days `> 0` |
| --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| **`dt == 0 s` (all, min5)** | 43 | 1,264 | 0.240 | 0.182 | **`+0.0579 [+0.0137, +0.1057]`** | `[+0.0410, +0.0805]` | 26/43 |
| `dt == 0 s` (all, min10) | 31 | 1,177 | 0.254 | 0.192 | `+0.0612 [+0.0232, +0.0995]` | `[+0.0415, +0.0788]` | 21/31 |
| `dt == 0 s` (drop `<= 10 ms`) | 43 | 1,205 | 0.223 | 0.182 | `+0.0411 [-0.0028, +0.0892]` | `[+0.0215, +0.0649]` | 24/43 |
| `dt == 0 s` (drop `<= 20 ms`) | 42 | 1,012 | 0.158 | 0.178 | `-0.0194 [-0.0581, +0.0254]` | `[-0.0396, -0.0026]` | 12/42 |
| `dt == 0 s` (diff `ncl` or `> 50 ms`) | 42 | 910 | 0.115 | 0.178 | `-0.0634 [-0.1029, -0.0169]` | `[-0.0854, -0.0509]` | 6/42 |
| **`dt == 1 s` (min5)** | 46 | 1,681 | 0.220 | 0.179 | **`+0.0420 [+0.0022, +0.0845]`** | `[+0.0213, +0.0581]` | 28/46 |
| `dt == 2 s` (min5) | 36 | 1,166 | 0.235 | 0.181 | `+0.0537 [+0.0144, +0.0952]` | `[+0.0356, +0.0722]` | 23/36 |
| `dt = 3-5 s` (min5) | 68 | 3,444 | 0.294 | 0.187 | `+0.1072 [+0.0805, +0.1341]` | `[+0.0830, +0.1232]` | 58/68 |
| `dt = 6-10 s` (min5) | 49 | 1,194 | 0.315 | 0.191 | `+0.1238 [+0.0852, +0.1633]` | `[+0.1111, +0.1361]` | 39/49 |
| `dt = 1-10 s` (`#4403` check) | 58 | 7,476 | 0.282 | 0.180 | `+0.1026 [+0.0823, +0.1241]` | `[+0.0858, +0.1126]` | 54/58 |
| All pairs `61-300 s` (min20) | 65 | 247,160 | 0.146 | 0.172 | `-0.0258 [-0.0372, -0.0153]` | `[-0.0292, -0.0201]` | 11/65 |

- **Paired same-day causal jump tests:**
  - `dt1 - dt0` (`40` days): **`-0.0143 [-0.0701, +0.0392]`**, `LOYO_min = -0.0280`, `21/40` days `> 0`.
  - `dt2 - dt0` (`30` days): `-0.0180 [-0.0892, +0.0567]`, `LOYO_min = -0.0450`, `11/30` days `> 0`.
  - `dt1 - dt0_10ms` (`40` days): `-0.0006 [-0.0562, +0.0541]`, `LOYO_min = -0.0186`, `23/40` days `> 0`.
- **Clan splits (`>= 5` pairs/day):** `SI` `s0 = +0.1060` (`11 d`), `s1 = +0.1153` (`11 d`), `s3_10 = +0.0884` (`12 d`); `REG` `s0 = +0.0374` (`22 d`), `s1 = -0.0053` (`22 d`), `s3_10 = +0.0996` (`33 d`); `FP` `s0 = +0.1462` (`3 d`), `s1 = +0.1611` (`3 d`), `s3_10 = +0.2720` (`4 d`); `SH` `s0 = -0.0314` (`3 d`), `s1 = +0.0503` (`4 d`), `s3_10 = +0.1916` (`7 d`).
- **Continuous within-session demeaned `Duration` correlation:** `s0` pooled **`+0.2923`** (`day_mean = +0.2849`, `43 d`), `s1` `+0.0978` (`33 d`), `s2` `+0.0585` (`25 d`), `s3_10` `+0.2012` (`68 d`), `far 61-300 s` `-0.0008` (`66 d`).

## Dominica `S19A` ground-truth vs `tools/no_answer.py` (`20` `turned` + `20` `family` worlds)

| Bin | Real (tags, pairs) | Turned20 mean `[max]` | Family20 mean `[max]` | Beat T / F |
| --- | ---: | --- | --- | :---: |
| `all_s0` (`dt == 0 s`, vs `c0`) | `-0.1264` (21 t, 595 p) | `-0.0917 [-0.0389]` | `-0.1135 [-0.0789]` | 2/20 / 6/20 |
| `all_s1` (`dt == 1 s`, vs `c0`) | `-0.1055` (20 t, 531 p) | `-0.1096 [-0.0617]` | `-0.1246 [-0.0700]` | 12/20 / 17/20 |
| `all_s2` (`dt == 2 s`, vs `c0`) | `-0.0435` (12 t, 231 p) | `-0.0886 [-0.0020]` | `-0.0942 [-0.0310]` | 17/20 / 19/20 |
| `all_s3_10` (`3-10 s`, vs `c0`) | `+0.0731` (22 t, 2,177 p) | `+0.0574 [+0.0779]` | `+0.0921 [+0.1064]` | 19/20 / 0/20 |
| `same_1_10` (self-repeat) | `+0.1706` (22 t, 1,297 p) | `+0.1675 [+0.1858]` | `+0.2248 [+0.2537]` | 11/20 / 0/20 |
| `x_0_1_xcross` (vs `c_cross`) | `-0.0232` (21 t, 984 p) | `-0.0060 [+0.0230]` | `+0.0084 [+0.0476]` | 6/20 / 3/20 |
| `x_1_2_xcross` (vs `c_cross`) | `+0.0291` (13 t, 244 p) | `-0.0141 [+0.0830]` | `+0.0059 [+0.0404]` | 18/20 / 17/20 |
| `x_3_10_xcross` (vs `c_cross`) | `+0.0247` (21 t, 814 p) | `-0.0027 [+0.0507]` | `+0.0039 [+0.0575]` | 17/20 / 18/20 |

## Post-hoc diagnostic: why did `drop <= 20 ms` collapse `dt == 0 s`, and is Pacific `dt == 0 s` real?

These checks were added **after** seeing the primary output and do **not** alter the pre-registered `FAIL` verdict:

1. **Duplicate check (`max(abs(dICI))`):** At Pacific `dt == 0 s`, there are **`0 / 1,325` pairs within `0-2 ms`**. Conditional on **same `coda_type` and `nclicks >= 4`**, the fraction of pairs with `max(abs(dICI)) <= 10 ms` / `<= 20 ms` at `dt == 0 s` (`10.4% / 48.4%`, median `21.0 ms`, `n = 374`) is higher than for completely separate same-type codas `61-300 s` apart (`8.7% / 38.6%`, median `24.0 ms`, `n = 75,677`) — not identical, though far from exact duplicates. The pre-registered `<= 20 ms` filter therefore removed roughly half of all same-type pairs, and `diff ncl or > 50 ms` mechanically forced `same_type = 0.000` on `diff ncl` rows (`619 / 1,325`).
2. **Conditional on `same_nclicks` (within-session chance `c_nc`):**

| Lag | Pairs | Same type | `c_nc` | Excess |
| --- | ---: | ---: | ---: | ---: |
| `dt == 0 s` | 706 | 0.630 | 0.490 | **`+0.1401`** |
| `dt == 1 s` | 1,381 | 0.579 | 0.487 | `+0.0919` |
| `dt == 2 s` | 1,455 | 0.641 | 0.485 | `+0.1556` |
| `dt = 3-5 s` | 6,315 | 0.678 | 0.506 | `+0.1719` |
| `dt = 6-10 s` | 8,599 | 0.639 | 0.506 | `+0.1328` |
| `dt = 61-300 s` | 151,709 | 0.516 | 0.493 | `+0.0235` |

3. **Unequal-click-count `Duration` correlation at `dt == 0 s` (caller identity left open):** Same `nclicks` (`n = 706`): **`r = +0.7182`**. Different `nclicks` (`n = 619` pairs): **`r = +0.1902`** (`mean_ICI_r = +0.0644`, vs `-0.1040` at `61-300 s`). Review checks show that different click counts do **not** rule out duplicate marking or click-sorting errors: removing one click from the longer train lets all five or more shorter-train clicks align within `15 ms` under a common shift in **`67 / 619` pairs** (`@DenisSergeevitch`), and peer review (`@sergey-nechaev`) likewise found `51%` vs `26%` (`+25 pp [+19, +32]`) same-second alignment of the shorter train onto the longer (`1 s`: `32%` vs `26%`, `+6 pp`), leaving three explanations open: shared tempo among simultaneous callers, click-sorting errors between overlapping codas, or one coda marked twice with a missed click.

## Verification & claim limits

- **Independent verification:** `python3 -I experiments/pacific-overlap-lock/recount.py` (offline) and `recount.py --data-dir /tmp/w2h_overlap_test` (raw SHA-256 + `75`-day byte-for-day rebuild of `n_s0`, `same_s0`, and post-hoc diagnostics) match `results.txt` to four decimals and print `ALL CHECKS PASS`.
- **Strongest competing explanations left open:**
  1. Even at `dt == 0 s`, **simultaneous excess (`+0.058`, `+0.140` conditional on `same_nclicks`) does NOT prove causal listening**, because `dt == 1 s` (`+0.042`) is no higher than `dt == 0 s` (`paired dt1 - dt0 = -0.0143`). A **shared 10-20 s Pacific chorus state** (especially strong in `SI` clan, `+0.106` at `0 s` and `+0.115` at `1 s`) could drive overall type matching at both lags, though peer review (`@sergey-nechaev`) notes the sharp click-level alignment drop from `0 s` (`+25 pp`) to `1 s` (`+6 pp`) argues against a slow `10-20 s` chorus alone explaining the same-second alignment.
  2. Unlike Dominica `S19A`, `S02` lacks independent caller IDs and raw audio timestamps beyond `1 s` rounding; **caller identity remains open across same-second annotations** (both `same_nclicks` and `diff_nclicks`), because a missed click or click-sorting error can align a shorter annotation onto a longer one (`67 / 619` unequal-count pairs within `15 ms` after dropping one click).
- **Next clean pre-registered test:** Test `same_nclicks`-conditional `coda_type` matching and `diff_nclicks` `Duration` / `mean_ICI` correlation at `dt == 0 s` vs `dt == 1 s` vs `61-300 s` on **fresh independent oceans/archives with sub-second timestamps and raw audio**, explicitly comparing Pacific (`SI`/`REG`) against Dominica's negative `dt == 0 s` contrast.
