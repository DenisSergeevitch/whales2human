# Plan: Do hunting sperm whales turn their sonar beam toward a neighbour that pauses or restarts clicking?

- **Track / PR:** `[NEW]` (Stage 4: Listener) — PR number unassigned until user approves publication.
- **Owner:** `@kirill-developer`
- **Agent:** Antigravity (Gemini), under contributor direction; contributor reviews this plan locally before any Test audio is fetched and reviews results before any push or PR.
- **Status:** Pre-registered plan committed **before** downloading or reading any audio from the 131 Test recordings listed in [`test-files.sha256`](test-files.sha256).
- **Date:** 2026-12-25

## One-sentence question

When a localized hunting male sperm whale (`N`) suddenly pauses clicking (`>= 6 s` silence after `>= 4` clicks in `15 s`) or restarts clicking (`>= 3` clicks within `5 s` after `>= 8 s` silence), does a simultaneously localized neighbour (`B`, `>= 300 m` away) swing its directional `12–36 kHz` forward sonar beam toward `N` over the next `25 s`, measured differentially across two synchronized seafloor hydrophone clusters `4,051 m` apart?

## Closest result, shared encounters, and distinguishing observation

- **Closest results:**
  - Open **PR `#3112`** (`@sergey-nechaev`, Atlantic `ADEON/AEON`) tested whether hunting sperm whales visibly turn their *course* toward a neighbour `60 s` after it falls silent (`+0.013`, `95% CI -0.017 to +0.043`, `p = 0.34`, `2,109` listeners; **0% shared encounters** with Arctic `S09`).
  - **[T-1255](../../theories/failed/neighbour-clicks.md)** (`ADEON`) tested click-timing and `±25 m` trajectory responses and could not resolve fine head turns.
  - **[T-1444](../../theories/current/s09-buzz-approach.md)** used `S09` *drifting surface buoys* (`100 kHz`) and yielded `0` scorable 3D buzz-approach pairs due to poor shallow-square GDOP.
  - **[T-2686](../../discoveries/who-clicks.md)** established the `12`-night dev / `38`-night test split on **`S09` `BottomHydrophones`** (`200 kHz`, `7` simultaneous seafloor channels) and proved `92.3%` cross-cluster click matching (`851/922`) using arrival times and pulse spacings — **never measuring broadband `12–36 kHz` cross-cluster beam gaze**.
- **Shared encounters:** Our `131` Test recordings come exclusively from `T-2686`'s `38`-night Test manifest ([`experiments/who-clicks/files.txt`](../who-clicks/files.txt), `0` overlap with `development.sha256`). All `131` recordings were processed by `T-2686` for click times and pulse spacings (and a subset by `#70`, `#1064`, `T-1045`, `T-834`, `T-1681` for click pace/echoes), **never** for cross-cluster `12–36 kHz` differential source-level gaze.
- **Distinguishing observation:** If Male `B` merely shares prey, depth, or a straight course with Male `N`, its differential beam index `D_SLHF = SL_HF(A) − SL_HF(B)` will not shift systematically in the sign predicted by `g_head` at `t_arr` relative to the `-30 s` future-cue placebo and `999` within-file circular time shifts. If Male `B` genuinely turns its head toward `N`'s acoustic cue, `ΔD_SLHF` shifts positively on `g_head > 0` events relative to `g_head < 0` events (`D_gaze > 0`), passes the circular time-shift null and `-30 s` placebo, holds under leave-one-night-out, and keeps the same positive sign in spreading-free `D_HFLF`.

## Development calibration and blinded Test manifest (recorded before Test access)

All calibration and script verification used **only `10` Development files** (`2023-12-17--20-20-00`, `2023-12-17--20-40-00`, `2023-12-19--22-10-00`, `2023-12-19--22-20-00`, `2023-12-19--22-40-00`, `2023-12-20--02-30-00`, `2023-12-21--21-30-00`, `2023-12-23--23-40-00`, `2023-12-25--20-00-00`, `2023-12-25--20-20-00`, all SHA-256 verified against [`experiments/who-clicks/development.sha256`](../who-clicks/development.sha256)):

