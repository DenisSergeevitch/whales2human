# Blind 24-minute intake pilot results: NOAA AFSC GOALS 2013 Gulf of Alaska sonobuoy archive (`ga13_gl01`)

2027-01-02, @antonakulov with Gemini Neon (Google Antigravity). Blind intake execution of the prespecified protocol frozen at commit `a82b728a80` in [plan.md](plan.md) (`0` bytes changed in `plan.md` since C1; SHA-256 `65d32ec138efa5631f56071b038cb4d270398e8e0a91659e1c87a0f3c5f6622d`). No discovery changed and no translation progress-bar check moves.

## Executive Verdict: `LOW_YIELD_ARCHIVE` (with a 100% hardware bifurcation between `53F co-of` and DIFAR buoys)

Under the prespecified protocol across `24` blind 1-minute slices (`24` distinct UTC calendar dates `2013-06-25` through `2013-07-18` from `24` unique sonobuoys along a single survey cruise, noting that distinct dates do not by themselves guarantee statistical independence; `240.0 MiB` = `251,658,240` bytes fetched via HTTP Range `0-10485759`, pinned in [manifest.csv](manifest.csv) and scored in [summary.txt](summary.txt)), the NOAA AFSC GOALS 2013 archive (`gs://noaa-passive-bioacoustic/afsc/audio/ga13/ga13_gl01/`) receives the prespecified verdict **`LOW_YIELD_ARCHIVE`**:

1. **Prespecified hardware gates pass for the primary broadband stratum (`DEEP_53F_CO`: `0/13` hardware failures, `< 4` gate; all slices: `10/24` failures, `< 12` gate; `0/24` clock-locked ticks; `0` echo-bound violations),** so the full archive does not trigger `HARDWARE_OR_UNSUITABLE`.
2. **However, hardware inspection exposes a sharp 100% split by sonobuoy model and mode:**
   - **All `13/13` `DEEP_53F_CO` (`AN/SSQ-53F`, `co-of` Calibrated Omni) slices pass `hw_integrity_ok`** with `0/13` DIFAR pilots, `0` narrowband tonal lines (`tonal_power_frac_sw = 0.0000` on all 13), and `-30 dB` spectral bandwidth metric `bw30` reaching `16.0-23.5 kHz` (`med_bw30 = 23.5 kHz`, `med_bw20 = 17.5 kHz`).
   - **All `11/11` non-`co-of` sonobuoys (`1/1` `DEEP_53F_DF`, `6/6` `DEEP_77C`, `4/4` `SHALLOW_77C`) show DIFAR pilot/subcarrier signatures (`11/11` `difar_pilot_detected`):** they carry `+29.20` to `+54.75 dB` pilot peaks in the `4,096`-pt FFT bin centered at `7.500 kHz` (`df = 11.72 Hz`; finer `1.365 s` spectra place the peaks at `7,497.1-7,501.5 Hz`), `+22.22` to `+34.74 dB` peaks near `15.0 kHz`, elevated spectral energy across `12-16 kHz` (consistent with DIFAR directional subcarrier sidebands), and `bw30 = 3.0-6.0 kHz` on **`10/11`** slices (`10/11` fail both `narrowband_fail` and `tonal_fail`). The one exception that passed `hw_integrity_ok` (`idx=24`, `SHALLOW_77C`, `SB#181`, `2013-07-18`, `bw20 = bw30 = 23.5 kHz`, `tonal_power_frac_sw = 0.3781`) still exhibits `difar_pilot_detected = 1` (`+29.20 dB` at `7.500 kHz`, `+22.22 dB` at `15.0 kHz`) alongside elevated wideband noise (detailed below). Across the `174` deployments marked `Success = 1` in `SonobuoyDeployments.xlsx`, `AN/SSQ-77C` (`68`) plus `53F df-of` (`4`) account for **`72/174` (`41.4%`) of successful deployed buoys** (this is the deployment-count share of those model/mode types, not a measured share of total archived recording duration).
