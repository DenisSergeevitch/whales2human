# Blind 24-minute intake pilot of the EMSO-ERIC / PLOCAN ESTOC acoustic archive (Canary Islands, 256 kHz / 24-bit)

2027-01-02, @antonakulov with Gemini Neon (Google Antigravity). Prespecified blind intake audit frozen before downloading any byte of audio.

## Purpose, scope, and non-overlap

This prespecified pilot evaluates whether the newly published open underwater acoustic archive from the **ESTOC** deep-ocean mooring north of Gran Canaria (Canary Islands, Macaronesia) is technically clean and biologically productive enough to serve as a new cross-oceanic sperm whale dataset for `whales2human`. No biological hypothesis about sperm whale communication or listener behavior is scored here, no discovery changes, and no translation progress-bar check moves.

- **Source:** EMSO-ERIC / Oceanic Platform of the Canary Islands (PLOCAN, EDMO 3497, ROR `https://ror.org/04avat194`), dataset `OS_ESTOC_20240217-20260417_D_NOYS_90-150m` ("ESTOC Acoustic Data (at 90 and 150m) 2024-2026", published `2026-11-03`).
- **Principal Investigator and contributors:** Silvana Neves (PI); Andres Cianca, Eric Delory, Pablo Fernandez, Raquel Suarez, Veronica Arnone.
- **License:** `CC-BY-4.0` (`https://spdx.org/licenses/CC-BY-4.0`), verified directly from ERDDAP global metadata.
- **Metadata and file endpoints:**
  - ERDDAP metadata: `https://erddap.emso.eu/erddap/info/OS_ESTOC_20240217-20260417_D_NOYS_90-150m/index.csv`
  - ERDDAP day index: `https://erddap.emso.eu/erddap/tabledap/OS_ESTOC_20240217-20260417_D_NOYS_90-150m.csv`
  - Public WAV directory root: `https://datafiles.plocan.eu/acoustics/ESTOC_public/`
- **Station geometry:** `29.1835 N, 15.4205 W` (`ESTOC_ODAS_Mooring_Platform`, WMO `1300471`, GOOS `0-22000-0-1300471`), subsurface mooring over deep abyssal ocean (~3,670 m published ESTOC site depth; ERDDAP explicitly pins sensor depths `90.0 m` and `150.0 m`).
- **Non-overlap with existing repository sources:** Checked against [SOURCES.md](../../SOURCES.md). Neither ESTOC, PLOCAN, EMSO-ERIC, nor Canary Islands 2024-2026 recordings appear in `SOURCES.md`. All 24 selected recordings are completely unseen prior to this commit.
- **Prior archive-audit template:** Follows the hardware-first intake discipline established in [mbarc-flip-array.md](../../theories/failed/mbarc-flip-array.md), adapted to a single-channel 256 kHz mooring where the core questions are instrument integrity, spectral noise floor, clock-tick artifacts, sperm whale versus delphinid/beaked-whale click separation, high-resolution IPI measurability (`3.90625 us`), and physical surface-echo consistency (`<= 2 * depth / c`).

## Pre-download metadata audit (0 bytes of audio fetched)

All findings in this section come strictly from the ERDDAP CSV metadata/table, HTML directory listings of the 24 selected days, and HTTP `HEAD` headers (zero audio bytes downloaded before freezing this plan):

1. **Deployment 1 (`ESTOC_Feb2024_2025`, nominal depth 90.0 m):**
   - Instrument: `SylenceLP_SN2304018` (RTSYS SYLENCE-LP with Colmar GP1190MR-LP SN150, sensitivity `-183.09 dB re 1 V/uPa`).
   - Duty cycle: 60 s recording, 660 s sleep (`5 x 1 min/hour`, ~8.3%, 12-minute nominal cadence `:00/:12/:24/:36/:48`, 120 nominal files/day).
   - ERDDAP coverage: **354 day folders** spanning `2024-02-17` through `2025-02-06` (356 calendar days; 2 missing days `2024-12-24` and `2024-12-25`; 3 partial-coverage days `2024-11-12` starting `20:36:00Z`, `2024-12-26` starting `10:12:00Z`, and `2025-02-06` ending `17:13:00Z`). Minor metadata discrepancy noted: ERDDAP global `summary` states end date `03/02/2025` while the index table continues through `2025-02-06`.
   - Directory regularity across the 12 selected days: **12/12 days** have exact `120/120` nominal on-grid files (`0` off-grid or short files). All 12 selected URLs return HTTP `200`, `Accept-Ranges: bytes`, and exact `Content-Length = 46,080,512` bytes (`512`-byte expected header + `46,080,000` bytes = `60.000000 s` at `256,000 Hz`, 24-bit mono PCM).