- **Cross-cluster shifted-angle beam calibration (`128` moving 30 s windows, `39` tracks, `10/10` files):**
  - Within-whale demeaned `SL_LF(2–6 kHz)` vs `θ_A`: `-0.0113 dB/deg` (`r = -0.101`, `p = 0.26`, `sd_step = 5.56 dB`).
  - Within-whale demeaned `SL_HF(12–36 kHz)` vs `θ_A` (single cluster): `-0.0204 dB/deg` (`r = -0.174`, `p = 0.050`, `sd_step = 5.31 dB`).
  - Within-whale demeaned **`D_HFLF = (HF−LF)_A − (HF−LF)_B`** vs `Δθ_AB = θ_B − θ_A`: **`+0.0653 dB/deg`** (`r = +0.317`, `p = 2.7e-4`, `sd_step = 6.55 dB`).
  - Within-whale demeaned **`D_SLHF = SL_HF(A) − SL_HF(B)`** vs `Δθ_AB`: **`+0.1261 dB/deg`** (`r = +0.437`, `p = 2.6e-7`, `sd_step = 9.12 dB`; pooled `p = 2.9e-8`).
  - Excluding `B3` (ch 6) from the TDOA solver (simulating pre-`2023-12-11` mooring displacement): `204` localized detections (vs `201`), `41` tracks (vs `40`), within-whale `D_SLHF = +0.0734 dB/deg` (`r = +0.256`, `p = 0.0035`), `D_HFLF = +0.0343 dB/deg` (`p = 0.049`).
- **End-to-end check of [`s09_poly_gaze.py`](s09_poly_gaze.py) `--mode score` on the `10` dev files:** `n_primary = 29` (`13` pos, `16` neg, `4` nights, `18` listener tracks), `D_slhf = -1.70 dB` (`95% CI [-9.60, +5.32]`), `D_hflf = +2.53 dB`, `D_placebo = -1.71 dB`, `p_shift = 0.753` (`999/999` shifts), `sd_slhf = 9.43 dB`, `sd_hflf = 6.46 dB`, `verdict = INCONCLUSIVE (underpowered)` (expected on `n = 29` dev events).
- **Blinded Test selection ([`test-files.sha256`](test-files.sha256)):** Selected strictly from [`experiments/who-clicks/voices.csv.gz`](../who-clicks/voices.csv.gz) and `files.txt` by presence alone — any `10`-minute Test file containing at least one non-echo (`share < 0.3`) `channels >= 6` whale-minute co-occurring with a second non-echo whale `>= 10°` away at the same site. This yields **`131` Test files across `11` nights** (`2,071` multi-whale `ch>=6` whale-minutes).
  - **Concentration disclosure:** Three nights before `2023-12-11` hold `113 / 131` files (`2023-11-25`: `39`, `2023-12-06`: `44`, `2023-12-08`: `30`). The other `8` nights hold `1–5` files each. Leave-one-night-out (`G4`) and the night breakdown table are mandatory.

## Exact frozen method (matches [`s09_poly_gaze.py`](s09_poly_gaze.py))