3. **Deep-water candidate yield falls below `USABLE_ARCHIVE` thresholds (`clean_deep_train_dates = 1 < 3`, `clean_deep_confirmed_dates = 1 < 2`):**
   - Exactly **`1/13` (`7.7%`, 95% Wilson CI `1.4%-33.3%`) of clean deep broadband dates** (`1/20` = `5.0%` across all deep `>= 1,000 m` dates including the 7 DIFAR deep buoys) produced candidate trains: `2013-06-30` (`SB#38`, `3,895 m` ocean depth, `304 m` sensor depth) yielded `2` `USUAL_TRAIN`s (`med_ici = 0.7062 s` and `0.7427 s`), both passing `ECHO_PHYSICAL_PASS` (`z_in = 24.05` at `28.33 ms` and `z_in = 6.14` at `27.67 ms`, inside the `435.0 ms` physical bound).
   - **`0` `SLOW_TRAIN`s (`ICI >= 1.10 s`)** and **`0` `IPI_CONFIRMED` trains** were recovered across all 24 blind minutes (at `48 kHz`, sample lag resolution is `20.833 us`; neither candidate train on `SB#38` reached `z_ipi >= 5.0` or split-half agreement).
   - **Shallow shelf stratum (`SHALLOW_77C`, `131-260 m` depth):** `0/4` slices produced any `SW_CLICK` or `SW_TRAIN`. Because all `4` shallow slices are DIFAR buoys (`3/4` failed `hw_integrity_ok`) and no independent ground-truth species labels exist for these minutes, `0/4` is recorded as a descriptive stratum outcome and does **not** measure broadband detector specificity.

**Operational recommendation for `whales2human`:** Do **not** bulk-download `ga13_gl01` (`87.40 GB`) for unscreened sperm whale IPI or slow-click analysis. Any future targeted use of GOALS 2013 should restrict to `AN/SSQ-53F` calibrated-omni deployments (`93/174 = 53.4%` strict `co-of`, or `100/174 = 57.5%` if including the `7` `co-of-TIED`/`co-of-Tied` deployments among `Success = 1` buoys) and pre-screen dates using external cruise presence logs rather than blind minute scanning.

## Prespecified Verdict Gate Accounting

| Prespecified Gate | Observed | Threshold | Outcome |
| --- | ---: | --- | --- |
| Primary broadband stratum hardware fails (`DEEP_53F_CO`) | `0 / 13` | `>= 4 / 13` fails archive | PASS |
| Overall hardware integrity fails (all 24 slices) | `10 / 24` | `>= 12 / 24` fails archive | PASS (all 10 are DIFAR `77C` / `53F df-of`) |
| File-level `CLOCK_LOCKED_TICK` flags | `0 / 24` | `>= 6 / 24` fails archive | PASS |
| Candidate trains with `ECHO_BOUND_VIOLATION` | `0 / 2` | `>= 2` fails archive | PASS |
| Clean deep (`>= 1,000 m`) dates with `SW_TRAIN` | `1 / 13` clean (`1 / 20` all deep) | `>= 3` for `USABLE_ARCHIVE` | BELOW THRESHOLD |
| Clean deep dates with `IPI_CONFIRMED` or `ECHO_PHYSICAL_PASS` | `1 / 13` clean (`1 / 20` all deep) | `>= 2` for `USABLE_ARCHIVE` | BELOW THRESHOLD |
| Shallow shelf (`< 500 m`) `SW_TRAIN` dates (`4/4` DIFAR, `3/4` hw-fail) | `0 / 4` | descriptive control (not broadband specificity) | `0` trains |
| **Final Prespecified Verdict** | **`LOW_YIELD_ARCHIVE`** | — | **Frozen C1 rule** |

## Stratum Breakdown: Hardware Integrity, Bandwidth, DIFAR Carriers, and Detections

| Stratum | N | `hw_ok` | `nb_fail` | `tonal_fail` | `difar_pilot` | Med `bw20` / `bw30` (kHz) | Med `7.5` / `15.0 kHz` prom (dB) | Med `tonal_frac` (`2-16 kHz`) | `SW_CLICK` | `SW_TRAIN` |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| `DEEP_53F_CO` | 13 | `13/13` | 0 | 0 | `0/13` | `17.5 / 23.5` | `1.45 / 1.56` | `0.0000` | 25 | 2 |
| `DEEP_53F_DF` | 1 | `0/1` | 1 | 1 | `1/1` | `3.5 / 6.0` | `50.73 / 27.93` | `0.7379` | 0 | 0 |
| `DEEP_77C` | 6 | `0/6` | 6 | 6 | `6/6` | `3.0 / 3.5` | `53.20 / 31.86` | `0.8755` | 0 | 0 |
| `SHALLOW_77C` | 4 | `1/4` | 3 | 3 | `4/4` | `3.0 / 3.2` | `49.06 / 26.21` | `0.7343` | 0 | 0 |