2. **Deployment 2 (`ESTOC_Abr2025_2026`, nominal depth 150.0 m):**
   - Instrument: `SylenceLP_SN2304022` (RTSYS SYLENCE-LP with Colmar GP1190MR-LP SN149, sensitivity `-183.41 dB re 1 V/uPa`).
   - Duty cycle: **300 s recording, 1500 s sleep** (`2 x 5 min/hour`, ~16.6%, 30-minute nominal cadence `:00/:30`, 48 nominal files/day).
   - ERDDAP coverage: **366 day folders** spanning `2025-04-17` through `2026-04-17` (366 calendar days, 0 missing days; 17 days have non-modal start/end times, including boundary days `2025-04-17` and `2026-04-17`).
   - Filename timezone convention: ERDDAP explicitly documents that `ESTOC_Abr2025_2026` filenames use fixed `UTC+01:00` while folder `time`/`time_end` use `UTC+00:00`.
   - Directory regularity across the 12 selected days: **9/12 days** contain off-cadence or short split files (`44` extra/short files total, range `0..19` per day, peaking on `2025-06-09` with `66` total WAVs = `47` nominal + `19` off-grid/short; only `3/12` days have clean `48/48`). All 12 selected nominal-grid target URLs return HTTP `200`, `Accept-Ranges: bytes`, and exact `Content-Length = 230,400,512` bytes (`512`-byte expected header + `230,400,000` bytes = `300.000000 s`).
3. **Pre-download timestamp observation to audit in WAV headers:** In both deployments, HTTP `Last-Modified` on all 24 selected URLs sits at `filename_time - 3601 s` (fixed `-1 h 1 s` year-round in winter and summer), even in Deployment 1 where ERDDAP treats filenames as `UTC+00:00`. In C2 we will record all auxiliary WAV header chunks (e.g., `LIST`/`INFO`/`bext`/`JUNK`) to check whether internal recorder timestamps clarify this offset.
4. **Equal-exposure byte-range acquisition rule:** To sample **exactly 24 one-minute (`60.000000 s`) recordings** with matched duration across both depths and ~1.11 GB total transfer (`1,105,932,288` bytes):
   - For Deployment 1 (90 m, 60 s native files), download the complete file (`46,080,512` bytes, `bytes=0-46080511`).
   - For Deployment 2 (150 m, 300 s native files), download the verbatim raw prefix `bytes=0-46080511` (`46,080,512` bytes via HTTP `Range`), retaining the unmodified 512-byte RIFF/WAV header plus the exact first `60.000000 s` (`15,360,000` samples) of PCM. If any file's parsed `data_offset` differs from `512`, it is flagged as a WAV header integrity failure rather than silently misaligned.

## Frozen deterministic 24-file stratified sample

Selection was generated strictly before downloading any audio using CPython `random.Random(20270102)`:

1. Exclude the 4 deployment/recovery boundary days (`2024-02-17`, `2025-02-06`, `2025-04-17`, `2026-04-17`) and 2 partial-outage ERDDAP days (`2024-11-12`, `2024-12-26`).
2. Group remaining ERDDAP day folders by `(deployment, calendar_month)` for `calendar_month = 01..12` in chronological deployment order (`ESTOC_Feb2024_2025`, then `ESTOC_Abr2025_2026`).
3. For each deployment, shuffle the 12 two-hour UTC diel bins `[0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22]` via `rng.shuffle` so all 24 hours of the diel cycle are covered evenly once per deployment.
4. For each month `01..12`: draw one eligible day via `rng.choice(sorted_days)`, draw `target_hour = bin_start + rng.randint(0, 1)`, and draw `target_min` from `{0, 12, 24, 36, 48}` (Dep 1) or `{0, 30}` (Dep 2).
5. From that day's HTML directory listing, select the nominal-size (`44M` in Dep 1, `220M` in Dep 2), on-cadence (`ss <= 15`) WAV file with minimum circular UTC time-of-day distance to `target_hour:target_min` (ties broken by earliest filename).

All 24 selected recordings fall on **24 distinct calendar dates** (12 per deployment, 1 per calendar month per deployment, 1 per 2-hour UTC bin per deployment):