1. **Source & integrity:** [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) `BottomHydrophones/flac/` (ETH Zürich, CC BY 4.0, `doi:10.3929/ethz-b-000722140`), `200,000 Hz`, `7` simultaneous channels (`A1, A2, A3, C, B1, B2, B3`). Each file's SHA-256 must match `test-files.sha256` before feature extraction; raw FLACs are discarded immediately.
2. **Hydrophone metadata:** `BottomHydrophones/bottom_hydrophones.yaml` provides 3D positions `(x_m, y_m, z_m)`, individual `calibration_dB` (`175.5–177.3 dB`), and polynomial `time_mapping` residual clock fixes interpolated at `file_start + 300 s`. Cluster centers `cA = mean(A1, A2, A3)` and `cB = mean(B1, B2, B3)` are `4,051.4 m` apart.
3. **Click detection & broadband features:** Decimate `2:1` to `100 kHz` (for spectra) and `2:1` again to `50 kHz` (for detection). Pass `2–18 kHz` (Butterworth order 4, forward), square, `2 ms` running mean (`100` samples), subsample `1:5`; in `10 s` blocks take peaks `>= median + 8 × MAD`, `distance >= 30 ms`. For each peak extract a `±2.5 ms` (`500` samples at `100 kHz`, mean removed, Hann-tapered, `512`-pt FFT) window and compute `LF (2–6 kHz)`, `MF (6–12 kHz)`, and `HF (12–36 kHz)` levels in `dB` plus `calibration_dB`.
4. **Cross-cluster delay matching & localization:** In `30 s` non-overlapping windows (`WIN = 30 s`, `NEED = 10`), match click trains across `A1–A3` and `B1–B3` using `line()` from `experiments/who-clicks/voices.py` (`BIN = 1.0 ms`, `TURN = 4 ms/s`, `CLOCK = 40 ms`, sperm-whale filter: median gap in `(0.35, 2.5) s` and `< 10%` gaps `< 0.30 s`). For `file_start < 2023-12-11T10:00:00Z` (before `B3`'s fishing displacement), add `+60 ms` to `B3` search windows (`far[6]`) and **exclude `B3` (ch 6) from `solve_tdoa_xy()`** (requiring `>= 2` A-cluster and `>= 1` B-cluster channels, `>= 5` total). Solve 2D `(x, y)` at fixed `z = -200 m` with `c = 1469 m/s` (`soft_l1`, `f_scale = 5 ms`), gating `rms_ms <= 15 ms`, `dist_mid <= 14 km`, and `sig_xy <= 400 m/ms`. Deduplicate within `150 m` and `0.15 s` median gap.
5. **Differential sensor metrics (per matched click):** Using cluster-median levels across matched channels in `{A1, A2, A3}` and `{B1, B2, B3}` (including `B3` for broadband levels since its `80 m` shift affects `20 log10(r)` by `< 0.3 dB`), with `r_A, r_B` computed to `z = -200 m` and `TL = 20 log10(r)`:
   - **Primary:** `D_SLHF = (L_HF_A + TL_A) − (L_HF_B + TL_B)`.
   - **Secondary (spreading-free):** `D_HFLF = (L_HF_A − L_LF_A) − (L_HF_B − L_LF_B)`.
   - **Secondary (mid-band):** `D_SLMF = (L_MF_A + TL_A) − (L_MF_B + TL_B)`.
6. **Track linking & heading:** Link detections across `0 < dt <= 90 s` within `min(350, 4·dt + 150) m` and `|log(gap2 / gap1)| < 0.40`. Merge clicks sorted by emission time `t_emit = t_own − r_ref / 1469` (deduplicated at `5 ms`). At any query time `t_q` within `[t_0 − 20 s, t_last + 20 s]`, linearly interpolate `P(t_q)` and estimate unit heading `u_v` from the nearest track segment if `0.3 <= ||v|| <= 3.8 m/s`.
7. **Strictly causal Neighbor `N` cues (`20 s` cooldown per neighbor per cue type; `d_NB >= 300 m`):**
   - `pause`: `>= 4` clicks in `[t_last − 15 s, t_last]` followed by a gap `>= 6.0 s`; `t_issue = t_last + 6.0 s`.
   - `restart`: gap `>= 8.0 s` followed by `>= 3` clicks within `5.0 s`; `t_issue = t_3rd_click`.
8. **Acoustic-arrival alignment, collision guard & primary window:** Primary alignment `t_arr = t_issue + d_NB / 1469`, window `W = 25.0 s` (`[t_arr − 25, t_arr)` vs `[t_arr, t_arr + 25)`). Drop any Listener `B` click within `±50 ms` of any Neighbor `N` emission time. Require `>= 3` clean matched clicks pre and `>= 3` post. Event shift `Δy = median(post) − median(pre)`.
9. **Heading-aware geometry factor:** With unit vectors `u_A = (cA − P_B)/||cA − P_B||`, `u_B = (cB − P_B)/||cB − P_B||`, `u_N = (P_N − P_B)/d_NB`, and left/right turn unit vector `t_v = sign(u_v × u_N) · (−u_v_y, u_v_x)`, define `g_head = t_v · (u_A − u_B)`. Gate on **`|g_head| >= 0.15`**.
10. **Primary statistic:** `D_gaze = mean(ΔD_SLHF | g_head > 0) − mean(ΔD_SLHF | g_head < 0)` (expected **`> 0`**).
11. **Nulls, uncertainty & power (seed `20261225`):**
    - `2,000` cluster-bootstrap draws resampling unique `(file, listener_track)` units for 95% CI.
    - `999` within-file circular time-shift permutations (random `δ = ±[40, min(260, span−40)] s` per file wrapped modulo each listener track's click span, preserving exact `g_head` and `±50 ms` collision mask); one-sided `p_shift = (1 + #{D_null >= D_obs}) / 1000`.
    - `-30 s` future-cue placebo evaluated at `t_issue − 30.0 s`.
    - Leave-one-night-out `D_lono` (night = `UTC − 12 h`, matching `T-2686`).
    - Planted head-turn power (`1,000` reps at `α = 0, 10, 15, 20, 30°`, `50%` & `100%` responders) using the **actual scored `g_head`**, actual scored `sd(ΔD_SLHF)`, and the dev-calibrated slope `+0.1261 dB/deg`.
12. **Secondary slices (descriptive, do not decide the verdict):** `D_SLMF`, `W = 15 s`, `pause` alone, `restart` alone, `t_issue` zero-delay, `pre-Dec-11 (no B3)` vs `post-Dec-11`, and linear slope `ΔD_SLHF ~ g_head`.

## Pre-registered verdict rules

- **Support floor:** `n_primary >= 80`, `n_nights >= 5`, and `planted_power(100%, 30°) >= 80%`. Otherwise verdict is **`INCONCLUSIVE (underpowered)`**.
- **G1 (Effect & CI):** `D_gaze > 0` and 95% cluster-bootstrap lower bound `> 0`.
- **G2 (Circular-shift null):** `p_shift < 0.05` (one-sided).
- **G3 (Future-cue placebo):** `D_gaze > D_placebo`, AND either `ci95_placebo` includes `0` or `D_placebo < D_gaze / 2`.
- **G4 (Single-night robustness):** `min(lono_D_slhf) > 0` (no single night carries the sign).
- **G5 (Spreading-free consistency):** `D_HFLF > 0` (same positive sign without `20 log10(r)`).

Verdicts: **`PASSED`** if support floor and `G1–G5` all pass; **`FAILED (well-powered null)`** if support floor passes and `G1` or `G2` fails; **`MIXED / PARTIAL`** if support floor, `G1`, and `G2` pass but any of `G3–G5` fails.

## Reproducible commands

```sh
python3 -I experiments/s09-poly-gaze/s09_poly_gaze.py --mode extract \
  --manifest experiments/s09-poly-gaze/test-files.sha256 \
  --meta "$CACHE/bottom_hydrophones.yaml" --cache-dir "$CACHE" --workers 2

python3 -I experiments/s09-poly-gaze/s09_poly_gaze.py --mode score \
  --manifest experiments/s09-poly-gaze/test-files.sha256 \
  --meta "$CACHE/bottom_hydrophones.yaml" --cache-dir "$CACHE" \
  --out-dir experiments/s09-poly-gaze/results
```
