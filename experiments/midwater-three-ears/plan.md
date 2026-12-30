# Pre-Registered Plan: Mid-Water Three-Ear Recovery on FRAM F5-17 (`[NEW]`)

**Accountable owner:** `@kirill-developer` (with Antigravity executing scripted checks).  
**Branch:** `research/fram-midwater-three-ears`.  
**Frozen before downloading or inspecting any blind Test audio file.**

## 1. Question & Relation to Closest Results

Can a **single mid-water hydrophone** recover **three virtual ears** (`Direct + Surface echo + Bottom echo`) from foraging sperm whale clicks to solve straight-ray range and depth `(r, z_w)` without tags or multi-channel arrays?

- **Closest results:**
  - [T-3786](../../discoveries/echo-ears.md) (`#3786`, @Tenischev) turned surface echoes on **seafloor** arrays into extra virtual ears (`3 mics -> 6 ears`, `54 m` median error on one Bahamas whale). On a seafloor hydrophone, the bottom bounce merges into the direct click (`0 ms` lag), so one mic yields only 2 arrivals.
  - [T-3412](../../discoveries/dual-viewpoint-ipi.md) (`#3412`, @rskvazh) tracked `(direct, surface echo)` delay lines on single seafloor hydrophones across two oceans for IPI agreement (`0.040 ms` median difference).
  - [T-2591](../../theories/current/echo-image-constraint.md) (`#2591`, @eugeneasib) stated the two-boundary image constraint explicitly and noted: *"No joint bottom and surface return was verified here."*
- **What distinguishes a real mid-water 3-ear solution from rivals:**
  1. **Real `Direct + Surface + Bottom` arrivals** exceed click-time jitter (`Uniform(-50, +50) ms`) and cross-file swapped-trigger nulls on sharp, non-ICI, non-harmonic delay pairs that solve the 2-equation straight-ray system (`r, z_w`).
  2. **Physical bottom ceiling (Zone B vs. Zone C):** True seafloor bounces can occur up to `2(H - z_s)/c = 1,751.9 ms`, **never** beyond it (`[1780, 2200] ms`). Random overlapping whales or broad ICI clutter have no physical cliff at `1,751.9 ms`.
  3. **Adjacent-window continuity:** A moving whale's `(dt_1, dt_2)` persists smoothly across adjacent `30 s` windows, unlike chance coincidences.
- **What this test cannot establish by itself:** It tests Stage 1 (`HEAR`) single-hydrophone multipath geometry, **not** Listener response or communication meaning. It does not move `assets/progress.json`.

## 2. Source & Ironclad Dev / Test Split

- **Primary Test source (new to `SOURCES.md`):** **`S-FRAM-F517`** — Alfred Wegener Institute (AWI) / OPUS mooring `FRAM F5-17`, SonoVault recorder `SV1088` (`ARKF05-17_SV1088`, `doi:10.1594/PANGAEA.956286`), public NOAA/NCEI GCS mirror `gs://noaa-passive-bioacoustic/fram/audio/fram_f5-17_sv1088/audio/`.
  - `51,730` continuous `10 min` FLAC files (`2016-07-24` to `2017-07-18`), single channel, `48,000 Hz`, `24-bit`.
  - Mooring depth `z_s = 808 m`, seafloor depth `H = 2,100 m` (from deployment metadata `FRAM_F5-17_SV1088.json`).
  - Assumed straight-ray Arctic sound speed `c = 1,475 m/s` → surface-echo ceiling `2 z_s / c = 1,095.6 ms`; bottom-echo ceiling `2(H - z_s) / c = 1,751.9 ms`.