| # | Deployment | Depth (m) | Month | Folder date | UTC start | Nominal file | Day WAVs (nom/off) | Remote bytes | Byte range fetched |
| ---: | --- | ---: | ---: | --- | --- | --- | --- | ---: | --- |
| 1 | `ESTOC_Feb2024_2025` | 90 | 01 | 2025-01-22 | 2025-01-22T15:36:03Z | `channelA_2025-01-22_15-36-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 2 | `ESTOC_Feb2024_2025` | 90 | 02 | 2024-02-26 | 2024-02-26T21:00:03Z | `channelA_2024-02-26_21-00-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 3 | `ESTOC_Feb2024_2025` | 90 | 03 | 2024-03-15 | 2024-03-15T17:12:03Z | `channelA_2024-03-15_17-12-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 4 | `ESTOC_Feb2024_2025` | 90 | 04 | 2024-04-07 | 2024-04-07T18:12:03Z | `channelA_2024-04-07_18-12-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 5 | `ESTOC_Feb2024_2025` | 90 | 05 | 2024-05-15 | 2024-05-15T22:48:03Z | `channelA_2024-05-15_22-48-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 6 | `ESTOC_Feb2024_2025` | 90 | 06 | 2024-06-26 | 2024-06-26T13:24:03Z | `channelA_2024-06-26_13-24-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 7 | `ESTOC_Feb2024_2025` | 90 | 07 | 2024-07-19 | 2024-07-19T09:48:03Z | `channelA_2024-07-19_09-48-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 8 | `ESTOC_Feb2024_2025` | 90 | 08 | 2024-08-14 | 2024-08-14T11:48:03Z | `channelA_2024-08-14_11-48-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 9 | `ESTOC_Feb2024_2025` | 90 | 09 | 2024-09-27 | 2024-09-27T02:48:03Z | `channelA_2024-09-27_02-48-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 10 | `ESTOC_Feb2024_2025` | 90 | 10 | 2024-10-27 | 2024-10-27T05:48:03Z | `channelA_2024-10-27_05-48-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 11 | `ESTOC_Feb2024_2025` | 90 | 11 | 2024-11-29 | 2024-11-29T00:00:03Z | `channelA_2024-11-29_00-00-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 12 | `ESTOC_Feb2024_2025` | 90 | 12 | 2024-12-20 | 2024-12-20T06:00:03Z | `channelA_2024-12-20_06-00-03.wav` | 120 (120/0) | 46,080,512 | `0-46080511` |
| 13 | `ESTOC_Abr2025_2026` | 150 | 01 | 2026-01-13 | 2026-01-13T07:30:03Z | `channelA_2026-01-13_08-30-03.wav` | 51 (48/3) | 230,400,512 | `0-46080511` |
| 14 | `ESTOC_Abr2025_2026` | 150 | 02 | 2026-02-09 | 2026-02-09T14:00:03Z | `channelA_2026-02-09_15-00-03.wav` | 49 (48/1) | 230,400,512 | `0-46080511` |
| 15 | `ESTOC_Abr2025_2026` | 150 | 03 | 2026-03-15 | 2026-03-15T05:00:03Z | `channelA_2026-03-15_06-00-03.wav` | 51 (48/3) | 230,400,512 | `0-46080511` |
| 16 | `ESTOC_Abr2025_2026` | 150 | 04 | 2025-04-30 | 2025-04-30T22:30:03Z | `channelA_2025-04-30_23-30-03.wav` | 54 (48/6) | 230,400,512 | `0-46080511` |
| 17 | `ESTOC_Abr2025_2026` | 150 | 05 | 2025-05-14 | 2025-05-14T03:00:03Z | `channelA_2025-05-14_04-00-03.wav` | 49 (48/1) | 230,400,512 | `0-46080511` |
| 18 | `ESTOC_Abr2025_2026` | 150 | 06 | 2025-06-09 | 2025-06-09T00:30:03Z | `channelA_2025-06-09_01-30-03.wav` | 66 (47/19) | 230,400,512 | `0-46080511` |
| 19 | `ESTOC_Abr2025_2026` | 150 | 07 | 2025-07-16 | 2025-07-16T21:30:03Z | `channelA_2025-07-16_22-30-03.wav` | 51 (46/5) | 230,400,512 | `0-46080511` |
| 20 | `ESTOC_Abr2025_2026` | 150 | 08 | 2025-08-21 | 2025-08-21T09:00:03Z | `channelA_2025-08-21_10-00-03.wav` | 49 (47/2) | 230,400,512 | `0-46080511` |
| 21 | `ESTOC_Abr2025_2026` | 150 | 09 | 2025-09-29 | 2025-09-29T11:00:03Z | `channelA_2025-09-29_12-00-03.wav` | 48 (48/0) | 230,400,512 | `0-46080511` |
| 22 | `ESTOC_Abr2025_2026` | 150 | 10 | 2025-10-20 | 2025-10-20T18:00:03Z | `channelA_2025-10-20_19-00-03.wav` | 48 (48/0) | 230,400,512 | `0-46080511` |
| 23 | `ESTOC_Abr2025_2026` | 150 | 11 | 2025-11-07 | 2025-11-07T12:30:03Z | `channelA_2025-11-07_13-30-03.wav` | 50 (46/4) | 230,400,512 | `0-46080511` |
| 24 | `ESTOC_Abr2025_2026` | 150 | 12 | 2025-12-21 | 2025-12-21T16:30:03Z | `channelA_2025-12-21_17-30-03.wav` | 48 (48/0) | 230,400,512 | `0-46080511` |

URL template: `https://datafiles.plocan.eu/acoustics/ESTOC_public/{deployment}/{YYYY}/{MM}/{DD}/{filename}`. Raw WAV slices stay strictly outside Git (resolved via `WHALES_DATA_DIR`); exact SHA-256 checksums, remote ETags, `Last-Modified`, and fetched byte lengths are recorded in `manifest.csv` in commit C2.

