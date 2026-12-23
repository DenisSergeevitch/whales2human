# T-2369 · Time-reversal symmetry of Hawkes excitation and bipolar phase-response curves

**Strong short-lag coupling and a bipolar phase-response curve (PRC) appear on Dominica recordings, but full time-reversal ($t \mapsto -t$) fails to confirm a directed causal arrow.** Extending [T-1408](../current/joining-summary.md), [T-737](../current/wearer-join.md), and [T-1437](../current/near-join.md) with continuous-time phase-oscillator point-process models, we find two clear results:

1. **Methodological warning (refractory symmetry trap):** On **100% time-symmetric** synthetic refractory pairs (zero directed causality), the naive comparison `Own-PAST + Cross-PAST` vs. `Own-PAST + Cross-FUTURE` produces a massive **spurious causal arrow** (`+0.39721 bits/event`, `p = 0.0020`, `10/10` dates), because conditioning only on `Own-PAST` breaks time symmetry when callers have a refractory dead-time. Running the exact same causal model in **full reversed time ($t \mapsto -t$)** removes the artifact (`ARROW = +0.01532`, `p = 0.0625`).
2. **Real data (Dominica `S01`, `S19A`, and Hawaii `S08`):** On Dominica, both phase-independent cross-excitation (`M1` Hawkes: `+0.04645`, `p = 0.0029` on `S01`; `+0.06877`, `p = 0.0018` on `S19A`) and a bipolar PRC interaction (`M2` +PRC: `+0.01118`, `p = 0.0002`, `13/13` dates on `S01`; `+0.01308`, `p = 0.0032`, `12/14` dates on `S19A`) strongly improve leave-one-date-out (LODO) intensity prediction. Under **full time-reversal**, neither `M1`, `M2`, nor `M3` (Kuramoto relative phase) meets the directed-causality criterion (`ARROW F − R` `p_flip >= 0.077` across all models and corpora), and Hawaii `S08` physical bearing tracks show no coupling (`<= 0` on all three models). **No directed call-and-response phase resetting is established**; symmetric beat-by-beat co-initiation / shared rhythm explains the binned point-process findings.