- **Overlap check:** `0` hits across `200` open PRs and `SOURCES.md` for `fram`, `sv1088`, `pangaea`, or joint bottom+surface echoes. Completely independent of Dominica, Pacific, Hawaii, Norway `S09`, Gulf of Mexico, and Atlantic `ADEON`/`MBARC`.
- **Already-examined Dev data (excluded from Test):**
  - `FRAM F5-17` dates **`2016-07-24` through `2016-08-10`** (`18` days, `2,482` files): `48` evenly spaced files examined for feasibility, subversion, and threshold calibration (`64` active `30 s` windows, `10` quiet backgrounds).
  - `BOEM NGoMexPAM Seaglider SG639` (`2018-05-10`–`2018-05-27` Dev only): screened and **excluded before blind Test** for two reasons discovered in Dev: (1) low `2-echo` yield (`1/26` active windows = `3.8%`), and (2) an apparent `~3.20 ms` cepstrum peak persisted in **quiet whale-free background noise** (`3.216 ms`, `SNR = 2.24x`), disqualifying any `< 3.74 ms` IPI claim on that instrument. (By contrast, `FRAM F5-17` quiet noise was flat: `3.479 ms`, `SNR = 1.63x`.)
- **Blind Test set (untouched at commit time):**
  - `FRAM F5-17` dates **`2016-08-11` through `2017-07-18`** (`342` days).
  - Deterministic selection of **`120` blind Test FLAC files**: partition sorted filenames into `12` calendar-month buckets (`2016-08 [11..31]`, `2016-09`, `2016-10`, `2016-11`, `2016-12`, `2017-01`, `2017-02`, `2017-03`, `2017-04`, `2017-05`, `2017-06`, `2017-07 [01..18]`). From each bucket of size `n_month`, pick `10` evenly spaced files via `np.linspace(0, n_month - 1, 10, dtype=int)`. (If any month bucket has `< 10` files, take all files in that bucket and report the exact count.)
  - Record GCS filename, month bucket, byte size, `md5Hash`, and `crc32c` in `manifest.csv`. Do not commit raw audio; delete each `.flac` immediately after decoding.

## 3. Exact Method & Frozen Constants

Every step runs identically on every selected blind Test file:

1. **Decode:** First `180 s` mono `s16le` at `48,000 Hz` via `ffmpeg`. Delete local `.flac` immediately.
2. **Preprocess:** 4th-order zero-phase Butterworth bandpass `[2000, 14000] Hz` (`scipy.signal.butter(..., output="sos")` + `sosfiltfilt`). Downsample to `1 ms` bins (`48` samples/bin) by taking `max(abs(xf))` per bin. Compute `le_norm = log10(e_ms + 1e-9) - median_filter(log10(e_ms + 1e-9), size=201)`.
3. **Windows:** `5` non-overlapping `30 s` windows per file: `t0 in {0, 30, 60, 90, 120}` s (leaving `30 s` tail for the `2.25 s` lag buffer).
4. **Direct-click triggers:** `find_peaks(le_norm[b0 : b0 + 30000], height=0.65, distance=260)` (units: ms). Window qualifies as **active** iff `len(pks) >= 12`. Dominant ICI `dom_ici = median(diff(sort(pks)))`.
5. **Coherent log-envelope stack:** Average `le_norm[b0 + p : b0 + p + 2210]` across triggers with valid full `2,210 ms` horizon (`cnt >= 10`). Subtract `median_filter(stk, size=61)`, scale by `1.4826 * median(abs(resid[20:])) + 1e-6` to obtain `z[0..2209]`. Zero out `z[0..19]`.
6. **Peak extraction & subversion guards:**
   - `find_peaks(z, height=z_thr, distance=12)`.
   - **Primary threshold (frozen from Dev calibration):** **`z_thr = 7.5, w_max = 7 ms`** (Dev: `0/64 = 0.0%` jitter `1-echo` FP, `0/64 = 0.0%` jitter `rz` FP, `0/64 = 0.0%` swap `rz` FP, `38/40 = 95.0%` planted 3-ear power at `-15 dB` bottom attenuation).
   - **Secondary sensitivity threshold (pre-registered):** **`z_thr = 6.5, w_max = 7 ms`** (Dev: `0/64 = 0.0%` jitter `rz` FP, `0/64 = 0.0%` swap `rz` FP, `5/64 = 7.8%` real `rz`, `95.0%` planted power).
   - Width `w` = full-width at half-maximum (`z > 0.5 * z[i]`). Reject peaks with `w > w_max`.
   - **ICI guard:** Reject peaks within `±35 ms` of `1 * dom_ici`, `2 * dom_ici`, or `3 * dom_ici` unless `z[i] >= 10.0` AND `w <= 6 ms`.
   - **Zone counts (for Gate 2):** Count surviving sharp non-ICI peaks in **Zone B (Unambiguous Bottom-Only: `[1120, 1752] ms`, width `632 ms`)** and **Zone C (Unphysical Beyond-Bottom Ceiling: `[1780, 2200] ms`, width `420 ms`)**.
   - **Physical candidate deduplication & double-surface guard:** Keep surviving peaks with `lag <= 1751.9 ms`, sorted by descending `z`, dropping any peak within `±10 ms` of an earlier kept peak `prev` **or** within `±10 ms` of `2 * prev` (rejects surface-double-bounce harmonics).