## Exact prespecified analysis rules

All computation uses CPython 3.11+ standard library only (`python3 -I -B`), processing one file at a time with zero external dependencies. Let `fs = 256,000 Hz`, `N = 15,360,000` samples (`60.000000 s`), and `EPS = 1e-30` inside every `log10(max(val, EPS))` or division floor. For any sorted sequence `s` of length `m >= 1` and quantile `q in [0, 1]`, define linear-interpolated quantile `Q(s, q) = s[lo] + (pos - lo) * (s[hi] - s[lo])` where `pos = q * (m - 1)`, `lo = floor(pos)`, `hi = ceil(pos)`; `median(s) = Q(s, 0.5)` and `IQR(s) = Q(s, 0.75) - Q(s, 0.25)`. Define sample standard deviation `stdev(s)` with denominator `m - 1` and robust scale `MAD_sigma(s) = 1.4826 * median(|v - median(s)|)`.

### 1. WAV header and hardware integrity tests

1. **SHA-256 and size pin:** Verify each cached file against `manifest.csv` (`sha256` and exact `fetched_bytes == 46,080,512`) before reading PCM.
2. **RIFF/WAV chunk audit (`header_ok`):** Require bytes `0..3 == b"RIFF"`, `8..11 == b"WAVE"`, sequential chunks starting at byte 12 (2-byte aligned) containing `fmt ` and `data`, with `audio_format == 1` (PCM), `channels == 1`, `sample_rate == 256000`, `bits_per_sample == 24`, `block_align == 3`, `byte_rate == 768000`, `data_offset == 512`, `available_pcm_bytes == 46,080,000`, and `header_data_bytes == 46,080,000` (Dep 1, 90 m) or `230,400,000` (Dep 2, 150 m). Record all non-`fmt `/non-`data` chunk IDs.
3. **Sample unpacking:** Unpack all `15,360,000` signed 24-bit little-endian integers `s[i] in [-8,388,608, +8,388,607]` and normalize `x[i] = s[i] / 8,388,608.0`.
4. **DC offset:** `dc_fs = sum(s) / (N * 8,388,608.0)`, `dc_ppm = dc_fs * 1e6`. Flag `dc_fail` if `|dc_fs| > 0.01` (`> 10,000 ppm`).
5. **Broadband AC RMS and peak:** `ac_var = max(sum(x[i]^2) / N - dc_fs^2, EPS)`, `rms_dbfs = 10 * log10(ac_var)`; `peak_abs = max(|s[i]|) / 8,388,608.0`, `peak_dbfs = 20 * log10(max(peak_abs, EPS))`.
6. **Full-scale clipping:** `clip_exact_n = count(|s[i]| >= 8,388,607)` (`-8,388,608` or `+8,388,607`), `clip_99_n = count(|s[i]| >= 8,304,721)`. Flag `clip_fail` if `clip_exact_n > 1,536` (`> 0.01%` of samples).
7. **Flatline / zero-dropout runs:** Partition `N` samples into `60,000` consecutive `1.0 ms` (`256`-sample) blocks. A block is flatline if `min(block) == max(block)`. Record `flatline_1ms_n` and longest consecutive run `max_flatline_run_ms`. Flag `dropout_fail` if `max_flatline_run_ms >= 10` or `flatline_1ms_n >= 100`.
8. **File hardware gate:** `hw_integrity_ok = header_ok and (not dc_fail) and (not clip_fail) and (not dropout_fail)`.