2026-12-24 · **exploratory** (reused encounters; outcomes inspected before opening this branch) · @tot1342 with Antigravity (Gemini) · [#2369](https://github.com/DenisSergeevitch/whales2human/pull/2369) · follows [T-1408](../current/joining-summary.md), [T-737](../current/wearer-join.md), [T-1437](../current/near-join.md) · [Method plan (`7f58c71`)](../../experiments/hawkes-prc-timereversal/plan.md) · [Primary script](../../experiments/hawkes-prc-timereversal/run.py) · [Independent recount](../../experiments/hawkes-prc-timereversal/check.py) · [Replay](../../experiments/README.md#t-2369--time-reversal-symmetry-of-hawkes-and-bipolar-prc)

## 1. Synthetic proof of the refractory-period asymmetry trap

We simulated `10` dates × `5` episodes × `30` beats of a **100% time-symmetric** pair (`t += max(1.6, Gamma(6, 0.6))`, each caller offset by `Normal(0, 0.25)` — zero causality, `37,956` bins, `2,620` events):

| Test | `PAST` (`bits/ev`) | `FUTURE` / `Rev` (`bits/ev`) | Difference | Exact `p_flip` | Dates `+` |
| --- | ---: | ---: | ---: | ---: | :---: |
| **Invalid naive mirror** (`Own-PAST + Cross-PAST` vs `Own-PAST + Cross-FUTURE`) | `+0.41555` | `+0.01834` | **`+0.39721` (spurious!)** | **`0.0020`** | `10 / 10` |
| **Valid full time-reversal** (`M1` Hawkes on $t$ vs $-t$) | `+0.41839` | `+0.40307` | `+0.01532` | `0.0625` | `7 / 10` |

## 2. Binned Poisson-GLM Hawkes / PRC / Kuramoto suite (strictly LODO)

Evaluated on a `0.25 s` grid trimmed `5.0 s` symmetrically from both episode edges, fit with penalized Poisson log-likelihood (`L2 = 1e-2`), scored in **bits per event** with exact two-sided `2^D` date sign-flip `p_flip`:

| Corpus & comparison | Forward ($t$) `bits/ev` (`p_flip`, dates `+`) | Reversed ($-t$) `bits/ev` (`p_flip`) | **True arrow `F − R`** (`p_flip`, dates `+`, LODO) |
| --- | ---: | ---: | ---: |
| **S01** (`3,472` calls, `200,888` bins, `2,636` ev, `13` d) · Naive mirror *(invalid)* | `+0.05634` (`0.0020`) | `+0.00712` (`0.0320`) | **`+0.04922`** (`0.0027`, `12/13`) *(artifact)* |
| S01 · `M1` Hawkes vs `M0_own_phase` | `+0.04645` (`0.0029`, `12/13`) | `+0.03374` (`0.0044`) | `+0.01270` (`0.1431`, `9/13`, `[+0.00740, +0.01709]`) |
| S01 · **`M2` +PRC vs `M1` Hawkes** | **`+0.01118` (`0.0002`, `13/13`)** | **`+0.00982` (`0.0376`)** | `+0.00136` (`0.7939`, `7/13`, `[−0.00053, +0.00493]`) |
| S01 · `M3` +Kuramoto vs `M1` Hawkes | `+0.00408` (`0.0923`, `9/13`) | `+0.00100` (`0.5754`) | `+0.00308` (`0.2478`, `9/13`, `[+0.00195, +0.00455]`) |
| **S19A** (`3,571` calls, `267,343` bins, `2,700` ev, `14` d) · Naive mirror *(invalid)* | `+0.07446` (`0.0011`) | `+0.01075` (`0.0314`) | **`+0.06371`** (`0.0018`, `13/14`) *(artifact)* |
| S19A · `M1` Hawkes vs `M0_own_phase` | `+0.06877` (`0.0018`, `13/14`) | `+0.05113` (`0.0033`) | `+0.01763` (`0.0852`, `10/14`, `[+0.01196, +0.02266]`) |
| S19A · **`M2` +PRC vs `M1` Hawkes** | **`+0.01308` (`0.0032`, `12/14`)** | `+0.00608` (`0.1937`) | `+0.00700` (`0.1826`, `10/14`, `[+0.00519, +0.01082]`) |
| S19A · `M3` +Kuramoto vs `M1` Hawkes | `+0.00462` (`0.0756`, `11/14`) | `+0.00018` (`0.8937`) | `+0.00444` (`0.0774`, `11/14`, `[+0.00358, +0.00574]`) |
| **Hawaii S08** (`1,052` calls, `4,512,440` bins, `1,018` ev, `4` enc) · `M1` vs `M0` | `−0.00340` (`0.2500`, `1/4`) | `−0.00610` (`0.1250`) | `+0.00270` (`0.7500`, `2/4`) |
| Hawaii S08 · `M2` +PRC vs `M1` | `−0.00201` (`0.7500`, `2/4`) | `−0.00110` (`0.5000`) | `−0.00090` (`0.7500`, `2/4`) |
| Hawaii S08 · `M3` +Kuramoto vs `M1` | `−0.00082` (`0.3750`, `1/4`) | `−0.00276` (`0.2500`) | `+0.00194` (`0.3750`, `3/4`) |

The fitted `M2` bipolar PRC Fourier weights preserve the exact same sign quadrant in both forward and reversed time on both Dominica corpora:
- **S01:** Forward `cp_fast = +0.886, cp*cos(θ_B) = −0.391, cp*sin(θ_B) = −0.408` | Reversed `cp_fast = +0.769, cp*cos(θ_B) = −0.224, cp*sin(θ_B) = −0.455`.
- **S19A:** Forward `cp_fast = +0.974, cp*cos(θ_B) = −0.398, cp*sin(θ_B) = −0.447` | Reversed `cp_fast = +0.807, cp*cos(θ_B) = −0.189, cp*sin(θ_B) = −0.459`.

## 3. Survival-conditioned PRC (zero length / inspection bias)

Conditioning on B not having called by phase landmark `phi_0` of B's previous cycle (`1.5 <= T_prev <= 15.0 s`), comparing remaining wait `rem = (T_next / T_prev) - phi_0` when another caller started in `[phi_0 - 0.15, phi_0)` vs. when none did:

| Corpus | `phi_0` | Forward (`tr / ct`, `d`) | Forward `p_flip` (`+ / −`) | Reversed (`tr / ct`, `d`) | Reversed `p_flip` (`+ / −`) | `F − R` (`p_flip`, `d`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **S01** | `0.25` | `+0.0965` (`322 / 2,052`, `13`) | `0.0732` (`10 / 3`) | **`+0.2051`** (`308 / 2,055`, `13`) | `0.0398` (`8 / 5`) | `−0.1087` (`0.3450`, `13`) |
| **S01** | `0.50` | **`−0.1705`** (`139 / 2,081`, `11`) | `0.0352` (`5 / 6`) | `−0.0973` (`114 / 2,068`, `10`) | `0.3867` (`2 / 8`) | `−0.0984` (`0.2695`, `10`) |
| **S01** | `0.75` | `−0.1550` (`126 / 1,841`, `10`) | `0.1055` (`2 / 8`) | `+0.1498` (`130 / 1,888`, `12`) | `0.0801` (`8 / 4`) | `−0.3111` (`0.0273`, `10`) |
| **S19A** | `0.25` | `+0.0781` (`324 / 2,104`, `14`) | `0.2095` (`9 / 5`) | `+0.1229` (`310 / 2,107`, `14`) | `0.3579` (`7 / 7`) | `−0.0447` (`0.6838`, `14`) |
| **S19A** | `0.50` | `−0.1649` (`143 / 2,125`, `12`) | `0.0566` (`5 / 7`) | `−0.1307` (`112 / 2,124`, `10`) | `0.0840` (`2 / 8`) | `−0.0472` (`0.3965`, `10`) |
| **S19A** | `0.75` | **`−0.2046`** (`124 / 1,889`, `11`) | **`0.0088` (`2 / 9`)** | `+0.0926` (`128 / 1,926`, `13`) | `0.3533` (`8 / 5`) | `−0.2911` (`0.0693`, `11`) |
| **Hawaii S08** | `0.25` | `+0.7532` (`14 / 373`, `4`) | `0.5000` (`2 / 2`) | `−0.5590` (`5 / 381`, `2`) | `1.0000` (`1 / 1`) | `+0.4142` (`1.0000`, `2`) |
| **Hawaii S08** | `0.50` | `−0.0001` (`8 / 340`, `4`) | `1.0000` (`2 / 2`) | `−0.5491` (`7 / 346`, `3`) | `0.2500` (`0 / 3`) | `+0.7641` (`0.2500`, `3`) |
| **Hawaii S08** | `0.75` | `−0.6695` (`6 / 298`, `4`) | `0.1250` (`0 / 4`) | `−0.5805` (`2 / 303`, `1`) | `1.0000` (`0 / 1`) | `+0.1819` (`1.0000`, `1`) |

**Reading the `phi_0 = 0.75` sign flip cautiously:** In forward time on Dominica, an A-call late in B's cycle (`phi_0 = 0.75`) is followed by a shorter remaining wait (`−0.155` on S01, `−0.205` on S19A, `p = 0.0088`), whereas in **reversed time** the `phi_0 = 0.75` value is positive (`+0.150` on S01, `+0.093` on S19A; `F − R = −0.311, p = 0.0273` on S01). Because `phi_0 = 0.25` and `0.50` are **not** inverted across $t$ and $-t$, and because reversing time alters which interval serves as the prior period `T_prev` (so `phi_0` landmarks are not exact mirror images of each other), this single exploratory `phi_0 = 0.75` contrast is reported as an open discrepancy to check on localized recordings — **not** evidence of directed phase resetting.

## 4. Independent verification

An independent second implementation ([`check.py`](../../experiments/hawkes-prc-timereversal/check.py), zero imports from `run.py`, separate SHA-256 verification) reproduced `S01` and `S19A`:
- **S01 (`3,472` calls, `117` multi-voice eps):** `M1 vs M0` `Fwd +0.04645 (p=0.0029)`, `Rev +0.03375 (p=0.0044)`, `F−R +0.01269 (p=0.1440)`; `M2 vs M1` `Fwd +0.01118 (p=0.0002)`, `Rev +0.00986 (p=0.0371)`, `F−R +0.00132 (p=0.8018)`; all 6 survival-conditioned PRC cells match exactly to 4 decimals.
- **S19A (`3,571` calls, `128` multi-voice eps):** `M1 vs M0` `Fwd +0.06866 (p=0.0018)`, `Rev +0.05116 (p=0.0033)`, `F−R +0.01750 (p=0.0852)`; `M2 vs M1` `Fwd +0.01308 (p=0.0032)`, `Rev +0.00604 (p=0.1959)`, `F−R +0.00704 (p=0.1816)`; all 6 survival-conditioned PRC cells match exactly to 4 decimals. (The `<= 0.00013 bits/ev` difference in `M1`/`M2` comes from minor episode-iteration order in L-BFGS-B optimization.)

## Limits and next decisive test

- **Exploratory on reused encounters:** All `S01`, `S19A`, and `S08` dates were previously examined across multiple studies; `S01` and `S19A` overlap on all `13` `S01` dates.
- **Caller labels and propagation:** Dominica uses retrospective single-tag `Whale` labels (not acoustically localized independent tracks). Hawaii `S08` uses `2.0 ms` rounded bearing bins from `near-join-calls.csv`, which has only `4` encounters and very few treated survival-PRC cycles (`6–14`).
- **Time-reversal caveat for survival PRC:** Reversing time swaps `T_prev` and `T_next`, so a future targeted check of the `phi_0 = 0.75` asymmetry should compare **matched symmetric windows around both endpoints** on **new, acoustically localized multi-whale exchanges**.
- **No translation progress check claimed.**

## Sources and credit

- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. (2024) / DSWP (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`).
- [S19A](../../SOURCES.md#s19a-retagged-deployment): Assayag, Gero, Paradise & Diamant (2026) / DSWP (`retag.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
- [S08](../../SOURCES.md#s08-hawaiian-array) (via [T-1437](../../theories/current/near-join.md)): NOAA PIFSC DCLDE 2020/2022 towed-array derived call table (`experiments/near-join-calls.csv`, SHA-256 `df9bb3ad9c0a4fda1c6528d88d6a89baadc62f6a77d3046cb6ea66c2b540ac7e`).