### Time-Domain & VHF Radio-Link Findings (All 24 Slices)

- **Format & bit depth resolved:** All `24/24` FLAC `STREAMINFO` headers and decoded prefixes verify exact `48,000 Hz`, `1-channel`, **`16-bit`** signed PCM (resolving the blank `SAMPLE_BITS` field in `GA13_SB_GL01.json`), with `total_samples = 28,800,000` (`600.000 s` full recordings) and exact `2,880,000`-sample (`60.000000 s`) decoded prefixes.
- **Zero hard digital defects:** `0/24` `dc_fail` (`|dc_ppm| <= 929.2`), `0/24` `clip_fail` (`clip_exact_n` ranges from `0` to `7`, far below the `288` sample ceiling), `0/24` `dropout_fail` (`0` flatline `1 ms` blocks across all `1,440,000` 1-ms blocks scanned), and `0/24` `vhf_dropout_fail`.
- **Deployment-age check (`early` vs `mid`):** No severe VHF carrier dropout differentiated `early` (`idx=1`, 2nd `600 s` file: `med_sust_span_db = 1.12 dB`, `med_rms_dbfs = -14.06 dBFS`, `vhf_fail = 0/12`) from `mid` (`idx = M // 2`: `med_sust_span_db = 1.45 dB`, `med_rms_dbfs = -14.19 dBFS`, `vhf_fail = 0/12`).
- **Elevated RMS levels, `clip_99` excursions, and `SB#181` spectral anomaly:** Six high-RMS slices (`rms_db = -9.41` to `-11.76 dBFS` on slices `01, 08, 09, 10, 11, 24`) show substantial near-full-scale excursions (`clip_99 = 357-2,532` samples); slice `06` (`SB#38`) also had `clip_99 = 367` despite a lower overall `rms_db = -16.94 dBFS`, and slice `01` (`2013-06-25`, `SB#8`) showed `vhf_step = 12.99 dB` and `9` sustained bursts (`< 30` fail threshold). On slice `24` (`2013-07-18`, `SHALLOW_77C`, `SB#181`), the four upper band medians (`2-6 / 6-12 / 12-16 / 16-23.5 kHz`) are `-64.64 / -64.80 / -53.78 / -64.22 dBFS/Hz` (elevated wideband levels across `2-12` and `16-23.5 kHz` plus a `+11 dB` rise in `12-16 kHz`). Under the `500 Hz` sub-band rule in [plan.md](plan.md), `ref_omni_db = max(B_sub[0..2]) = -46.52 dBFS/Hz` and `min(B_sub[3..45]) = -66.26 dBFS/Hz` (maximum drop `19.74 dB`, well within the `<= 20.0 dB` and `<= 30.0 dB` pass conditions, where a sub-band fails only if it drops strictly `> 20.0` or `> 30.0 dB` below `ref_omni_db`); combined with `tonal_power_frac_sw = 0.3781 < 0.50`, slice `24` passed `nb_fail = 0` and `tonal_fail = 0` (`bw20 = bw30 = 23.5 kHz`), while `difar_pilot_detected = 1` (`+29.20 dB` in the `7.500 kHz` bin, `+22.22 dB` near `15.0 kHz`) still identifies DIFAR telemetry.

### Spectral Structure of `53F co-of` vs DIFAR (`77C` and `53F df-of`)