### 2. Noise-floor PSD in bands and tonal electronic lines

1. Extract `60` non-overlapping `W_psd = 4,096`-sample (`16.0 ms`, `df = 62.5 Hz`) windows starting at sample `k * 256,000` (`k = 0..59`).
2. For each window: subtract window mean, apply periodic Hann window `w[n] = 0.5 * (1 - cos(2*pi*n / 4096))` (`sum(w^2) = 1536.0`), compute exact 4,096-pt DFT `X[m]`, and one-sided PSD `P_k[m] = (2.0 if 0 < m < 2048 else 1.0) * |X[m]|^2 / (256000.0 * 1536.0)` (`FS^2/Hz`).
3. Across the 60 windows take bin-wise median `P_med[m]` and `L_med[m] = 10 * log10(max(P_med[m], EPS))` (`dBFS/Hz`). Report the median of `L_med[m]` across bins in five bands:
   - `LF` (`62.5-500 Hz`, bins `1..8`)
   - `MID` (`500-2,000 Hz`, bins `9..32`)
   - `SW` (`2,000-16,000 Hz`, bins `33..256`)
   - `HF` (`20,000-80,000 Hz`, bins `320..1280`)
   - `VHF` (`80,000-120,000 Hz`, bins `1281..1920`)
4. **Narrowband electronic tonal lines (`1.0-120.0 kHz`, bins `16..1920`):** Compare `L_med[m]` against local flanking median `B[m] = median({L_med[m+d] : d in [-8..-2, +2..+8]})` (`14` flanking bins). Count local maxima (`L_med[m] >= L_med[m-1]` and `L_med[m] > L_med[m+1]`) with prominence `L_med[m] - B[m] >= 15.0 dB` (`n_tonal_lines`, `max_tonal_prom_db`, `max_tonal_khz`).

### 3. Full-minute continuous transient detector and SW vs HF discrimination

1. **Continuous `2.0 ms` scan (100% of recording, zero skipped samples):** Partition `N = 15,360,000` samples into `30,000` non-overlapping `W_f = 512`-sample (`2.0 ms`, `df = 500 Hz`) frames `j = 0..29,999`. Using periodic Hann window `h[n] = 0.5 * (1 - cos(2*pi*n / 512))` (`sum(h^2) = 192.0`; exact zero DC leakage for all `k in [2, 510]`), compute one-sided DFT PSD `P_j[k] = 2.0 * |X_j[k]|^2 / (256000.0 * 192.0)` at:
   - 5 SW probes (`3, 6, 9, 12, 15 kHz`; bins `k = 6, 12, 18, 24, 30`): `E_sw[j] = mean(P_j[k])`
   - 4 HF probes (`25, 40, 55, 70 kHz`; bins `k = 50, 80, 110, 140`): `E_hf[j] = mean(P_j[k])`
