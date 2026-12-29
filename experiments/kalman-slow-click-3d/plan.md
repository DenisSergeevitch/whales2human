# Frozen Pre-Registered Plan: Disposable Causal 3D Micro-Kalman `LISTENER` Test on `S-AEONL` (`2022+2024`)

**Status:** FROZEN before reading a single byte of `2022` or `2024` audio.  
**Target stage:** `LISTENER` (`0/4` — does a male sperm whale's slow-click bout onset trigger a prompt 3D vertical climb/dive shift or prompt 30-s horizontal turn in neighboring hunting whales?).

---

## 1. Closest results & why this test differs

- **[T-2038](../../discoveries/slow-click-listeners.md)** (`@abarsegov`, `S-AEONL` `2022+2024`): tested activity drop (`-1.0 pp`, `[-2.7, +0.5]`), second slow-clicker reply (`-1.2 pp`), and whole-track azimuth drift (`0.00`, `[-0.13, +0.13]`). Explicitly left *"a turn after the click remains open"*, and **did not test vertical elevation**.
- **[T-3626](../../theories/current/steering-onset.md)** (`@Serouce`) and open **#2570** (`@karasunokami`): analyzed **60-second binned azimuth windows**, which straddled onset and dropped ~90% of listeners (only `31` strict before/after pairs in `T-3626`, `73` in `#2570`), and did not test 3D elevation.
- **[T-2748](../../experiments/recheck-slow-listener-prefix/README.md)** (`#3045`, `@SeiOkami`): audited prefix eligibility on the 5-s binned `listeners.csv` tables.
- **What is genuinely new here (TRIZ P26 + P27 + P34):**
  1. **First 3D elevation (`[el, v_el]`) listener test on `S-AEONL`** — free vertical-motion copy (TRIZ P26) derived directly from the existing 4-channel click TDOAs (`array.json`). On quarantined `2023` DEV (`25` distinct dates), elevation drift (`SD = 1.64°/min`, `res_el = 0.56°`) is **`3.2×` quieter** than horizontal azimuth drift (`SD = 5.21°/min`, `res_az = 0.90°`).
  2. **Zero `listeners.csv` peeking & zero 60-s bin straddling:** Listener tracks are discovered **strictly from raw pre-onset 3D clicks** in `[t_anchor - 55.0, t_anchor - 0.5]` using a short-lived, forward-only constant-velocity Kalman filter (TRIZ P27) that **self-destructs immediately** on any gap `> 20.0 s` (TRIZ P34) — never stitched or smoothed backward with hindsight.
  3. **Quadratic dive-curvature cancellation (`BOUT - CTRL` vs `REV`):** Natural foraging dives are concave in elevation (`el(t) = el0 + v0·t + 0.5·c·t²`). A naive 1-sample test (`dV_el_kf vs 0`) or a kink-reversing `REV` mirror confuses ordinary dive curvature with a reaction. Using **strictly disjoint within-recording bout-free control windows (`CTRL`)** drawn with identical geometry cancels curvature identically:
     `E[dV_el_kf | BOUT] - E[dV_el_kf | CTRL] = (c·Δt + Δv_true) - c·Δt = Δv_true`.

---

## 2. Frozen data manifest (`manifest.csv`, SHA-256 verified)

- **Quarantined calibration split (ONLY audio read before freezing this commit):** `25` distinct-date `2023` (`AMAR700`) 170-s slices (`8,178` 3D clicks, zero raw audio kept).
- **Untouched held-out test split:** `S-AEONL` `2022` (`AMAR511`, `.wav`) and `2024` (`AMAR370`, `.flac`), selected solely from pinned `experiments/slow-listeners/{2022,2024}-{bouts,recordings}.csv` and `sha256.csv` (**zero reads of `listeners.csv`**):
  - `BOUT`: isolated slow-click bout onsets (`QUIET >= 90.0 s` from prior bout, `t0 >= 65.0 s`, `seconds - t0 >= 65.0 s`).
  - `CTRL`: up to `1` strictly disjoint window per recording with `>= 1` eligible bout (`65 <= tc <= seconds - 65`, stepping by `10 s`, midpoint candidate such that `[tc - 60, tc + 60]` has zero overlap with any bout `[b0 - 5, b1 + 60]`). Reference bearing = earliest eligible bout's `caller_az`.
- Each manifest slice streams only `125.0 s` (`[t_anchor - 60.0, t_anchor + 65.0]`) into RAM via `ffmpeg`; **zero raw audio is saved or committed**.

---

## 3. Frozen detector & Disposable Causal 3D Micro-Kalman parameters (calibrated on `2023` DEV only)

- **4-channel click detection (exact `lander.py`):** `16 kHz`, 4th-order Butterworth `[2000, 7600] Hz`, 8-sample energy, 1-s median noise floor, `thr = 15.0`, `mind = 128` samples (`8 ms`), 6-pair cross-correlation TDOA, `usable` (`res < 0.5`, `0.4 < |s| < 1.6`, `cc_min > 0.35`), `directions` (`| |u| - 1 | < 0.12`, `snr > 11.8 dB`, `cc_min > 0.40`), exact `lander.azel(u, cal["up"])` using `experiments/slow-listeners/array.json`.
- **Causal pre-onset listener discovery (`[t_anchor - 55.0, t_anchor - 0.5]` ONLY):**
  - Exclude caller cone: `15.0° <= |turn(az - caller_az)| <= 165.0°`.
  - Greedy `1°` azimuth grid (`±6.0°` half-width, `13.0°` suppression).
  - **Modal elevation anchor:** `±6.0°` around densest `1°`-binned elevation peak in the pre-onset cluster.
  - **Multipath collapse:** within `0.15 s`, keep highest-SNR click only.
  - Eligibility: `>= 12` collapsed clicks, `>= 8` regular ICIs in `(0.25, 1.6) s`, `med_ici >= 0.20 s`, `max_gap <= 20.0 s`.
- **Forward-only 2-state constant-velocity Kalman filter (`x = [pos, vel]`):**
  - Azimuth unwrapped around pre-onset median `az0`.
  - `R_az = 0.806 deg²` (`sd = 0.90°`), `R_el = 0.310 deg²` (`sd = 0.56°`), `q_a = 0.0015² deg²/s⁴`, `gate = 4.0 σ`.
  - Diffuse init at first click: `P0 = diag(max(4R, 4.0), (2.0/60.0)²)`.
  - Minimum `10` gated pre-onset clicks; freeze `(t_f, x_pre, P_pre)` strictly before `t_anchor`.
- **Post-onset causal propagation (`[t_anchor + 2.0, t_anchor + 57.0]`):**
  - Spatial corridor around frozen pre-onset linear extrapolation: `|Δaz| < 8.0°` and `|Δel| < 6.0°`.
  - Collapse multipath (`0.15 s`, keep higher SNR).
  - **P34 self-destruction:** stop immediately upon any gap `> 20.0 s` (from `t_f` or previous kept click).
  - Active track requires `>= 5` gated post-onset clicks; prompt `Z_pr30` requires `>= 3` gated clicks in `[t_anchor + 2.0, t_anchor + 32.0]`.

---

## 4. Pre-registered co-primary hypotheses & decision rules

Family-wise `α = 0.05` across two Bonferroni-corrected two-sided co-primary tests (`α = 0.025` each, `97.5%` CI). Cluster unit = `iso_week`, `4,000` ISO-week cluster bootstrap resamples (resampling whole weeks with replacement across `BOUT` and `CTRL` together).

1. **`Q1` (Primary — 3D Elevation Velocity Shift `Δv_el_kf`):**
   - Statistic: `Δ_Q1 = mean(dV_el_kf | BOUT) - mean(dV_el_kf | CTRL)` in `°/min`.
   - **HOLD** requires ALL three:
     - (a) Supply: `>= 120` active `BOUT` tracks AND `>= 100` active `CTRL` tracks across `>= 25` ISO weeks;
     - (b) Effect & significance: `|Δ_Q1| >= 0.25°/min`, `97.5%` week-cluster bootstrap CI excludes `0`, and two-sided week-cluster bootstrap `p <= 0.025`;
     - (c) Cross-season consistency: `Δ_Q1` has the same sign in `2022` and `2024` separately.
   - Otherwise `UNDERPOWERED` (if supply gate fails) or `NOT_HELD`.

2. **`Q2` (Co-Primary — Prompt 30-s Horizontal Turn Innovation `Z_pr30`):**
   - Statistic: `Δ_Q2 = mean(Z_pr30_signed | BOUT) - mean(Z_pr30_signed | CTRL)` (positive = toward `caller_az`).
   - **HOLD** requires ALL three:
     - (a) Supply: `>= 120` active `BOUT` prompt tracks AND `>= 100` active `CTRL` prompt tracks across `>= 25` ISO weeks;
     - (b) Significance: `97.5%` week-cluster bootstrap CI excludes `0`, and two-sided week-cluster bootstrap `p <= 0.025`;
     - (c) Cross-season consistency: `Δ_Q2` has the same sign in `2022` and `2024` separately.
   - Otherwise `UNDERPOWERED` or `NOT_HELD`.

*(Two-sided `p` from `B = 4,000` bootstrap resamples of the paired difference: `p = 2 * min(mean(boot <= 0), mean(boot >= 0))`, capped at `1.0`, plus exact `(1 + count) / (1 + B)` continuity guard.)*

---

## 5. Secondary exploratory metrics (NO hold vote)

- **`S1`:** Open-loop `dV_el_ol`, `dV_az_ol`, and closed-loop `dV_az_kf` (`BOUT - CTRL`).
- **`S2`:** Post-onset silence / P34 self-destruct rate contrast (`BOUT - CTRL`).
- **`S3`:** Robustness cuts — equal-week mean, clear bouts (`bout_scatter < 0.05` and `bout_clicks >= 7`), and close listeners (`15° <= |Δaz| <= 60°`).

---

## 6. Quarantined `2023` DEV calibration & bootstrap power summary

From `25` distinct-date `2023` DEV slices (`28` `FWD` pre-onset streams, `15` active; `res_az = 0.90°`, `res_el = 0.56°`, `SD(v_az) = 5.21°/min`, `SD(v_el) = 1.64°/min`; non-tiled bootstrap `T = 2,000`, `M = 220` active per arm, two-sided `α = 0.05`):
- `dV_el_kf` (`emp SD = 1.59°/min`): null FP `5.3%`; `2-sample` power = `49.0%` (`20% × 1.5°/m`), **`72.2%`** (`20% × 2.0°/m`), **`82.8%`** (`30% × 1.5°/m`), **`90.5%`** (`50% × 1.0°/m`).
- `Z_pr30` (`emp SD = 0.59`, `gain = 0.124` per `°/m`): `3.6×` higher power than coarse 20-s binned slopes on a prompt 30-s turn (`31.0%` vs `8.5%` at `20% × 2.0°/m`); `60.1%`–`90.6%` for `30%–50%` responding.
- Azimuth-only sustained `+0.5°/m` (`T-3626`/`#2570` target) was deliberately dropped pre-freeze (`7.0%` power — underpowered).

---

## 7. Anti-leakage & synthetic test gate (before Commit 1)

`python3 experiments/kalman-slow-click-3d/test_known.py` must pass all 5 offline checks before reading any `2022`/`2024` audio:
1. Strict zero-lookahead invariance (`100/100` exact match under post-onset corruption).
2. Quadratic dive-curvature null calibration (`200` studies, `BOUT - CTRL` cancels `c = +1.5°/min²`).
3. Planted `Q1` 3D elevation recovery (`>= 75%` power at Bonferroni `α = 0.025`).
4. Planted `Q2` prompt 30-s horizontal turn recovery (`>= 65%` power & beats coarse `bin20`).
5. Multipath collapse (`+0.04 s` echo) & P34 self-destruction guard (`25 s` gap before crossing whale).
