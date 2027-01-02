# Results: Audit of the T-5592 Single-Microphone Judge (`twice <= 0.5`) Against Four-Microphone SADEON and S-AEON Ground Truth

Date: 2027-01-02
Owner: @antonakulov
Status: **Exploratory methodological audit on already-published repository tables** ([`plan.md`](plan.md) locked in commit `211296ca49` before scoring; full verified output in [`summary.txt`](summary.txt); zero modifications to `plan.md`; the audit script itself makes zero edits to shared project ledgers; does not move the translation progress bar).

## Executive Summary and Locked Verdicts

Using 100% local repository tables (<0.6 MB compressed) from two Atlantic four-microphone archives — **SADEON** (`145` recordings, `4,301` lines; [`SOURCES.md`](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)) and **S-AEON** (`60` recordings, `1,006` lines; [`SOURCES.md`](../../SOURCES.md#s-aeon-aeon-recordings), logged under T-4607) — alongside the four T-5592 single-microphone archives ([**S-MBARC-PS**](../../SOURCES.md#s-mbarc-ps-mbarc-point-sur-raw-audio), [**S-MBARC-ONSLOW**](../../SOURCES.md#s-mbarc-onslow-mbarc-onslow-bay), [**SNEFSC-WATBP**](../../SOURCES.md#snefsc-watbp-nefsc-shelf-break-harp-at-blake-plateau), [**SPIPAN200**](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)), we reproduced [`known.txt`](../california-four/known.txt) and the reported line and half-minute counts for the whale recordings under the two judge rules in [T-5592 (`count.txt`)](../six-regions/new/count.txt), measured separate four-microphone confusion matrices for version 3 (`old`), mended version 4 with 3 mends (`new_3mends`), and a **tabular simulation** of Mend 5 (`no_beat.drop`) on published CSV `twice` values (`new_with_nobeat`, `old_with_nobeat`), evaluated Rogan-Gladen deconvolution across all four T-5592 regions with joint two-sample cluster bootstrap (`B = 10,000`), and analyzed why `twice > 0.5` reduces four-microphone-backed confirmation by `26.26 pp` (`old`) and `25.67 pp` (`new_3mends`) — corresponding to `32.32%` (`224/693`) and `33.56%` (`442/1,317`) of `follow`-passing `four == 1` lines.

| Locked Verdict ([`plan.md`](plan.md) Section 4) | Outcome | Primary Quantitative Basis ([`summary.txt`](summary.txt)) |
| --- | --- | --- |
| **Verdict A (Judge symmetry & circularity)** | **`CIRCULARITY_AND_UNEQUAL_JUDGE_CONFIRMED`** | In our tabular simulation of Mend 5 (`no_beat.drop`) on Atlantic 4-mic CSV values, removing `twice > 0.5` clusters raises `new`'s judge `TPR` by **`+10.85 pp`** (`+2.78` to `+18.37`, `p = 0.00010`) and `FPR` by **`+4.07 pp`** (`+0.71` to `+7.83`, `p = 0.00010`) while leaving `PPV` unchanged (`dPPV = +0.00 pp`). In T-5592, `twice > 0.5` rejects `33.49%` of `follow`-passing `old` lines vs `5.05%` of `new` lines (`+28.44 pp`, `p = 0.00010`). Applying the same tabular `no_beat.drop` simulation symmetrically to `old` removes `468` clean `old` lines (`457` `follow`-passing) and eliminates **`114.8%`** of T-5592's `+15.10 pp` per-line confirmation gap (`73.40%` `old_with_nobeat` vs `71.17%` `new`, **`-2.23 pp`**, 95% CI `-9.64` to `+5.43`, `p = 0.53885`). |
| **Verdict B (Deconvolved precision gain in T-5592)** | **`PRECISION_GAIN_UNVERIFIED_NON_TRANSPORTABLE`** (ALL and all 4 regions) | **All `50 / 50` deconvolution cells** (5 calibration regimes x 2 judge rules x 5 targets) and **all `40 / 40` cluster-sensitivity cells** fail the locked identifiability/transportability gate (`gate = FAIL`), which combines separation (`TPR - FPR >= 0.15`), interior point estimates (`0 <= p_raw <= 1`), and bootstrap out-of-bounds/degeneracy limits (`<= 25%`). Across all 25 `follow + twice` cells for `new`, `p_raw` spans `90.94%-292.12%` with `43.6%-98.9%` of joint draws `> 100%` (in the two primary full-Atlantic regimes `cal_separate_nobeat` and `cal_separate_3mends`, `p_raw` spans `108.25%-292.12%` with `59.6%-98.9%` `> 100%`). All clipped joint 95% CIs (`D > 0`) for `new - old` precision include `0.00 pp`. |
| **Verdict C (Mechanisms of Atlantic `twice > 0.5` true-line loss)** | **H1 `SECONDARY_CONTRIBUTOR`**, **H2 `PRIMARY_DRIVER`**, **H3 `PRIMARY_DRIVER`** (see signed nuance below), **H4 `NOT_SUPPORTED`** (both `old` and `new_3mends`) | Among `four == 1` lines passing `follow >= 0.15`, **`71.9%`** (`161/224`, `old`) and **`75.3%`** (`333/442`, `new_3mends`) of `twice > 0.5` rejections are azimuth-only (`side == 1, answer != 1`), where drop rates are `59.41%` / `52.61%` vs `14.93%` / `15.94%` on strict elevated echoes `answer == 1` (`OR = 8.34` / `5.86`, `p <= 0.00070`). On strict `answer == 1` lines, `twice > 0.5` loss tracks long delays (`>= 250 ms` vs `< 250 ms`), high `ms / (2H/c)` (`Cliff's delta = +0.58` to `+0.60`), `2x` harmonic co-occurrence, and high `lines_within_15s` (`med 9-14` vs `2`), with **no clear evidence of a multi-whale crowding penalty** (`>= 2` vs `== 1` tracked whale shows `+0.11 pp`, 95% CI `-14.59` to `+15.01`, for `new_3mends` and `-10.41 pp`, 95% CI `-27.09` to `+0.71`, for `old`, both CIs crossing `0`). |

**Scope and honest framing:** [T-5592 (`four-regions.md`)](../../discoveries/four-regions.md) already noted openly that its single-microphone judge may favor `new` and that the finding gain depends on `twice <= 0.5`. Our tabular counterfactual does not prove that `new` lacks a true precision advantage; rather, it removes confidence that T-5592's `+15.10 pp` observed confirmation-rate gap reflects higher intrinsic precision. At the same time, after removing `468` clean `old` lines (`457` `follow`-passing) via tabular `no_beat.drop`, `new` retains a large advantage in **judge-confirmed net half-minutes** (after subtracting `+73 ms`): **`1,600` vs `991`** (`1,624 - 24` vs `995 - 4`, **`+61.5%`**, 95% CI `+40.2` to `+90.4`) under `follow + twice <= 0.5`, and **`1,648` vs `1,076`** (`1,679 - 31` vs `1,081 - 5`, **`+53.2%`**, 95% CI `+33.9` to `+78.7`) under `follow`-only. Because `follow`-only carries a `45.7%-55.3%` Atlantic `FPR` (`25.0%-29.4%` on deep SADEON `four`), these judge-confirmed half-minute counts do not guarantee how many extra `new` detections are true echoes without multi-microphone ground truth.

---

## 1. Exact Reproduction of Published `FIND` Counts

All 9 tabular inputs and 2 reference files matched their locked SHA-256 checksums, `known_lines.csv.gz` joined 1-to-1 with `mended/atlantic-lines.csv.gz` (`5,307 / 5,307` rows: `4,301` SADEON + `1,006` S-AEON) with `four == backed(answer, side)` on all `5,307` rows, and we reproduced [`known.txt`](../california-four/known.txt) together with the reported line and half-minute counts for the whale recordings under the two judge rules in [`six-regions/new/count.txt`](../six-regions/new/count.txt) (bootstrap CIs below are recomputed using our own locked seeds in [`plan.md`](plan.md) Section 3.4, which differ slightly from the original `count.txt` seeds):

- **Atlantic 4-mic [`known.txt`](../california-four/known.txt) (`145` SADEON + `60` S-AEON = `205` recordings; `160` recordings with lines across `152` calendar dates and `129` recorder-weeks):**
  - `old` (`1,819` lines, wrong `4.01%`): backed `853` (`81.24%` follow -> `54.98%` follow+twice, `-26.26 pp` TPR drop; `224/693 = 32.32%` of follow-passing lines rejected by `twice > 0.5`); not backed `559` (`55.28%` -> `37.39%`); cannot be asked `407` (`65.85%` -> `44.72%`).
  - `new_3mends` (`3,488` lines, wrong `5.33%`): backed `1,722` (`76.48%` follow -> `50.81%` follow+twice, `-25.67 pp` TPR drop; `442/1,317 = 33.56%` of follow-passing lines rejected by `twice > 0.5`); not backed `933` (`45.98%` -> `36.33%`); cannot be asked `833` (`42.14%` -> `36.97%`).
- **T-5592 [`count.txt`](../six-regions/new/count.txt) `FIND` step (`120` whale recordings, `96` recorder-weeks, `117` calendar dates, `257 / 3,621` ship half-minutes removed):**
  - `follow + twice <= 0.5`: `old` `1,112 / 1,983` (`56.08%`), `new` `2,143 / 3,011` (`71.17%`), gap **`+15.10 pp`** (`+4.45` to `+24.26`); net half-minutes `995 - 18 = 977` vs `1,624 - 24 = 1,600` = **`+63.8%`** (our seed CI `+41.9` to `+94.3`, vs original `count.txt` `+42.2` to `+93.2`).
  - `follow`-only: `old` `1,672 / 1,983` (`84.32%`), `new` `2,257 / 3,011` (`74.96%`), gap **`-9.36 pp`** (`-16.29` to `-1.77`); net half-minutes `1,397 - 20 = 1,377` vs `1,679 - 31 = 1,648` = **`+19.7%`** (our seed CI `-2.0` to `+46.8`, vs original `count.txt` `-1.7` to `+46.0`).
  - With ships retained (`follow + twice`): `old` `1,225 / 2,313` (`52.96%`), `new` `2,486 / 3,580` (`69.44%`), half-minutes `1,081 - 18` vs `1,753 - 32` (`+61.9%`).

---

## 2. Equal-Judge Breakdown, Tabular Mend 5 Simulation, and T-5592 Counterfactual

### 2.1. Tabular Simulation Boundary and the `>= 25 ms` vs `>= 26 ms` Plan Erratum

Two pipeline subtleties must be kept explicit when interpreting `new_with_nobeat` and `old_with_nobeat`:
1. **Tabular simulation on published CSV `twice` values (not an audio-time re-run):** In the live pipeline, [`read_both.py`](../california-four/read_both.py) applies `no_beat.drop` using `no_ticks.sounds` on unrounded floating-point `twice`, whereas [`six-regions/read_here.py`](../six-regions/read_here.py) computes judge `twice` using `finder4.sounds` and rounds CSV output to 3 decimals (so e.g. `0.5004` rounds to `0.500`). In T-5592 clean lines, `1` `old` row (`p_ps02_20070201_004500`, `mid = 140.0`, `ms = 456.0`, `twice = 0.500`, confirmed by the judge with `6` of `7` `±60 s` neighbors `> 0.5`) sits right on the rounding boundary (`1` `new` row also has `twice = 0.500`). Furthermore, observing `0 / 3,580` tabular re-triggers among the already-filtered `new` rows in T-5592 is only a consistency check on surviving rows — it does not prove input parity between `no_ticks.sounds` and `finder4.sounds` or reveal which candidate lines `new` dropped at audio time.
2. **Plan erratum (`>= 26 ms` vs `>= 25 ms`) and sensitivity check:** Frozen [`plan.md`](plan.md) (Section 3.1.5) mistakenly referred to `known_lines.csv.gz` as post-`ms >= 26` (confusing `count4.py`'s `EARLY = 26.0` for `atlantic-minutes` with the actual line filter `EARLY = 25.0` in [`echo-steps/remover.py`](../echo-steps/remover.py), [`echo-version-4/read4.py`](../echo-version-4/read4.py), and [`mended-finder/read41.py`](../mended-finder/read41.py)). In fact, `known_lines.csv.gz` contains **`74` `new` lines with `25.0 <= ms < 26.0`** (`0` for `old`). Our primary tables preserve all `5,307` lines to match `known.txt` exactly; re-running the Atlantic tabular `no_beat.drop` simulation under literal `ms >= 26.0` (`SADEON_MS26_SENS`, `3,414` `new` lines, `460` dropped instead of `466`) gives virtually identical shifts under `follow + twice`: `3m_TPR = 50.66%` -> `nb_TPR = 61.68%` (**`dTPR = +11.03 pp`**, `+2.87` to `+18.60`, `p = 0.00010`) and `3m_FPR = 36.46%` -> `nb_FPR = 40.48%` (**`dFPR = +4.02 pp`**, `+0.72` to `+7.72`, `p = 0.00010`), vs `+10.85 pp` and `+4.07 pp` on all `3,488` lines.

### 2.2. Separate Atlantic 4-Mic Confusion Matrices (152 Calendar-Date Clusters)

| Truth | Judge Rule | Finder Arm | TP | FN | FP | TN | TPR (95% CI) | FPR (95% CI) | PPV | Youden J (95% CI) | Amp `1/J` |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | ---: | --- | ---: |
| `four` | `follow_and_twice` | `old` | 469 | 384 | 209 | 350 | 54.98% (43.87-70.09) | 37.39% (26.46-46.74) | 69.17% | 17.59 pp (0.19-40.68) | 5.68x |
| `four` | `follow_and_twice` | `new_3mends` | 875 | 847 | 339 | 594 | 50.81% (41.65-62.32) | 36.33% (25.90-44.66) | 72.08% | 14.48 pp (0.35-33.19) | 6.91x |
| `four` | `follow_and_twice` | `new_with_nobeat` (sim) | 875 | 544 | 339 | 500 | **61.66%** (53.88-69.85) | **40.41%** (27.30-50.96) | 72.08% | 21.26 pp (7.14-38.23) | 4.70x |
| `four` | `follow_and_twice` | `old_with_nobeat` (sim) | 469 | 215 | 209 | 282 | **68.57%** (59.18-77.87) | **42.57%** (28.24-56.43) | 69.17% | 26.00 pp (11.69-42.41) | 3.85x |
| `four` | `follow_only` | `old` | 693 | 160 | 309 | 250 | 81.24% (70.25-89.58) | 55.28% (38.62-68.97) | 69.16% | 25.97 pp (16.56-39.05) | 3.85x |
| `four` | `follow_only` | `new_3mends` | 1317 | 405 | 429 | 504 | 76.48% (68.12-83.37) | 45.98% (31.81-57.02) | 75.43% | 30.50 pp (21.67-41.38) | 3.28x |
| `four` | `follow_only` | `new_with_nobeat` (sim) | 1023 | 396 | 383 | 456 | 72.09% (64.59-79.00) | 45.65% (31.63-56.87) | 72.76% | 26.44 pp (17.08-38.66) | 3.78x |
| `answer_strict` | `follow_and_twice` | `old` | 359 | 196 | 293 | 499 | 64.68% (53.19-76.40) | 36.99% (30.59-44.04) | 55.06% | 27.69 pp (14.49-40.86) | 3.61x |
| `answer_strict` | `follow_and_twice` | `new_3mends` | 575 | 358 | 580 | 989 | 61.63% (51.84-71.97) | 36.97% (30.52-43.36) | 49.78% | 24.66 pp (14.05-36.73) | 4.05x |
| `answer_strict` | `follow_and_twice` | `new_with_nobeat` (sim) | 575 | 297 | 580 | 666 | 65.94% (56.46-75.46) | **46.55%** (38.41-53.91) | 49.78% | 19.39 pp (9.06-30.93) | 5.16x |

**Exact algebraic property of the tabular filter-judge coupling:** When [`no_beat.py:drop()`](../california-four/no_beat.py) and the judge evaluate the **same** `twice` value, `no_beat.drop` requires strictly `twice > 0.50`, whereas `follow + twice <= 0.50` requires `twice <= 0.50`. Therefore, in a tabular replay on identical `twice` values, `TP` and `FP` are preserved identically (`dPPV = +0.00 pp`), while `FN` and `TN` can only remain unchanged or decrease — so at non-zero denominators, both `TPR = TP / (TP + FN)` and `FPR = FP / (FP + TN)` are **monotonically non-decreasing** (whether either rises strictly depends on whether dropped lines actually occur in `FN` or `TN`). Empirically on the Atlantic 4-mic tables:
- Under `four` + `follow_and_twice`: `new_with_nobeat - new_3mends` raises `dTPR = +10.85 pp` (`+2.78` to `+18.37`, `p = 0.00010`) and `dFPR = +4.07 pp` (`+0.71` to `+7.83`, `p = 0.00010`).
- Under `answer_strict` + `follow_and_twice`: `new_with_nobeat - new_3mends` raises `dFPR` by **`+9.58 pp`** (`+2.76` to `+15.66`, `p = 0.00010`) vs `dTPR = +4.31 pp` (`p = 0.01110`), lowering Youden J by `-5.27 pp` (`-10.52` to `-0.65`) and giving `new_with_nobeat - old` `dFPR = +9.55 pp` (`+1.61` to `+17.86`, `p = 0.01030`).
- Under `four` + `follow_only`, `new_with_nobeat - old` already shows `dTPR = -9.15 pp` (`-14.65` to `-2.36`, `p = 0.00710`) and `dFPR = -9.63 pp` (`-16.09` to `-0.92`, `p = 0.03170`).
- Cluster-unit sensitivity (`129` recorder-weeks and `160` recorder-days) leaves all conclusions unchanged; under `129` recorder-weeks, `Youden J` 95% CIs cross zero for both `old` (`-4.56` to `+43.81 pp`) and `new_3mends` (`-2.63` to `+36.83 pp`).

### 2.3. Tabular T-5592 Symmetric-Filter Counterfactual (`old_with_nobeat` vs `new`)

Applying the tabular `no_beat.drop` simulation to `old` per `(recording, piece)` before ship exclusion removes `648` `old` lines overall and **`468` clean `old` lines** (`457` `follow`-passing, `11` non-`follow`, `0` confirmed under `follow + twice <= 0.5`).

| Region | Published `follow + twice` (`old` vs `new`) | Gap | Tabular `old_with_nobeat` vs `new` (`follow + twice`) | Residual Gap (95% CI; `p_boot`) | Gap Reduction | Tabular `old_with_nobeat` vs `new` (`follow`-only) | Net Judge-Confirmed HM (`new` vs `old_nb`: `follow+twice` / `follow`-only) |
| --- | --- | ---: | --- | --- | ---: | --- | --- |
| **ALL (4 regions)** | 56.08% vs 71.17% | +15.10 pp | **73.40%** (1112/1515) vs 71.17% | **-2.23 pp** (-9.64 to +5.43; p=0.53885) | **114.8%** | 80.20% vs 74.96% (-5.24 pp, p=0.185) | **1,600 vs 991** (+61.5%, +40.2 to +90.4) / **1,648 vs 1,076** (+53.2%, +33.9 to +78.7) |
| American Samoa | 50.90% vs 63.42% | +12.51 pp | 54.34% (282/519) vs 63.42% | +9.08 pp (-1.33 to +15.12; p=0.14289) | 27.4% | 63.58% vs 69.88% (+6.30 pp, p=0.657) | 518 vs 278 (+86.3%) / 552 vs 323 (+70.9%) |
| Blake Plateau | 43.93% vs 78.63% | +34.70 pp | **83.28%** (264/317) vs 78.63% | **-4.65 pp** (-13.56 to +6.75; p=0.35306) | **113.4%** | 90.22% vs 83.52% (-6.70 pp, p=0.019) | 326 vs 226 (+44.2%) / 329 vs 241 (+36.5%) |
| Onslow Bay | 51.18% vs 68.11% | +16.93 pp | **85.39%** (152/178) vs 68.11% | **-17.28 pp** (-33.88 to +2.32; p=0.08009) | **202.0%** | 90.45% vs 70.38% (-20.07 pp, p=0.019) | 299 vs 145 (+106.2%) / 307 vs 154 (+99.4%) |
| Point Sur | 77.97% vs 75.50% | -2.47 pp | **82.63%** (414/501) vs 75.50% | **-7.14 pp** (-13.85 to +0.71; p=0.07389) | -189.1% | 87.43% vs 76.86% (-10.57 pp, p=0.006) | 457 vs 342 (+33.6%) / 460 vs 358 (+28.5%) |

---

## 3. Rogan-Gladen Deconvolution, Uncertainty Decomposition, and Non-Transportability

### 3.1. Within-Atlantic Depth Sensitivity and Unaskable (`four == -1`) Bounds

Even within the Atlantic four-microphone calibration set, judge performance varies sharply with water depth:

| Atlantic Depth Stratum | Truth | Rule | Arm | N1 | N0 | TPR (95% CI) | FPR (95% CI) | Youden J (95% CI) |
| --- | --- | --- | --- | ---: | ---: | --- | --- | --- |
| **Deep (`>= 460 m`, BLE/SAV/WIL)** | `four` | `follow_and_twice` | `old` | 422 | 124 | 64.22% (51.07-77.62) | **20.16%** (8.67-36.67) | **44.06 pp** (26.01-60.83) |
| **Deep (`>= 460 m`, BLE/SAV/WIL)** | `four` | `follow_and_twice` | `new_with_nobeat` | 765 | 233 | 66.54% (56.41-76.28) | **23.61%** (14.28-33.72) | **42.93 pp** (33.34-53.25) |
| **Shallow (`< 300 m`, VAC/HAT/S-AEON)** | `four` | `follow_and_twice` | `old` | 431 | 435 | 45.94% (33.47-72.80) | **42.30%** (29.97-52.47) | **3.64 pp** (-15.61-39.71) |
| **Shallow (`< 300 m`, VAC/HAT/S-AEON)** | `four` | `follow_and_twice` | `new_with_nobeat` | 654 | 606 | 55.96% (44.80-69.08) | **46.86%** (29.76-58.99) | **9.10 pp** (-8.62-33.71) |

Moving from shallow (`212-291 m`) to deep (`460-868 m`) Atlantic deployments lowers `four` `FPR` by **`-19.88` to `-23.26 pp`** (`p = 0.0099-0.0349`) under `follow + twice` (`-22.76` to `-38.91 pp` under `follow`-only) and raises `Youden J` from `2.66-9.10 pp` to `34.92-44.06 pp`.

For the `22%-25%` unaskable lines (`four == -1`: `407/1,819 = 22.37%` `old`, `833/3,488 = 23.88%` `new_3mends`, `764/3,022 = 25.28%` `new_with_nobeat`), we separate two distinct checks (`SADEON_UNASK_SCENARIOS`):
- **Uniform-assignment sensitivity scenarios** (all unaskable lines set to `Y = 1` vs all to `Y = 0`): under `follow + twice`, `Youden J` moves to `14.28 / 14.51 pp` (`old`), `9.97 / 14.18 pp` (`new_3mends`), and `13.79 / 21.30 pp` (`new_with_nobeat`).
- **Exact worst/best Manski bounds for Youden `J = TPR - FPR`** (adversarially assigning `u0` to `Y = 1` and `u1` to `Y = 0` for the minimum, and the reverse for the maximum): under `follow + twice`, **`[-9.26, +36.24] pp`** (`old`), **`[-13.19, +35.02] pp`** (`new_3mends`), and **`[-9.74, +42.32] pp`** (`new_with_nobeat`); under `follow`-only, `[+0.09, +41.46] pp`, `[-0.99, +50.15] pp`, and `[-5.82, +47.13] pp`.

### 3.2. Rogan-Gladen Deconvolution Across T-5592 Regions (`D > 0` for `clip`/`yield`, `D > 0.05` for `raw`/Gate)

Strictly following [`plan.md`](plan.md) Sections 3.3-3.4, clipped estimates (`p_clip`, `d_clip`, `yield_pct`) include all draws with `TPR - FPR > 0.0` (reporting `m_clip` and non-positive exclusions per arm), whereas `raw` quantiles and the OOB/degeneracy gate apply `TPR - FPR > 0.05`. All 50 `DECONV` cells and all 40 `DECONV_CLUSTER_SENS` cells fail the gate (`gate = FAIL`).

| Calibration Regime | Rule | Target | `p_obs` (old, new) | `p_raw` (old, new) | `p_clip` old / new | `d_clip` Joint 95% CI (`D > 0`; `m`) | Target-only CI | Cal-only CI | New % OOB >100% | Gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---: | --- |
| `cal_separate_nobeat` | `follow+twice` | **ALL** | 56.1%, 71.2% | 106.2%, 144.7% | 100.0% / 100.0% | +0.00 pp (+0.00 to +67.19; `m=9760`) | +0.00 to +60.91 | +0.00 to +38.97 | 95.0% | **FAIL** |
| `cal_separate_nobeat` | `follow+twice` | American Samoa | 50.9%, 63.4% | 76.8%, 108.3% | 76.8% / 100.0% | +23.19 pp (-2.65 to +73.48; `m=9760`) | +0.00 to +62.16 | -8.10 to +53.57 | 59.6% | **FAIL** |
| `cal_separate_nobeat` | `follow+twice` | Blake Plateau | 43.9%, 78.6% | 37.2%, 179.8% | 37.2% / 100.0% | +62.84 pp (+0.00 to +100.00; `m=9760`) | +0.00 to +100.00 | +18.77 to +100.00 | 98.9% | **FAIL** |
| `cal_separate_nobeat` | `follow+twice` | Onslow Bay | 51.2%, 68.1% | 78.4%, 130.3% | 78.4% / 100.0% | +21.62 pp (+0.00 to +100.00; `m=9760`) | +0.00 to +100.00 | +0.00 to +56.31 | 75.8% | **FAIL** |
| `cal_separate_nobeat` | `follow+twice` | Point Sur | 78.0%, 75.5% | 230.6%, 165.1% | 100.0% / 100.0% | +0.00 pp (+0.00 to +0.00; `m=9760`) | +0.00 to +0.00 | +0.00 to +0.00 | 97.9% | **FAIL** |
| `cal_separate_3mends` | `follow+twice` | **ALL** | 56.1%, 71.2% | 106.2%, 240.6% | 100.0% / 100.0% | +0.00 pp (+0.00 to +68.47; `m=9654`) | +0.00 to +60.91 | +0.00 to +39.27 | 89.6% | **FAIL** |
| `cal_equal_old` | `follow+twice` | **ALL** | 56.1%, 71.2% | 106.2%, 192.0% | 100.0% / 100.0% | +0.00 pp (+0.00 to +67.36; `m=9762`) | +0.00 to +60.91 | +0.00 to +37.24 | 88.8% | **FAIL** |
| `cal_deep_strict_nobeat` | `follow+twice` | **ALL** | 56.1%, 71.2% | 69.4%, 130.0% | 69.4% / 100.0% | +30.57 pp (+0.00 to +66.86; `m=9992`) | +0.00 to +58.88 | +0.00 to +57.46 | 76.4% | **FAIL** |
| `cal_deep_strict_nobeat` | `follow+twice` | American Samoa | 50.9%, 63.4% | 56.0%, **90.9%** | 56.0% / 90.9% | +34.98 pp (-9.08 to +56.37; `m=9992`) | +0.00 to +44.76 | +0.49 to +56.42 | 43.6% | **FAIL** |
| `cal_separate_nobeat` | `follow_only` | **ALL** | 84.3%, 75.0% | 111.8%, 110.8% | 100.0% / 100.0% | +0.00 pp (-10.45 to +32.94; `m=10000`) | -5.61 to +26.51 | -6.19 to +15.43 | 72.1% | **FAIL** |
| `cal_separate_3mends` | `follow_only` | **ALL** | 84.3%, 75.0% | 111.8%, 95.0% | 100.0% / 95.0% | -4.99 pp (-22.92 to +20.36; `m=10000`) | -18.95 to +14.41 | -18.28 to +1.17 | 40.8% | **FAIL** |
| `cal_equal_old` | `follow_only` | **ALL** | 84.3%, 75.0% | 111.8%, 75.8% | 100.0% / 75.8% | -24.20 pp (-55.81 to +0.00; `m=10000`) | -40.98 to +0.00 | -50.91 to +0.00 | 16.4% | **FAIL** |

- **Cutoff sensitivity (`D > 0` vs `D > 0.05`, `DECONV_D005_SENS` across all 50 cells):** Restricting clipped CIs to `D > 0.05` barely alters the primary `cal_separate_nobeat` ALL `follow+twice` CI (`[+0.00, +66.60 pp; m=9137]` vs `[+0.00, +67.19 pp; m=9760]`); the largest shift occurs in `cal_deep_strict_3mends` ALL `follow_only` (`[-63.64, +4.21 pp; m=9123]` under `D > 0` vs `[-55.35, +4.12 pp; m=7639]` under `D > 0.05`). All `50/50` gate outcomes remain `FAIL`.
- **Cluster-unit sensitivity (`DECONV_CLUSTER_SENS`, 40 rows):** Resampling target calendar dates (ALL `117` and each of the four regions `28/30/29/30` using locked seeds `20270120-20270123`) or Atlantic recorder-weeks (`129`) yields `40/40 FAIL`.
- **Interpreting `gate = FAIL` accurately:** Sample `p_obs_new` exceeds sample Atlantic `TPR_new` in 23 of the 25 `follow + twice` cells (exceptions: American Samoa under `cal_deep_strict_nobeat` where `63.42% < 65.22%`, `p_raw = 90.94%`, and `cal_deep_strict_3mends` where `63.42% < 64.29%`, `p_raw = 97.15%`, both still failing due to `43.6%-47.6%` upper-boundary bootstrap draws). Because both `p_obs` and Atlantic `TPR`/`FPR` are sample estimates with wide date-cluster CIs, `gate = FAIL` shows that Atlantic calibration cannot reliably identify T-5592 true precision — not a deductive proof that every target region's population `TPR` exceeds Atlantic `TPR`.

---

## 4. Physical Map of True-Line Loss Under `twice <= 0.5`

### 4.1. Layer 1 (H1): `four == 1` Decomposition (`answer == 1` vs `side`-Only)

On the Atlantic 4-mic tables, `four == 1` combines `answer == 1` (echo elevated `> 3 deg` above the click) and `side == 1` (same azimuth within `8 deg` only). Separating the two on `follow >= 0.15` lines:

| Atlantic Arm (`follow >= 0.15`) | `four == 1` All (`twice > 0.5` / `follow >= 0.15`) | Strict `answer == 1` | `side`-Only (`four == 1, answer != 1`) | H1 Contrast (`side`-Only minus `answer == 1`) |
| --- | --- | --- | --- | --- |
| `old` (version 3) | 224 / 693 (32.32%) | **63 / 422 (14.93%)** (`6.87%` in beat clusters) | **161 / 271 (59.41%)** (`50.55%` in beat clusters) | **+44.48 pp** (+15.01 to +57.01, `p = 0.00030`, **OR = 8.34**) |
| `new_3mends` | 442 / 1,317 (33.56%) | **109 / 684 (15.94%)** (`8.48%` in beat clusters) | **333 / 633 (52.61%)** (`37.28%` in beat clusters) | **+36.67 pp** (+15.52 to +49.06, `p = 0.00070`, **OR = 5.86**) |

Thus `71.9%` (`161/224`, `old`) and `75.3%` (`333/442`, `new_3mends`) of `four == 1` (`follow >= 0.15`) lines rejected by `twice > 0.5` come from the `side`-only stratum (`158/161` and `326/333` with explicit `answer == 0`). On deep SADEON sites (`>= 460 m`), the `twice > 0.5` rejection rate among strict `answer == 1` (`follow >= 0.15`) lines drops to **`7.09%`** (`18/254`, `old`) and **`7.93%`** (`31/391`, `new_3mends`). Note that `side`-only status is consistent with the hypothesis of horizontal ship/machine beats (as suggested in [`california-four/plan.md`](../california-four/plan.md)), but does not by itself prove ship origin because distant or shallow-angle whale echoes can also fail the vertical elevation check.

### 4.2. Layer 2 (H2-H4): Feature Associations on Strict `answer == 1` (`follow >= 0.15`) Lines

| Feature (Strict `answer == 1`, `follow >= 0.15`) | `old` Dropped (`n=63`) vs Kept (`n=359`) | `old` Effect (95% CI) | `new_3mends` Dropped (`n=109`) vs Kept (`n=575`) | `new_3mends` Effect (95% CI) | Working Hypothesis / Interpretation |
| --- | --- | --- | --- | --- | --- |
| `delay_to_2way = ms / (2 H / c)` | **0.662** vs 0.205 | Cliff's `d = +0.5976` (+0.059 to +0.800, `p=0.025`) | **0.391** vs 0.146 | Cliff's `d = +0.5778` (+0.266 to +0.754, `p=0.0005`) | Consistent with multipath/double-bounce hypothesis (H2) when delay is large relative to `2H/c` |
| Echo delay `ms` (`>= 250 ms` vs `< 250 ms`) | 264.0 vs 149.8 ms; `24.3%` vs `10.5%` | Cliff's `d = +0.3555` (+0.039 to +0.569, `p=0.022`); `>=250` vs `<250`: +13.78 pp (-1.87 to +33.84) | 265.0 vs 97.9 ms; `36.1%` (60/166) vs `9.5%` (49/518) | Cliff's `d = +0.3785` (+0.008 to +0.623, `p=0.047`); **`>=250` vs `<250`:** +26.69 pp (+6.89 to +45.91, `p=0.0011`, **`OR=5.42`**) | Long-delay lines (`>= 250 ms`, vs `< 250 ms`; `< 60 ms` alone is `4.6%` / `9.5%`) suffer highest loss |
| `has_2x_line` (harmonic at `2*ms`) | 50.0% vs 12.2% drop | +37.76 pp (-5.57 to +51.85, `OR=7.17`) | 54.6% vs 12.6% drop | **+41.99 pp** (+13.42 to +59.50, `p=0.0037`, `OR=8.35`) | Co-occurring line at `2*ms` may elevate `over(2) / max(over(1), 0.05)` |
| Shallow depth (`< 300 m` vs `>= 460 m`) | 26.8% vs 7.1% drop | +19.70 pp (-4.46 to +41.98, `OR=4.80`) | 26.6% vs 7.9% drop | +18.69 pp (-4.42 to +37.60, `OR=4.21`) | Nearly 4x point ratio in shallow water, wide date CI from clustered deployments |
| `lines_within_15s` | 9.0 vs 2.0 lines | Cliff's `d = +0.5943` (-0.091 to +0.806) | 14.0 vs 2.0 lines | **Cliff's `d = +0.7132`** (+0.280 to +0.834, `p=0.0045`) | Multi-line combs (`46%-53%` in tabular `no_beat` clusters, `abs_way` med `0.000`) |
| `multi_whale_min >= 2` vs `< 2` | 3.0% (3/100) vs 18.6% (60/322) | **-15.63 pp** (-30.37 to -3.30, `p=0.0035`) | 10.2% (10/98) vs 16.9% (99/586) | -6.69 pp (-20.94 to +8.73, `p=0.401`, CI crosses `0`) | **Confounded by `min_whales_any == 0`:** `< 2` pools `== 1` whale with ungrouped minutes (`143` `old`, `269` `new`) |
| **`>= 2` vs `== 1` tracked whale** (`min_whales_any >= 1`) | **3.0% (3/100) vs 13.4% (24/179)** | -10.41 pp (-27.09 to +0.71, `p=0.094`, `OR=0.20`) | **10.2% (10/98) vs 10.1% (32/317)** | **+0.11 pp** (-14.59 to +15.01, `p=0.944`, `OR=1.01`) | **No clear evidence of a penalty** (wide CI for `new_3mends` cannot exclude an increase); drop rate is highest in `min_whales_any == 0` minutes (`25.17%` `old`, `24.91%` `new`) |
| `click_rate_s` | 0.94 vs 2.81 /s | **Cliff's `d = -0.5403`** (-0.701 to -0.079, `p=0.024`) | 0.94 vs 1.85 /s | Cliff's `d = -0.3340` (-0.528 to +0.100, `p=0.102`) | Opposite sign to crowding hypothesis (lower recording click rate in dropped episodes) |
| `above_ratio` (4-mic vertical purity) | 0.150 vs 0.743 | **Cliff's `d = -0.6767`** (-0.860 to -0.112, `p=0.012`) | 0.229 vs 0.750 | **Cliff's `d = -0.6814`** (-0.825 to -0.268, `p=0.0045`) | Even within `answer == 1`, dropped lines have much lower vertical-pair purity |
| H4 (`track_span_s`, `score`, `follow`, `abs_way`) | 90 vs 65 s; `abs_way` 0.00 vs 0.10 | All 4 H4 CIs cross `0` (`NOT_SUPPORTED`) | 450 vs 330 s; `abs_way` 0.00 vs 0.05 | All 4 H4 CIs cross `0` (`NOT_SUPPORTED`) | Unconditional `Y == 1` checks (`MECH_UNCOND_*`) cover `abs_way` and `follow` only (not `score` or `track_span_s`) and show the same pattern |

*H3 sign note:* Under [`plan.md`](plan.md) Section 4.3's literal unsigned `|Cliff's delta| >= 0.25` rule, `H3` evaluates to `PRIMARY_DRIVER` for both `old` (via negative `click_rate_s = -0.5403`) and `new_3mends` (via positive `lines_within_15s = +0.7132` and `multi_line = +16.88 pp`). Decomposing `min_whales_any` cleanly (`>= 2` vs `== 1` vs `== 0`) shows **no clear evidence of a penalty** in multi-whale minutes (`10.20%` vs `10.09%`, `+0.11 pp`, 95% CI `-14.59` to `+15.01` for `new_3mends`, so an increase cannot be excluded; `3.00%` vs `13.41%` for `old`), while the positive `lines_within_15s` association reflects concurrent line multiplicity across episodes rather than solely ungrouped (`min_whales_any == 0`) minutes.

### 4.3. Cross-Ocean Bridge to T-5592 (`BRIDGE_T5592_SUMMARY` and `BRIDGE_T5592_REG_CONT`)

Among `follow >= 0.15` clean lines in T-5592:
- **`old` (`560 / 1,672 = 33.49%` rejected by `twice > 0.5`):** `457 / 560` (`81.61%`) fall inside tabular `no_beat.drop` clusters (`283/305 = 92.79%` at Blake Plateau, `117/126 = 92.86%` at Onslow Bay, `30/54 = 55.56%` at Point Sur, and `27/75 = 36.00%` at American Samoa). Out of the `560` rejected `old` lines, `253` have a `2x` or `0.5x` harmonic neighbor (`245/560` are both in a `no_beat` cluster and harmonic), and `97/560` additionally have exact `way == 0.0`.
- **`new` (`114 / 2,257 = 5.05%` rejected by `twice > 0.5`):** Rejection is highest at **American Samoa (`9.25%`, `59/638`)**, followed by Blake Plateau (`5.86%`, `30/512`), Onslow Bay (`3.22%`, `12/373`), and Point Sur (`1.77%`, `13/734`). Although `0 / 114` satisfy BOTH the minimum count (`>= 3`) and `>= 50%` cluster-density requirements of `no_beat.drop`, these `114` lines are **not** all isolated: **`62 / 114`** have at least one other `twice > 0.5` line within `±60 s` in the same `(recording, piece)`, **`32 / 114`** have `>= 3` such lines including themselves (remaining below the `50%` density cut), and **`52 / 114`** are strictly isolated (`nb_bad_60s == 1`; at American Samoa, `29/59` isolated, `30/59` with `>= 2`, `10/59` with `>= 3`). Across ALL T-5592 `new` lines, `twice > 0.5` rejections associate with longer delays (`251.3` vs `111.4 ms`, `Cliff's delta = +0.4226`, CI `+0.283` to `+0.553`), higher `delay_to_2way` (`0.217` vs `0.091`, `+0.4508`), higher 6 dB sound density (`sounds = 1,606` vs `873`, `in_30s = 791` vs `412`, `+0.424` to `+0.428`), shorter tracks (`30 s` vs `120 s`, `-0.3711`), and `has_2x_line` (`44.83%` vs `4.53%`, `+40.29 pp`) — patterns compatible with hypotheses of long-delay multipath reflections and denominator dilution in `over(2) / max(over(1), 0.05)`, though unverified without multi-microphone audio at those sites.

### 4.4. Practical Hypotheses and Design Suggestions for `Hear`

1. **Decouple evaluation from filtering:** Avoid judging two finders on a criterion (`twice <= 0.5`) that only one finder applies internally. For single-microphone audits, run any post-filter symmetrically before judging, and separate per-line confirmation rate from half-minute yield.
2. **Test narrower, hypothesis-driven beat rejection on 4-mic audio:** Rather than penalizing every `twice > 0.5` line equally (including long-delay `>= 250 ms` deep-water whale echoes), future audio-level experiments can test gating beat rejection on cluster density, harmonic spacing, and drift stability while measuring true recall/precision directly on 4-mic data (our tabular counts above measure only overlap on `old`'s `560` rejected lines, not true machine-beat recall).
3. **Require multi-microphone ground truth for deep-ocean precision claims:** Atlantic shallow-plus-slope calibration (`212-868 m`) does not transport reliably to deep single-microphone sites (`750-1,412 m`).

---

## 5. Honest Boundaries, Plan-to-Code Notes, and Verification

- **Exploratory audit on published tables:** All source tables were already public before [`plan.md`](plan.md) was locked; this audit does not constitute an independent field test and leaves the translation progress bar unchanged.
- **Explicit disclosure of plan-to-code notes (with frozen [`plan.md`](plan.md) untouched):**
  1. `plan.md` Section 3.1.5 stated `post-ms >= 26`; actual T-4607/T-5021/T-5592 code uses `EARLY = 25.0 ms` (`74` `new` rows `< 26 ms` in `known_lines.csv.gz`). Primary tables keep all `5,307` rows matching `known.txt`, and `SADEON_MS26_SENS` reports the literal `>= 26 ms` sensitivity.
  2. `DECONV_CLUSTER_SENS` runs all 40 cluster-unit sensitivity combinations (ALL + 4 regions x 2 rules x `tgt_cal_dates` and `cal_rec_weeks_129`) on the two primary full-Atlantic regimes (`cal_separate_nobeat`, `cal_separate_3mends`), and `DECONV_D005_SENS` covers all 50 primary cells.
  3. Unconditional `Y == 1` feature checks (`MECH_UNCOND_BIN`, `MECH_UNCOND_CONT`) evaluate a core subset of 5 binary and 7 continuous covariates across both `four == 1` and `answer == 1`; per-region T-5592 bridge (`BRIDGE_T5592_REG_CONT`) reports medians and point Cliff's delta across all 9 continuous features (with week-cluster CIs on ALL in `BRIDGE_T5592_ALL_CONT`).
  4. Tabular `no_beat.drop` replays operate on published 3-decimal `twice` values rather than audio-time `no_ticks.sounds` arrays (without re-running Mend 4 `no_ticks`/`wide_ticks`).

### Exact Verification Commands (Pure Python 3 Stdlib, Single-Threaded)

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1 nice -n 10 python3 -I -B experiments/four-regions-judge-audit/analyze.py --no-write
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1 nice -n 10 python3 -I -B experiments/four-regions-judge-audit/recount.py
```

There are no cross-imports between [`analyze.py`](analyze.py) and [`recount.py`](recount.py); [`recount.py`](recount.py) independently recomputes and verifies `636 / 636` (`100.0%`, `0` skipped, `0` mismatches) data lines in [`summary.txt`](summary.txt), and [`analyze.py`](analyze.py) `--no-write` verifies `0` byte diff (`151,415` bytes, `659` lines).