2. **Robust trigger SNR and greedy refractory merge:** Compute `bg_sw = max(median(E_sw), EPS)`, `bg_hf = max(median(E_hf), EPS)`, `snr_sw[j] = 10 * log10(max(E_sw[j], EPS) / bg_sw)`, `snr_hf[j] = 10 * log10(max(E_hf[j], EPS) / bg_hf)`, and `score[j] = max(snr_sw[j], snr_hf[j])`. Over interior frames `j in [150, 29849]` (`0.300..59.698 s`, guaranteeing `>= 300 ms` margin before and after every peak for echo windows), take all `j` with `score[j] >= 12.0 dB`, sort by `(-score[j], j)`, and accept `j` if no previously accepted `j'` satisfies `|j - j'| <= 10` (`<= 20.0 ms`). Sort accepted frames ascending by `j`.
3. **Full-band `1,024`-sample (`4.0 ms`, `df = 250 Hz`) classification:** For each accepted frame `j`, extract `seg = x[512*j - 256 : 512*j + 768]`, subtract window mean, apply periodic Hann window `w1024` (`sum(w1024^2) = 384.0`), and compute exact 1,024-pt one-sided PSD `S[m]`:
   - `P_lf = mean(S[2..6])` (`0.50-1.50 kHz`, 5 bins)
   - `P_sw = mean(S[8..64])` (`2.00-16.00 kHz`, 57 bins)
   - `P_hf = mean(S[80..320])` (`20.00-80.00 kHz`, 241 bins)
   - `sw_over_hf_db = 10 * log10(max(P_sw, EPS) / max(P_hf, EPS))`
   - `sw_over_lf_db = 10 * log10(max(P_sw, EPS) / max(P_lf, EPS))`
   - `peak_freq_khz = 0.25 * argmax_{m in 4..480} S[m]` (`1.0-120.0 kHz`, smallest `m` on tie)
   - Compare against Welch median band means `W_sw_bg = max(mean(P_med[33..256]), EPS)` and `W_hf_bg = max(mean(P_med[320..1280]), EPS)`:
     - `band_snr_sw_db = 10 * log10(max(P_sw, EPS) / W_sw_bg)`
     - `band_snr_hf_db = 10 * log10(max(P_hf, EPS) / W_hf_bg)`
   - Local pre-click contrast over `[-120 ms, -20 ms]` (`50` frames `[j - 60, j - 10)`):
     - `local_imp_sw_db = 10 * log10(max(E_sw[j], EPS) / max(median(E_sw[j-60:j-10]), EPS))`
     - `local_imp_hf_db = 10 * log10(max(E_hf[j], EPS) / max(median(E_hf[j-60:j-10]), EPS))`
4. **Transient species/source labels:**
   - **`SW_CLICK` (sperm-whale-band candidate):** `band_snr_sw_db >= 12.0` AND `sw_over_hf_db >= 6.0` AND `sw_over_lf_db >= 3.0` AND `2.0 <= peak_freq_khz <= 18.0` AND `local_imp_sw_db >= 8.0`.
   - **`HF_CLICK` (delphinid / beaked-whale candidate):** not `SW_CLICK`, AND `band_snr_hf_db >= 12.0` AND `sw_over_hf_db < 0.0` AND `peak_freq_khz >= 20.0` AND `local_imp_hf_db >= 8.0`.
   - **`OTHER_TRANSIENT`:** all remaining accepted peaks (ship/mooring/broadband/ambiguous).
5. **Exact `3.90625 us` peak timestamp `p_k`:** For `SW_CLICK`, zero-phase bandpass-filter the zero-mean `1,024`-sample snippet `seg` with cosine-tapered `2-16 kHz` weight `H(f)` (`0` for `f <= 1500` or `f >= 18000 Hz`; `1` on `[2000, 16000] Hz`; raised cosine on `(1500, 2000)` and `(16000, 18000) Hz`) and set `p_k = 512*j - 256 + argmax_{n in 256..767} |y_bp[n]|`. For `HF_CLICK` and `OTHER_TRANSIENT`, set `p_k = 512*j - 256 + argmax_{n in 256..767} |seg[n] - mu|` (smallest `n` on tie). Arrival time `t_k = p_k / 256,000.0`.

### 4. Periodic electronic recorder tick screen and candidate SW train builder

1. **File-level `CLOCK_LOCKED_TICK` screen:** Evaluated on all accepted transients (`n >= 10`) and separately on `SW_CLICK` events (`n >= 10`). Compute `1.000 s` Rayleigh concentration `R_1hz = sqrt(mean(cos(2*pi*t_k))^2 + mean(sin(2*pi*t_k))^2)` and `p_rayleigh = exp(-n * R_1hz^2)`. Also compute consecutive intervals `dt_i = t_{i+1} - t_i` falling in `[0.05, 10.5] s`. Flag the file `CLOCK_LOCKED_TICK` if any of:
   - `n >= 10` AND `R_1hz >= 0.80` AND `p_rayleigh < 1e-4`, OR
   - `>= 8` intervals in `[0.05, 10.5] s` have `cv_dt = stdev(dt) / mean(dt) < 0.015`, OR
   - `>= 8` intervals in `[0.05, 10.5] s` satisfy `|median(dt) - P| <= 0.005 s` AND `IQR(dt) <= 0.005 s` for any `P in {0.5, 1.0, 2.0, 5.0, 10.0} s`.