- On all `13/13` `DEEP_53F_CO` buoys, median spectral density rolls off from `OMNI_LOW` (`-49.40` to `-59.60 dBFS/Hz`) through `SW_LOW` (`-51.46` to `-71.65`), `SW_MID` (`-58.35` to `-79.27`), `SW_HIGH` (`-61.31` to `-82.70`), and `HF` (`-62.06` to `-87.45`), with **zero** narrowband lines `>= 12 dB` in `1-23.5 kHz`.
- On the `10/11` DIFAR slices that failed `nb_fail` and `tonal_fail` (`6/6` `DEEP_77C`, `1/1` `DEEP_53F_DF`, `3/4` `SHALLOW_77C`), `SW_LOW` (`2-6 kHz`) drops **`21.71-31.36 dB`** (`21.7-31.4 dB`; max `31.36 dB` on `idx=23`) below `OMNI_LOW` (`-76.31` to `-88.57 dBFS/Hz`), `SW_MID` (`6-12 kHz`) stays at `-81.96` to `-87.92 dBFS/Hz` outside the `+48.39` to `+54.75 dB` `7.500 kHz` bin peak, and `SW_HIGH` (`12-16 kHz`) rises by **`19.28-24.94 dB`** above `SW_MID` (`-58.39` to `-65.82 dBFS/Hz`), matching DIFAR directional subcarrier sidebands around `15.0 kHz`; `72.0-92.6%` of `2-16 kHz` median power sits inside the masked narrowband pilot/subcarrier bins (`tonal_power_frac_sw = 0.7201-0.9260`).

## Candidate Sperm Whale Trains (Prespecified Module 4 & 5)

| Train ID | Date (`SB#`, Stratum) | Window (s) | `n` | Tempo | Med ICI (s) | CV / IQR (s) | Med SNR / `SW-HF` (dB) | Med Peak Freq (kHz) / `tconc` | IPI (ms) / `z_ipi` (even / odd ms) | `IPI_CONFIRMED` | Echo `z_in` @ lag (ms) / `z_out` (bound `435 ms`) | Echo Status |
| ---: | --- | --- | ---: | --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| 01 | `2013-06-30` (`SB#38`, `DEEP_53F_CO`) | `40.549-45.820` | 8 | `USUAL_TRAIN` | `0.7062` | `0.1864 / 0.1674` | `12.82 / +5.42` | `3.375 / 0.2054` | `4.9167 / 3.15` (`4.9792 / 6.2708`) | `0` | `24.05 @ 28.33` / `4.74 @ 640.33` | `ECHO_PHYSICAL_PASS` |
| 02 | `2013-06-30` (`SB#38`, `DEEP_53F_CO`) | `55.097-58.609` | 6 | `USUAL_TRAIN` | `0.7427` | `0.1558 / 0.1302` | `14.56 / +6.92` | `4.312 / 0.2767` | `3.2708 / 1.96` (`5.9167 / 3.8750`) | `0` | `6.14 @ 27.67` / `5.32 @ 493.67` | `ECHO_PHYSICAL_PASS` |

Both candidate trains on `2013-06-30` (`SB#38`, `56.2612 N, 144.5497 W`, `3,895 m` water depth, `304 m` sensor depth) have low median peak frequencies (`3.375` and `4.312 kHz`), moderate median SNRs (`12.82` and `14.56 dB`), unconfirmed IPI (`z_ipi = 3.15` and `1.96 < 5.0`), and a secondary stacked envelope peak near `28 ms` (`28.33 ms`, `z_in = 24.05`; `27.67 ms`, `z_in = 6.14`), which is compatible with the `435.0 ms` physical surface-echo upper bound (`2 * 304 m / 1,465 m/s` plus margin). Compatibility with the bound does **not** by itself prove that the `~28 ms` peak is a surface reflection, nor does it establish species identity, foraging state, source range, or why SNR is moderate and IPI unconfirmed (for illustration only, under a conditional straight-ray geometry at `z_h = 304 m` and an assumed source depth of `500 m`, a `28 ms` surface lag corresponds to `~7.3 km` slant range).

**Prespecified protocol boundary notes:** In Module 3, interior scan frame `j = 22,236` corresponds to frame start time `59.296 s` (and periodic Hann weighting vanishes at exact frame edges, so edge-centered peaks are not guaranteed detectable). In Module 5, the `>= 350 ms` next-click guard acts on the post-`250 ms` shadow-collapsed retained `SW_CLICK` sequence.

## Exploratory Post-Scoring Diagnostics (Not Part of Frozen Scoring)

All checks in this section are strictly **exploratory post-scoring diagnostics** performed after freezing [plan.md](plan.md) and scoring [summary.txt](summary.txt), and do not alter the prespecified counts or verdict:

1. **Exact ablation removing ONLY `sw_over_lf_db >= 3.0` across the `13` `DEEP_53F_CO` slices:** On `DEEP_53F_CO`, the ratio of mean Welch median PSD `P_med` in `0.5-1.5 kHz` (bins `43..128`) to `2-16 kHz` (bins `172..1365`) spans **`4.46-18.52 dB`**. Re-running the full remaining detector and train-building pipeline (including `250 ms` shadow collapse and `CV in [0.015, 0.35]`) with ONLY the `sw_over_lf` gate removed yields:
   - **`2013-06-25` (`SB#8`, `idx=01`):** `18` clicks (`12` retained) form `1` additional usual-tempo candidate train (`50.092-53.180 s`, `n = 7`, `med_ici = 0.4743 s`, `CV = 0.3168`, `z_in = 32.56` at `55.00 ms`, `z_out = NA` with no valid bins past `435 ms` under the next-click guard, IPI unconfirmed at `z_ipi = 2.80`); given `burst_n = 9` / `vhf_step = 12.99 dB` on `SB#8`, static contamination remains possible and species identity is not established.
   - **`2013-06-30` (`SB#38`, `idx=06`):** `70` clicks (`45` retained) yield `2` passing usual-tempo trains (`32.911-40.549 s`, `n = 13`, `med_ici = 0.6250 s`, `CV = 0.0542`, `z_in = 6.31` at `27.67 ms`, `z_ipi = 2.17`; and `52.404-58.556 s`, `n = 10`, `med_ici = 0.6899 s`, `CV = 0.1267`, `z_in = 21.94` at `28.33 ms`, `z_ipi = 2.28`), plus an intervening cluster (`42.454-50.039 s`, `n = 10`) rejected as `TRAIN_IRREGULAR` (`CV = 0.40242 > 0.35`).
   - **`2013-07-10` (`SB#112`, `idx=16`):** `19` raw clicks (`20.57-58.71 s`) and `17` retained clicks (`20.57-58.65 s`) include multi-second gaps (`5.40 s` and `8.70 s` inside `20.57-40.16 s`), and the longest contiguous `0.35-2.50 s` cluster (`36.159-46.651 s`, `n = 10`, `med_ici = 0.8547 s`) is **rejected as `TRAIN_IRREGULAR` (`CV = 0.37454 > 0.35`)**.
   - **High-peak slices `08` (`SB#54`, `2013-07-02`) and `11` (`SB#75`, `2013-07-05`):** Triple-gate rejections (`snr < 10`, `swlf < 3`, `loc < 8`) account for **`205/212`** and **`531/534`** accepted peaks respectively (`0` clicks pass even with `sw_over_lf` removed).
2. **Threshold-sweep comparison and verdict robustness (exploratory post-scoring):**
   - **Frozen `+3.0 dB` plan:** `1/13` clean deep broadband dates (`2013-06-30`), `2` usual trains, `0` slow trains, `0` `IPI_CONFIRMED`.
   - **Full removal of `sw_over_lf`:** `2/13` dates (`2013-06-25` and `2013-06-30`), `3` usual trains, `0` slow trains, `0` `IPI_CONFIRMED`.
   - **Post-hoc counterexample at `-1.0 dB`:** lowering the `sw_over_lf` threshold to `-1.0 dB` produces `1` `IPI_CONFIRMED` train on `2013-06-30` (`SB#38`, `42.454-45.820 s`, `n = 6`, `med_ici = 0.6674 s`, `CV = 0.0515`, `IPI = 5.8958 ms`, `z_ipi = 5.12`, `even/odd = 5.8958 / 5.8542 ms`, `echo = 28.33 ms` at `z_in = 31.32`; reported strictly as a post-hoc numerical sensitivity example, without claiming biological confirmation). Across the entire `sw_over_lf` sweep, deep yield never exceeds `2/13` dates (`< 3` required for `USABLE_ARCHIVE`) and slow trains remain `0`, so the date-count verdict `LOW_YIELD_ARCHIVE` is unchanged.

## Metadata Discrepancies Resolved Against Audio