7. **Exact 2-equation straight-ray `(r, z_w)` solver:**
   - Given top two clean lags `(lag1, lag2)`, test both assignments `(ds=lag1, db=lag2)` and `(ds=lag2, db=lag1)` with `0 < ds < 2 * z_s` and `0 < db < 2 * (H - z_s)`.
   - Minimize residual of `[hypot(r, zw + z_s) - d0 - ds, hypot(r, 2*H - zw - z_s) - d0 - db]` (where `d0 = hypot(r, zw - z_s)`) using `scipy.optimize.least_squares` over bounds `r in [50, 20000] m`, `zw in [20, 2050] m`, multi-start grid `r0 in {1500, 4500, 9000}`, `z0 in {300, 800, 1300}`.
   - Accept as **`real_rz = 1`** iff best path closure residual `<= 15.0 m`. Mark `unique_bottom_zone = 1` if at least one of `(lag1, lag2)` falls in Zone B (`[1120, 1752] ms`) OR only one assignment yields a valid physical solution.
8. **Controls (computed on every active blind Test window):**
   - **Click-time jitter null (`jit_*`):** Fixed seed `20261228`; shift every trigger by `Uniform(-50, +50) ms` clipped to `[0, 29999]`, re-run steps 5–7 identically.
   - **Cross-file swapped-trigger null (`swap_*`):** Apply window `i`'s triggers to active window `(i + 1) % N_active` (preferring a different file whenever possible via shift to the next active window from a different file).
   - **Adjacent-window continuity (`adj_cont`):** For each `real_rz = 1` window at `t0`, check whether `t0 + 30 s` (same file, active) also yields `real_rz = 1` with sorted `(lag_a, lag_b)` matching within `(±20 ms, ±35 ms)`. Compare against shuffled-pair baseline (random non-adjacent active window pairs).
9. **Broadband Hilbert-peak polarity (reported descriptively, non-gating):** Using `[1000, 8000] Hz` zero-phase bandpass, align direct and echo to local Hilbert-envelope peaks within `±1.5 ms`, compute zero-shift signed correlation over `±2 ms`. Report honestly without claiming polarity discrimination if sea-surface dispersion keeps values near `0`.

## 4. Pre-Registered Verdict Gates (Primary Threshold: `z >= 7.5, w <= 7 ms`)

- **Gate 1 — 3-Ear Excess vs. Nulls (PASS requires ALL):**
  - `real_rz >= 20` solved 3-ear windows across `>= 4` distinct calendar months.
  - Paired exact McNemar/binomial `p < 0.01` AND count ratio `>= 5.0x` versus **jitter null**.
  - Paired exact McNemar/binomial `p < 0.01` AND count ratio `>= 5.0x` versus **swapped-trigger null**.
  - Leave-one-month-out (`LOMO`): minimum excess `> 0` and ratio `>= 3.0x` across every held-out month vs. both nulls.
- **Gate 2 — Physical Bottom Ceiling (`Zone B` vs. `Zone C`, PASS requires):**
  - Total sharp non-ICI peak rate per `100 ms` of bandwidth in **Zone B (`[1120, 1752] ms`, `632 ms`)** strictly exceeds **Zone C (`[1780, 2200] ms`, `420 ms`)** with exact one-sided binomial `p < 0.01` (null probability `p0 = 632 / (632 + 420) = 0.6008`).