2. **Candidate sperm whale click trains (`SW_TRAIN`):**
   - Collapse surface-echo shadows among ascending `SW_CLICK` events: retain click `k` if `t_k - t_last_kept >= 0.250 s`.
   - Partition retained `SW_CLICK`s into maximal consecutive trains where every adjacent interval `ICI_i = t_{i+1} - t_i` lies in `[0.35, 2.00] s`.
   - Require `n_clicks >= 6` (`>= 5` consecutive ICIs) and `median_ici in [0.35, 2.00] s`.
   - Reject as `TRAIN_CLOCK_TICK` if `cv_ici < 0.015` OR (`min_{P in {0.5, 1.0, 1.5, 2.0}} |median_ici - P| <= 0.005 s` AND `IQR(ICI) <= 0.005 s`).
   - Reject as `TRAIN_IRREGULAR` if `cv_ici > 0.35`.
   - Remaining trains (`cv_ici in [0.015, 0.35]`, non-clock-locked) are **Candidate Sperm Whale Trains (`SW_TRAIN`)**.

### 5. High-resolution (`3.90625 us`) IPI structure and built-in physical surface-echo test

For every `SW_TRAIN`, select up to `30` clicks with highest `band_snr_sw_db` (ties broken by earliest `p_k`), then sort those selected clicks chronologically by `p_k`. Define the exact `2-16 kHz` zero-phase analytic Hilbert envelope `hilbert_bp_env(seg)` via radix-2 FFT: subtract snippet mean, compute forward FFT, multiply positive frequencies `1 <= m < M/2` by `2 * H(m * fs / M)`, zero `m = 0` and `m >= M/2`, invert FFT, and take modulus `|z[n]|`.

1. **Multipulse IPI test (`1.50-9.00 ms`, `3.90625 us` resolution):**
   - For each selected click `p_k`, extract `8,192` samples (`32.0 ms`, `[p_k - 1024, p_k + 7168)`), compute `env_k = hilbert_bp_env(seg)`, zero-pad to `16,384`, compute linear autocorrelation `R_k[tau] = IFFT(|FFT(env_k, 16384)|^2)[tau] / max(R_k[0], EPS)` for integer lags `tau = 256..2432` (`1.00..9.50 ms`).
   - Average across all selected clicks (`R_mean`), even chronological indices `0, 2, ...` (`R_even`), and odd chronological indices `1, 3, ...` (`R_odd`).
   - Detrend each curve over `tau in [384, 2304]` (`1.50000..9.00000 ms`, `1,921` lags) by subtracting the symmetric flanking mean `B[tau] = mean(R[tau-128 : tau-32] + R[tau+33 : tau+129])` (`192` flanking lags covering `+/- 0.50 ms` outside the central `+/- 0.125 ms` peak core): `D[tau] = R[tau] - B[tau]`.
   - Compute `z_ipi[tau] = (D_mean[tau] - median(D_mean)) / max(MAD_sigma(D_mean), EPS)`. Let `ipi_ms = argmax(z_ipi) / 256.0`, `ipi_even_ms = argmax(D_even) / 256.0`, `ipi_odd_ms = argmax(D_odd) / 256.0` (smallest lag on exact tie).
   - **`IPI_CONFIRMED`** if and only if `z_ipi_max >= 5.0` AND `|ipi_odd_ms - ipi_even_ms| <= 0.15 ms`.