- `GA13_SB_GL01.json` leaves `SAMPLE_BITS` blank -> resolved empirically as **`16-bit`** PCM across all `24/24` slices.
- `GA13_SB_GL01.json` lists `high_freq = 28000` Hz (above `24,000 Hz` Nyquist at `48 kHz`) -> observed `bw30` is `16.0-23.5 kHz` on `13/13` `53F co-of` slices, **`3.0-6.0 kHz`** on `10/11` DIFAR (`77C` / `53F df-of`) slices, and `23.5 kHz` on high-noise DIFAR slice `SB#181`.
- `GA13_SB_GL01.json` `CHANNEL_START = 2013-06-23T21:55:27` precedes the first archived file (`2013-06-24T21:55:20`) by **`23:59:53` (`~24 h`)**; `GA13_SB_GL01_file_mapping.xlsx` lists `1,900` `.wav` entries whereas GCS holds `1,863` `.flac` + `11` `.wav` (`26` mapped files absent).

## Replay and Independent Verification

Audio slices (`24 x 10,485,760` bytes = `240.0 MiB`) are kept strictly outside Git and pinned by exact GCS URL, byte range, size, and SHA-256 in [manifest.csv](manifest.csv) (file SHA-256 `cd5ec47ec3c7f22428f6a8c69075d0387a3a901f957cbd6e3498a71da941458d`). Runtime requirements: **`Python 3.11+` (standard library only)** plus external CLIs **`flac`** (used by [analyze.py](analyze.py)) and **`ffmpeg`** (used by [recount.py](recount.py)). Both [analyze.py](analyze.py) (iterative radix-2 FFT, `_sumprod` probe basis, zero-padded FFT autocorrelation) and [recount.py](recount.py) (no cross-imports or shared project code; recursive FFT, Goertzel resonator scan, direct time-domain autocorrelation) verify the frozen [plan.md](plan.md) SHA-256, frozen [manifest.csv](manifest.csv) SHA-256, 24-row uniqueness and plan match, and all 24 slice SHA-256 digests fail-closed before decoding FLAC #1, and contain zero `assert` statements. Additionally, [recount.py](recount.py) enforces symmetric rejection of `nan`/`+inf`/`-inf` tokens across both expected and actual `summary.txt` lines (while preserving `NA`).

```sh
# 1. Synthetic unit tests for both independent implementations (including under -O)
OMP_NUM_THREADS=1 python3 -I -B -O experiments/alaska-goals-intake/analyze.py --self-test
OMP_NUM_THREADS=1 python3 -I -B -O experiments/alaska-goals-intake/recount.py --self-test

# 2. Recompute summary.txt without writing and verify zero diff (set WHALES_DATA_DIR to the 24 cached FLAC prefixes)
WHALES_DATA_DIR=/path/to/w2h-cache-w28-alaska OMP_NUM_THREADS=1 \
  python3 -I -B experiments/alaska-goals-intake/analyze.py --no-write \
  | diff -u experiments/alaska-goals-intake/summary.txt -

# 3. Independent end-to-end recount verifying 100% of lines (91/91, 0 skipped, 0 discrepancies)
WHALES_DATA_DIR=/path/to/w2h-cache-w28-alaska OMP_NUM_THREADS=1 \
  python3 -I -B experiments/alaska-goals-intake/recount.py
```

### Verification Status

- `analyze.py --self-test` (normal and `-O`): **PASS** (`8/8` synthetic modules verified, including `plan.md` SHA-256 and duplicate-row manifest fail-closed guards).
- `analyze.py --no-write`: **PASS** (`0` diff against [summary.txt](summary.txt)).
- `recount.py --self-test` (normal and `-O`): **PASS** (`6/6` independent checks verified, including symmetric `nan`/`±inf` guard, tamper detection, and `plan.md`/manifest guards).
- `recount.py`: **PASS** (`91/91` lines verified, `100.0%`, `0` skipped, `0` discrepancies).
- `git diff a82b728a80..HEAD -- experiments/alaska-goals-intake/plan.md`: **`0` bytes** (frozen blind plan intact).
- Non-overlap & credit: [SOURCES.md](../../SOURCES.md) and shared ledgers are intentionally untouched pending read-only cross-audit; prior archive-audit template [mbarc-flip-array.md](../../theories/failed/mbarc-flip-array.md).
