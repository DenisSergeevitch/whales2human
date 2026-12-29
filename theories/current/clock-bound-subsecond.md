# Do 1-second clock bounds guarantee two different sperm whales? Tested on sub-second Hawaii (`S08`) and Dominica (`S19A`) codas

**Short answer:** Yes for **overlap of the recorded time spans** under the worst-case forced-overlap bound — **not** for two physical whales when echo or duplicate rows survive in the table, and **no** for unforced 1-second clock stamps. Degrading exact sub-second timestamps to 1-second bins across two oceans confirms [#4493](https://github.com/DenisSergeevitch/whales2human/pull/4493)'s theorem (`100.0%` recorded-span overlap precision) **and** confirms its warning: even after `#3074` deduplication, two disputed `S19A` echo-candidate pairs from `T-2524` (0-based rows `3783/3784` and `3785/3786`, durations `> 1 s`, different `Whale` labels) miss the same-second bin on disjoint phase intervals `[0.5574, 0.6166)` and `[0.2667, 0.3182)`, so every clock origin `φ` keeps at least one disputed pair (`94 + 95 = 189` of `18,300` forced `dt0` pair–phase hits). Without the forced-overlap filter or bearing separation, [#4488](https://github.com/DenisSergeevitch/whales2human/pull/4488)'s Dominica-calibrated 1-second cross-caller lock (`98–100%`) leaks **14.2%** same-bearing pairs in non-forced same-second (`dt_1s == 0`) bins and **30.7%** in consecutive-second (`dt_1s == 1`) bins on Hawaii `S08`.

- **Track / PR:** T-5005 · [@kirill-developer] · [#5005](https://github.com/DenisSergeevitch/whales2human/pull/5005) (scripted execution and independent verification with Antigravity).
- **Plan (frozen before fetching `S19A` or scoring):** [plan.md](../../experiments/clock-bound-subsecond/plan.md) (`7d6b8e0020`).
- **Artifacts & replay:** [experiments/clock-bound-subsecond/README.md](../../experiments/clock-bound-subsecond/README.md) · [results.txt](../../experiments/clock-bound-subsecond/results.txt) · [score.py](../../experiments/clock-bound-subsecond/score.py) · [recount.py](../../experiments/clock-bound-subsecond/recount.py).
- **Sources:** [S08 Hawaiian array](../../SOURCES.md#s08-hawaiian-array) via [T-1539](../../experiments/hawaii-codas-card.md) (`hawaii-codas.csv`, `hawaii-codas-encounters.csv`, `hawaii-codas-noaa-times.csv`) and [T-3086](../../experiments/who-calls-next/details.md) (`known-voices.csv`), [S19A Dominica retagged](../../SOURCES.md#s19a-retagged-deployment) (SHA-256 `17b37605...`), and [T-3074](../../tools/coda-pairs.md) (`tools/coda-pairs.csv`).
- **Progress bar:** No change (`assets/progress.json` and `README.md` untouched). This is a measurement and clock-bound audit, not a listener or meaning claim.

## Closest results & why this test differs

- [#4493](https://github.com/DenisSergeevitch/whales2human/pull/4493) (`T-4493`, `@alitsvin`, [clock-bound.md](clock-bound.md)) proved that on half-open 1-second start bins (`S02` + `#4403`), only `min(D_i, D_j) >= 1.0 s` (`dt_1s == 0`) or `D_i >= 2.0 s` (`dt_1s == 1`) mathematically forces overlap, and asked to *"test these bounds against independent subsecond arrivals and caller annotations before using them to select exchanges."*
- [#4488](https://github.com/DenisSergeevitch/whales2human/pull/4488) (`T-4488`, `@kirill-developer`, [pacific-overlap-lock.md](../failed/pacific-overlap-lock.md)) invoked Dominica `S19A`'s near-100% cross-whale purity at `dt == 0 s` and `1 s` on 1-second-rounded Pacific codas.
- Here we take two independent sub-second archives — Hawaii `S08` (6-channel acoustic bearing, `0.1 ms` timing, **no** coda-type or rhythm claims) and Dominica `S19A` (tag caller labels, deduplicated with `#3074`) — and degrade them across all `100` uniform clock-bin phases `φ ∈ {0.00, 0.01, ..., 0.99} s` (plus unshifted `φ = 0.00 s` in the CSVs).

## Pre-registered gate verdicts (100-phase average)

| Gate | Requirement (`plan.md`) | Observed | Verdict |
| --- | --- | --- | --- |
| **`H1.1` (S08 Tier A)** | `#4493` forced-overlap precision `== 1.000` | `dt0 = 1.0000`, `dt1 = 1.0000` | **PASS** |
| **`H1.1` (S19A dedup)** | `#4493` forced-overlap precision `== 1.000` | `dt0 = 1.0000`, `dt1 = 1.0000` | **PASS** |
| **`H1.2` (S08 Tier A)** | `dt0` true overlap `>= 0.70` and `#4493` recall `< 0.50` | `ov = 0.9702`, `recall = 0.2425` | **PASS** |
| **`H1.2` (S19A dedup)** | `dt0` true overlap `>= 0.70` and `#4493` recall `< 0.50` | `ov = 0.9490`, `recall = 0.3411` | **PASS** |
| **`H1.3` (S08 Tier A)** | `dt1` true overlap `< 0.25` | `ov = 0.4031` (`22.98 / 57.01`) | **FAIL** |
| **`H1.3` (S19A dedup)** | `dt1` true overlap `< 0.25` | `ov = 0.6351` (`338.49 / 532.93`) | **FAIL** |
| **`H2.1` (S08 Tier A)** | Monotonic cross-bearing purity `dt0 > dt1 > dt2 > dt3_10` | `0.8844 > 0.6934 > 0.5255 > 0.3833` | **PASS** |
| **`H2.2` (S08 Tier A)** | `#4493` forced `dt0` cross-bearing purity `>= 0.95` | `0.9724` (leak `0.0276`; echo-proof `0.9562`) | **PASS** |
| **`H2.3` (`#4488` transfer)** | Non-forced `dt0` leak `<= 0.10` **and** `dt1` leak `<= 0.20` | `nf0_leak = 0.1415`, `dt1_leak = 0.3066` | **FAIL** |

- **Why `H1.3` failed (in the opposite direction of fear):** Real consecutive-second pairs overlap **far more often** (`40.3%` in Hawaii `S08`, `63.5%` in Dominica `S19A`) than `#4493`'s worst-case `D_i >= 2.0 s` recall detects (`4.5%` in `S08`, `1.6%` in `S19A`), because typical codas (`0.7–1.2 s`) starting late in second `s` still spill into second `s + 1`.
- **Why `H2.3` failed (qualifying `#4488`):** Same-second purity in Hawaii `S08 Tier A` (`sharp_db >= 12.0`, non-lookahead, excluding `endfire`/`double`/`echo`) is **`97.2%`** when `#4493`-forced (`D_min >= 1.0 s`), **but drops to `85.9%`** when unforced (`D_min < 1.0 s`), **`69.3%`** at `dt_1s == 1`, and **`65.6%` / `43.0%`** once the dominant 19 July encounter (`1706-58`) is removed.
- **Small-`N` and fixed-clock granularity on `H2.2` (`S08 Tier A`):** The pooled `97.24%` (`458 / (458 + 13) = 458 / 471`) across the 100 grid phases comes from **`6` distinct cross-bearing pairs** (`458` hits, three of which form one 3-coda cluster in `1706-58`) and **`1` same-bearing pair** (`13` hits) — `7` distinct resolved pairs on the `0.01 s` grid (plus `2` ambiguous pairs). A 7th continuous-time cross-bearing pair (`2017-07-16`, `dt = 0.9952 s`, `dd = 3.593 ms`) shares a 1-second bin only on `φ ∈ [0.6031, 0.6079)` between grid steps (`0` grid hits), giving `8` distinct resolved pairs across continuous `φ`. On a single fixed clock, purity is `100%` in `87/100` grid phases (`6/6` at `φ = 0.00 s`) and **`5/6` (`83.3%`)** across `13/100` phases (`φ = 0.11..0.23 s`). `H2.2` passes as planned, but the pooled percentage need not hold on a single fixed clock.

## Core comparison: Hawaii `S08` (all tiers) vs Dominica `S19A` (100-phase avg)

| Dataset / Tier | `dt0` true ov (`#4493` recall) | `dt0` forced purity | `dt0` non-forced leak | `dt1` true ov | `dt1` all leak | `dt1` step forced / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **`S08 Tier A`** (`sharp>=12`, `1,150` r, `10` fe) | `0.9702` (`0.2425`) | **`0.9724`** (`3` fe) | `0.1415` (`5` fe) | `0.4031` | `0.3066` | `1.03 / 52.39` |
| `S08 Tier A` (no `1706-58`, `9` fe) | `1.0000` (`0.2836`) | `0.8673` (`2` fe) | `0.4011` (`4` fe) | `0.3818` | `0.5698` | `0.00 / 18.57` |
| `S08 Tier A` echo-proof (`>=3.5 ms`) | `0.9702` (`0.2425`) | `0.9562` (`2` fe) | `0.2362` (`5` fe) | `0.4031` | `0.4510` | `1.03 / 52.39` |
| `S08 Tier A` `sw_only` (5 dev enc) | `0.9519` (`0.3616`) | `0.9309` (`3` fe) | `0.1256` (`4` fe) | `0.3422` | `0.4456` | `0.00 / 26.00` |
| `S08 Tier B` (all clean, `2,329` r, `15` fe) | `0.9144` (`0.1405`) | `0.9823` (`3` fe) | `0.1582` (`8` fe) | `0.3553` | `0.3123` | `6.67 / 166.79` |
| `S08 Tier B` (no `1706-58`, `14` fe) | `0.9212` (`0.1432`) | `0.9444` (`2` fe) | `0.2866` (`7` fe) | `0.3107` | `0.4706` | `3.48 / 81.46` |
| `S08 Tier C` (`likely>=0.5` lookahead) | `0.8756` (`0.2155`) | `1.0000` (`1` fe) | `0.1541` (`3` fe) | `0.4414` | `0.1971` | `0.00 / 27.88` |
| **`S19A` dedup** (`#3074`, `3,479` r, `197` REC) | `0.9490` (`0.3411`) | **`1.0000`** | `0.0000` | `0.6351` | `0.0191` | `3.79 / 481.61` |
| `S19A` raw (`3,933` r, `233` REC) | `0.9445` (`0.3565`) | `1.0000` | `0.0000` | `0.6362` | `0.0185` | `3.79 / 523.65` |

- **Equal-`field_encounter` means (`S08 Tier A`):** `dt0_all = 0.6885` (`5` fe), `dt0_forced = 0.6667` (`3` fe), `dt0_nonforced = 0.6966` (`5` fe), `dt1_all = 0.3504` (`8` fe), `dt2 = 0.2758` (`7` fe), `dt3_10 = 0.1653` (`8` fe). Encounter heterogeneity is large; one encounter (`1706-58`, 19 July) drives much of the pooled cross-bearing purity.
- **Note on `S19A` `Duration` sanity check:** `|Duration - sum(ICI)|` median is `0.00000 s` (max `6.95000 s` on a flagged edge row; `0` invalid rows dropped).

## Continuous minimum-pause distributions (`gap = start_j - end_i`, `dt < 10 s`)

| Dataset | Group | Pairs | `min` (s) | `p01` (s) | `p05` (s) | `p10` (s) | `p25` (s) | `median` (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S08 Tier A` | `same_dir` | 570 | `-0.7980` | `+0.4224` | `+0.9970` | `+1.6875` | `+3.0814` | `+4.2118` |
| `S08 Tier A` | `cross_dir` | 418 | `-1.4972` | `-1.1114` | `-0.4150` | `+0.3321` | `+1.7731` | `+4.3659` |
| `S08 Tier B` | `same_dir` | 1,366 | `-1.5862` | `+0.2092` | `+0.6714` | `+1.1611` | `+2.5531` | `+4.1024` |
| `S08 Tier C` (lookahead) | `same_dir` | 408 | `-0.7980` | `+0.6211` | `+1.5962` | `+2.5721` | `+3.4324` | `+4.3286` |
| `S19A` dedup | same `Whale` | 4,681 | **`+0.8081`** | `+1.3022` | `+2.2474` | `+2.5593` | `+3.1281` | `+4.6273` |
| `S19A` dedup | diff `Whale` | 5,785 | `-2.3118` | `-1.1423` | `-0.7688` | `-0.4500` | `+1.8125` | `+3.7637` |

- **Why are there `4 / 40` `same_dir` overlapping (`gap < 0`) pairs in `S08 Tier A`? (Post-hoc inspection of all 4 rows):**
  1. `2017-07-19` (`1706-58`): `dt = 0.2053 s`, `gap = -0.5594 s`, `dd = 0.207 ms`, `D = (0.765, 0.767)`, `ncl = (5, 4)`, `likely = (0.23, 0.34)` — near-identical duration with 1 dropped click (`voice = NaN`).
  2. `2017-08-19-168` (`1706-168`): `dt = 0.0600 s`, `gap = -0.7980 s`, `dd = 0.333 ms`, `D = (0.858, 1.507)`, `ncl = (6, 10)`, `likely = (0.76, 0.62)`, **`voice_alike = +0.447`** (the only `same_dir` `dt < 1 s` pair with voices; intermediate between same-whale `~0.8` and different-whale `~0.08`, consistent with either a split/partially merged row or two whales aligned within `0.33 ms`).
  3. `2017-10-28` (`1705-264`, `many` whales): `dt = 0.4852 s`, `gap = -0.0744 s`, `dd = 0.239 ms`, `D = (0.560, 0.604)`, `ncl = (4, 4)`, `likely = (0.05, 0.11)`.
  4. `2017-10-28` (`1705-264`, `many` whales): `dt = 0.8752 s`, `gap = -0.7202 s`, `dd = 0.286 ms`, `D = (1.595, 1.154)`, `ncl = (8, 6)`, `likely = (0.06, 0.07)` — the **only** `#4493`-forced-overlap `same_dir` pair in all of `Tier A`.

## Independent click-multipulse voice cross-check (`known-voices.csv`, `#3086`)

Exact 4-decimal join matched **`1,089 / 1,089`** rows. Median `alike(O, E, i, j)` across 100-phase bins (`S08 Tier A`):
- **`dt0`:** `same_dir = 0.447` (`n = 94` phase-pair hits, from the single `2017-08-19-168` pair above) vs `cross_dir = 0.058` (`n = 1,338`).
- **`dt1`:** `same_dir = 0.232` (`n = 807`) vs `cross_dir = 0.061` (`n = 2,457`).
- **`dt10_300`:** `same_dir = 0.202` (`n = 1,494`) vs `cross_dir = 0.088` (`n = 5,304`).

## Secondary caveated check (`S4` — coarse `Duration` only; NOT a rhythm claim)

Per [hawaii-codas-card.md](../../experiments/hawaii-codas-card.md), `hawaii-codas.csv` drops or adds clicks and must **not** be used for coda types or rhythm claims. Strictly as a coarse comparison alongside `#4488`'s Pacific `dt == 0 s` `Duration` correlation (`+0.2923`):
- **`S08 Tier A` (`cross_dir >= 1.0 ms`):** `dt ∈ [0, 1) s` (`n = 35`) `dur_r = +0.292`, `same_nclicks = 0.171` | `[1, 2) s` (`n = 37`) `dur_r = +0.025` | `[10, 300) s` (`n = 10,528`) `dur_r = +0.049`.
- **`S08 Tier A` (`echo_proof >= 3.5 ms`):** `dt ∈ [0, 1) s` (`n = 19`) `dur_r = +0.548` | `[1, 2) s` (`n = 23`) `dur_r = +0.113` | `[10, 300) s` (`n = 6,820`) `dur_r = +0.042`.
- **`S08 Tier B` (`cross_dir >= 1.0 ms`, includes weaker detections):** `dt ∈ [0, 1) s` (`n = 107`) `dur_r = +0.124` | `[1, 2) s` (`n = 112`) `dur_r = -0.035` | `[10, 300) s` (`n = 33,019`) `dur_r = +0.013`.
- Because `n` is small (`19–35` in `Tier A`) and mostly inside `1706-58`, this is exploratory context only and establishes neither tempo copying nor communication.

## Limits & what comes next

1. **Bearing is not caller ID:** Two whales swimming side-by-side along the same towed-array bearing (`<= 0.40 ms`) count as `same_dir` here, and detector splits/unflagged echoes (`likely < 0.11` on `2017-10-28`) can create apparent same-bearing overlaps.
2. **Encounter concentration:** `1706-58` (19 July) accounts for most pooled `cross_dir` pairs in `Tier A` (`no_1706_58` leaves only `6.91` `dt0` pairs and `1.96` forced pairs).
3. **`S19A` overlap caveat (`T-2524`):** Among overlapping Dominica pairs, ~1-in-5 share one click across rows and 5 are echoes listed as another whale ([second-voice.md](second-voice.md#what-is-wrong-in-the-table)). Even after `#3074` deduplication, two of those disputed echo-candidate pairs in `sw133b001_5186` survive and satisfy `D_min >= 1.0 s` with different `Whale` labels (`3/2`): zero-based data rows `3783/3784` (durations `1.2863/1.2839 s`) and `3785/3786` (durations `1.2855/1.2826 s`). Under `floor(start + φ)`, `3783/3784` misses the same-second bin only for `φ ∈ [0.5574, 0.6166)` and `3785/3786` only for `φ ∈ [0.2667, 0.3182)` — disjoint intervals, so **every clock origin `φ` retains at least one disputed pair**, contributing `94 + 95 = 189` of `18,300` forced `dt0` pair–phase hits on the 100-point grid. Whether either is truly an echo remains open.
4. **Practical rule going forward:** Scope the `100%` guarantee strictly to **overlap of the recorded spans** (not guaranteed two physical whales). When selecting candidate cross-caller pairs from 1-second-rounded tables (such as `S02` + `#4403`), **use `#4493`'s exact forced-overlap bound (`min(D_i, D_j) >= 1.0 s` at `dt_1s == 0`, or `D_i >= 2.0 s` at `dt_1s == 1`)** rather than Dominica's unforced `dt_1s <= 1` rule — trading recall (`24–34%` at `dt0`) for `100%` recorded-span overlap precision. Turning span overlap into two distinct physical callers still depends on table cleanliness against echoes/duplicates (such as `T-2524` rows `3783/3784` and `3785/3786`), and on small samples a single fixed clock can fall below the 100-phase pooled rate (`5/6 = 83.3%` at `φ = 0.11..0.23 s` on `S08 Tier A`). Raw-audio inspection of the 4 `S08 Tier A` `same_dir` overlapping pairs (especially `2017-08-19-168`) would cleanly separate aligned neighboring whales from detector splits/echoes.

## Verification

- `python3 -I experiments/clock-bound-subsecond/recount.py --s19a <retag.csv>`: **`ALL CHECKS PASS (108 independent checks verified incl. S19A)`**.
- `python3 -I experiments/clock-bound-subsecond/recount.py --offline`: **`ALL CHECKS PASS (72 independent checks verified offline S08)`**.