- **Gate 3 — Continuity & Polarity (reported descriptively + secondary check):**
  - Adjacent-window continuity rate vs. shuffled-pair null.
  - Secondary `z >= 6.5, w <= 7 ms` table reported alongside primary without altering the primary Gate 1 / Gate 2 verdict.
- **Overall verdict rule:**
  - `PASS (3-ear verified)`: Gate 1 PASS **and** Gate 2 PASS.
  - `PARTIAL (excess without bottom-ceiling proof)`: Gate 1 PASS and Gate 2 FAIL (cannot rule out two simultaneous whales mimicking 2-echo pairs).
  - `FAIL / UNDERPOWERED`: Gate 1 FAIL (report exact counts, monthly supply, and secondary `z >= 6.5` sensitivity honestly).

## 5. Dev Calibration Record (`2016-07-24`–`2016-08-10`, `48` files, `64` active windows)

| Threshold | Real `1e` | Real `rz` | Jitter `1e` | Jitter `rz` | Swap `rz` | Zone B / C | Planted `-15 dB` `rz` power |
| --- | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `z >= 6.0, w <= 7` | 27/64 (42.2%) | 5/64 (7.8%) | 10/64 (15.6%) | 0/64 (0.0%) | 1/64 (1.6%) | 0 / 1 | 38/40 (95.0%) |
| `z >= 6.5, w <= 7` | 24/64 (37.5%) | 5/64 (7.8%) | 7/64 (10.9%) | 0/64 (0.0%) | 0/64 (0.0%) | 0 / 0 | 38/40 (95.0%) |
| `z >= 7.0, w <= 7` | 21/64 (32.8%) | 3/64 (4.7%) | 5/64 (7.8%) | 0/64 (0.0%) | 0/64 (0.0%) | 0 / 0 | 38/40 (95.0%) |
| **`z >= 7.5, w <= 7`** | **18/64 (28.1%)** | **2/64 (3.1%)** | **0/64 (0.0%)** | **0/64 (0.0%)** | **0/64 (0.0%)** | **0 / 0** | **38/40 (95.0%)** |
| `z >= 7.0, w <= 6` | 20/64 (31.2%) | 2/64 (3.1%) | 5/64 (7.8%) | 0/64 (0.0%) | 0/64 (0.0%) | 0 / 0 | 38/40 (95.0%) |

## 6. Pre-Registered Wave 2 Addendum (Active-Season Powered Replication)

**Frozen before downloading or inspecting any Wave 2 audio file.**

### 6.1 Motivation & Immutability of Wave 1
Wave 1 (plan `b2dd7f7ba5`, `120` blind Test files across `12` months) decoded with `0` errors and found `0 / 50` active files during polar winter (`2017-01` through `2017-05`). That left only `26 / 120` active files (`84` active `30 s` windows): primary `real_rz = 6/84 (7.1%, 3 months)` vs `0/84` jitter and `0/84` swap (`p = 0.0156`), `Zone B / Zone C = 0 / 0` (`p = 1.000`), verdict `FAIL / UNDERPOWERED`. All Wave 1 scripts and artifacts (`score.py`, `manifest.csv`, `test_windows.csv`, `results.txt`) remain completely untouched.

### 6.2 Deterministic Wave 2 Sample (`420` Strictly Disjoint Unseen Files)
- **Active months only:** `2016-08` (`20160811`..`20160831`), `2016-09`, `2016-10`, `2016-11`, `2016-12`, and `2017-07` (`20170701`..`20170718`). Dev dates (`<= 2016-08-10`) remain strictly excluded.
- **Disjointness:** Exclude all `120` filenames recorded in `experiments/midwater-three-ears/manifest.csv`.
- **Interior-midpoint sampling & spacing guard:** Within each of the `6` active months, sort remaining `.flac` files lexicographically (UTC timestamp order `YYYYMMDD-HHMMSS`) and select `70` interior-midpoint targets at `idx = int((k + 0.5) * len(avail) / 70)` for `k = 0..69`. Enforce a global minimum separation of `>= 4.0 h` (`>= 14,400 s`) between consecutive selected Wave 2 files across the full sorted `420`-file manifest (if a target timestamp is `< 14,400 s` after the previously accepted file, advance `idx` within that month until `>= 14,400 s` holds). Interior midpoints provide `~6.04 h` mean spacing even in the shortest month (`2017-07`, `424.6 h`) and `>= 8.7 h` across month boundaries, eliminating Wave 1's month-boundary clustering.
- **Manifest:** Record `file`, `gcs_path`, `month`, `date`, `utc_ts`, `size_bytes`, `md5_b64`, `crc32c`, and `month_total_avail` in `manifest_wave2.csv`. Delete every `.flac` immediately after decoding inside a `finally:` block; commit zero raw audio.