2. **Built-in physical surface-echo depth-bound test:**
   - By the triangle inequality, for a hydrophone at depth `z_h` (`90 m` in Dep 1, `150 m` in Dep 2), the direct-to-surface-reflection lag cannot exceed `2 * z_h / c` (`120.0 ms` nominal at `90 m`, `200.0 ms` nominal at `150 m` for `c = 1,500 m/s`). Allowing `+5 m` mooring knockdown margin and a conservative sound-speed lower bound `c_min = 1,480 m/s` (`128.4 ms` at 90 m, `209.5 ms` at 150 m), freeze the physical upper bounds at **`bound_ms = 130.0 ms`** (Dep 1, 90 m) and **`bound_ms = 210.0 ms`** (Dep 2, 150 m).
   - For each selected click `p_k`, extract `65,536` samples (`256.000 ms`, `[p_k - 1024, p_k + 64512)`, covering `[-4.0, +252.0) ms`), compute `env_e = hilbert_bp_env(seg)`, bin into `1,024` RMS bins of `64` samples (`0.25 ms` per bin; bin `16` is `[0.00, 0.25) ms`), and normalize each click by its direct-arrival peak over bins `12..32` (`[-1.0, +4.25) ms`).
   - Take the median across selected clicks per bin to form `E_stack[0..1023]`. Over bins `b = 56..996` (bin centers `10.125..245.125 ms`, strictly within `10.0..245.25 ms`), detrend by flanking mean `B_e[b] = mean(E_stack[b-20 : b-4] + E_stack[b+5 : b+21])` (`32` flanking bins = `+/- 5.0 ms` outside central `+/- 1.0 ms`): `E_det[b] = E_stack[b] - B_e[b]`, and normalize `z_echo[b] = (E_det[b] - median(E_det)) / max(MAD_sigma(E_det), EPS)`.
   - Split bins `b = 56..996` into the **physically allowed zone** (`lag_ms <= bound_ms`) and the **physically forbidden zone** (`lag_ms > bound_ms`, where `lag_ms = (b - 16) * 0.25 + 0.125`). Let `(z_in, lag_in_ms)` and `(z_out, lag_out_ms)` be the maxima in each zone.
   - Classify each `SW_TRAIN`:
     - **`ECHO_BOUND_VIOLATION`:** `z_out >= 6.0` AND `z_out > z_in`.
     - **`ECHO_PHYSICAL_PASS`:** `z_in >= 6.0` AND NOT `ECHO_BOUND_VIOLATION`.
     - **`ECHO_ABSENT`:** otherwise.

## Prespecified archive verdict rules

Evaluated once across all 24 blind independent dates (12 at 90 m, 12 at 150 m):

1. **`HARDWARE_OR_UNSUITABLE`** if ANY of the following holds:
   - `>= 3` of the 24 files fail `hw_integrity_ok` (WAV header defect, `|dc_fs| > 0.01`, `clip_exact_n > 1,536`, or flatline dropout `>= 10 ms` consecutive / `>= 100` blocks), OR
   - `>= 6` of the 24 files trigger `CLOCK_LOCKED_TICK`, OR
   - `>= 2` candidate `SW_TRAIN`s trigger `ECHO_BOUND_VIOLATION`.
2. **`USABLE_ARCHIVE`** if NOT `HARDWARE_OR_UNSUITABLE` AND:
   - `>= 3` distinct dates contain at least one `SW_TRAIN`, AND
   - `>= 2` of those dates have at least one `SW_TRAIN` passing either `IPI_CONFIRMED` or `ECHO_PHYSICAL_PASS`.
3. **`LOW_YIELD_ARCHIVE`** if NOT `HARDWARE_OR_UNSUITABLE` and the `USABLE_ARCHIVE` yield thresholds are not met (`< 3` dates with `SW_TRAIN` or `< 2` dates passing IPI/echo confirmation).

## Competing explanations, limitations, and replay discipline

- **Delphinids and beaked whales:** Can produce loud broadband click trains in the Canary Islands; guarded explicitly by requiring `sw_over_hf_db >= +6.0 dB` (`2-16 kHz` mean PSD at least 4x `20-80 kHz` mean PSD), `peak_freq_khz <= 18.0 kHz`, `ICI in [0.35, 2.00] s`, and IPI/echo corroboration. All `HF_CLICK` counts are reported beside `SW_CLICK` counts for transparency.
- **Electronic recorder ticks and vessel/mooring noise:** Guarded by `CLOCK_LOCKED_TICK` (`R_1hz`, `cv < 0.015`, integer-period IQR), tonal line scan (`>= 15 dB`), `sw_over_lf_db >= +3.0 dB`, and `local_imp_sw_db >= 8.0 dB`.
- **Single-channel and 24-minute pilot limits:** A single hydrophone cannot perform 3D localization or separate caller identity (`Hear 3 -> 4` remains unaffected). A 24-minute blind draw has 95% binomial upper bound `~14.3%` even if `0/24` minutes contain sperm whales, so `LOW_YIELD_ARCHIVE` means unscreened minute-level occupancy is low, not that sperm whales are absent from ESTOC across 720 days.
- **Independent verification:** Commit C2 delivers `analyze.py` (`--self-test`, `--no-write`, `WHALES_DATA_DIR`), a completely independent `recount.py` (zero shared imports with `analyze.py`, independent WAV reader and DSP implementation, own `--self-test`, 100% line-by-line verification of `summary.txt`), `manifest.csv`, `summary.txt`, and `results.md`. `plan.md` stays frozen byte-for-byte after C1.