### 6.3 Frozen Scoring & Nulls
- Identical signal processing, thresholds (`z >= 7.5, w <= 7 ms` primary; `z >= 6.5, w <= 7 ms` secondary), ICI guard, double-surface guard, Zone B (`[1120, 1752] ms`, `632 ms`) and Zone C (`[1780, 2200] ms`, `420 ms`), and straight-ray `(r, z_w)` solver (`z_s = 808 m`, `H = 2,100 m`, `c = 1,475 m/s`, residual `<= 15.0 m`, bounds `r in [50, 20000] m`, `z_w in [20, 2050] m`) from Section 3.
- **Distinct fixed Wave 2 jitter seed:** `20261229`, applied deterministically in sorted `(manifest_idx, t0)` order after parallel download/decode completes.
- **Cross-file swapped-trigger null:** Apply window `i`'s triggers to the next active window from a **different file**.

### 6.4 Pre-Registered Wave 2 Verdict Gates (Primary: `z >= 7.5, w <= 7 ms`)
Wave 1 gates are retained without weakening, with an added independent-encounter (file-level) requirement:
- **Gate 1 (Window + Independent-Encounter Excess):**
  - `real_rz >= 20` solved 3-ear windows across `>= 4` distinct calendar months.
  - Window-level paired exact McNemar `p < 0.01` AND count ratio `>= 5.0x` versus **jitter null** AND versus **swapped-trigger null**.
  - Leave-one-month-out (`LOMO`): minimum excess `> 0` AND ratio `>= 3.0x` across every held-out month versus both nulls.
  - **Encounter-level independence:** `>= 10` distinct files (each `>= 4.0 h` apart) with `>= 1` primary `real_rz`, AND file-level paired exact McNemar `p < 0.01` versus **jitter null** AND versus **swapped-trigger null**.
- **Gate 2 (Physical Bottom Ceiling `Zone B > Zone C`):**
  - Sharp non-ICI peak rate per `100 ms` in **Zone B (`[1120, 1752] ms`, `632 ms`)** strictly exceeds **Zone C (`[1780, 2200] ms`, `420 ms`)** with exact one-sided binomial `p < 0.01` (`p0 = 632 / (632 + 420) = 0.6008`).
- **Additional pre-registered diagnostics (descriptive, non-gating):**
  - Adjacent-window continuity (`adj_cont`) on primary `real_rz` windows vs. cross-file non-adjacent `real_rz` pair match rate under the identical `(±20 ms, ±35 ms)` tolerance.
  - Solver-bound audit (`r_m >= 19,990 m`), reporting both total and interior (`r_m < 19,990 m`) counts.
  - Cross-echo click cepstrum `IPI` (`3.0–9.0 ms`, `[2000, 14000] Hz`, `12 ms` snippet `[i0 - 96 : i0 + 480]` around local Hilbert peak of direct, echo 1, and echo 2 clicks; real cepstrum `ifft(log(abs(fft(seg)) + 1e-9)).real` averaged across triggers over samples `[144..432]`, SNR = `peak / (1.4826 * MAD)`) on primary `real_rz` windows, reporting agreement when both SNRs `>= 2.0x` as a descriptive `T-3412`-style single-whale check.
  - Descriptive broadband Hilbert-peak polarity (`[1000, 8000] Hz`) as in Section 3.
- **Overall verdict rule:** `PASS` (Gate 1 PASS and Gate 2 PASS), `PARTIAL` (Gate 1 PASS and Gate 2 FAIL), or `FAIL` (Gate 1 FAIL).

