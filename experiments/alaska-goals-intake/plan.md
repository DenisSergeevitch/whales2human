# Blind 24-minute intake pilot of the NOAA AFSC GOALS 2013 Gulf of Alaska sonobuoy archive (48 kHz)

2027-01-02, @antonakulov with Gemini Neon (Google Antigravity). Prespecified blind intake audit frozen before downloading any byte of audio.

## Purpose, scope, and non-overlap

This prespecified pilot evaluates whether the open NOAA AFSC passive acoustic archive from the **GOALS 2013** (Gulf of Alaska Line-Transit Survey, deployment `ga13_gl01`) Navy sonobuoy cruise is technically clean and biologically productive enough to serve as a new North Pacific / Gulf of Alaska sperm whale dataset for `whales2human`. No biological hypothesis about sperm whale communication or listener behavior is scored here, no discovery changes, and no translation progress-bar check moves.

Because sonobuoys transmit underwater sound over analog VHF radio links to a moving vessel, the hardware physics come first: VHF carrier dropouts, FM static bursts, narrowband radio interference, DIFAR multiplexed pilot/subcarrier tones (`7.5 kHz` and `15.0 kHz`), analog passband roll-off, and full-scale ADC clipping can render recordings unsuitable for broadband sperm whale click and inter-pulse interval (IPI) work. An honest `HARDWARE_OR_UNSUITABLE` or `LOW_YIELD_ARCHIVE` outcome is a full scientific result.

- **Source:** NOAA Alaska Fisheries Science Center (AFSC) Marine Mammal Laboratory, archived by NOAA NCEI Passive Acoustic Data Archive on Google Cloud Storage (`gs://noaa-passive-bioacoustic/afsc/audio/ga13/ga13_gl01/`), collection `GA13_SB_GL01` ("Gulf Of Alaska Line-transit Survey (GOALS) 2013 sonobuoy data", published `2020-08-30`, funded by U.S. Naval Facilities Engineering Command, sonobuoys provided by U.S. Navy, cruise aboard R/V Aquila).
- **Scientists and metadata author:** Jessica Crance, Shannon Coates, Tina Yack, Dawn Grebner; metadata author Catherine Berchok.
- **License / terms:** U.S. Government public domain (NOAA NCEI open passive bioacoustic archive).
- **Metadata endpoints (fetched before C1; 0 audio bytes downloaded):**
  - Deployment JSON: `https://storage.googleapis.com/noaa-passive-bioacoustic/afsc/audio/ga13/ga13_gl01/metadata/GA13_SB_GL01.json` (7,197 bytes; SHA-256 `8d1a56f420275a59be57a29690098f058ef57588bafede7ae1469556aaf42db0`)
  - Deployment XML: `https://storage.googleapis.com/noaa-passive-bioacoustic/afsc/audio/ga13/ga13_gl01/metadata/GA13_SB_GL01.xml` (9,181 bytes; SHA-256 `83ed68773a4e5023eb9186fb10e1a6d4c9bc23a1ac2614417880e286b47ad90d`)
  - Deployment table: `https://storage.googleapis.com/noaa-passive-bioacoustic/afsc/audio/ga13/ga13_gl01/ancillary/SonobuoyDeployments.xlsx` (28,300 bytes; SHA-256 `8f26db1ed388bbe15a53c1675430a543295789f87cef42b8591ba3204cbe1bb7`)
  - File mapping table: `https://storage.googleapis.com/noaa-passive-bioacoustic/afsc/audio/ga13/ga13_gl01/docs/GA13_SB_GL01_file_mapping.xlsx` (176,313 bytes; SHA-256 `98cdb9cc76fb906af89d78acfe9c0a428ec38d02710167bb611835be6342d71b`)
  - GCS object listing API: `https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?prefix=afsc/audio/ga13/ga13_gl01/`
- **Non-overlap with existing repository sources:** Checked across [SOURCES.md](../../SOURCES.md) and the full repository tree. Neither `ga13`, `ga13_gl01`, nor `afsc/audio` appears anywhere in the repository (`0` mentions). All 24 selected recordings are completely unseen prior to this commit.
- **Prior archive-audit template:** Follows the hardware-first intake discipline established in [mbarc-flip-array.md](../../theories/failed/mbarc-flip-array.md), adapted to single-channel 48 kHz VHF sonobuoys.

## Pre-download metadata audit (0 bytes of audio fetched)

All findings below come strictly from the four non-audio metadata files above, the GCS JSON object listing, and HTTP `HEAD` headers (zero audio bytes downloaded before freezing this plan):

1. **GCS object inventory:** `1,879` total objects under `afsc/audio/ga13/ga13_gl01/`: `1,874` audio files (`1,863` `.flac`, `11` `.wav`, `0` duplicate filename stems, total `87.40 GB`, spanning `26` UTC calendar dates `2013-06-24` through `2013-07-19`) plus `5` non-audio metadata/documentation objects. Median `.flac` file size is `49,542,794` bytes (`49.54 MB`, min `22,259` bytes, max `113,467,507` bytes), consistent with `600 s` (`10 min`) of 48 kHz mono 16-bit lossless FLAC (`~4.95 MB/min`), with a tail of `~100-113 MB` two-channel stereo recordings.
2. **Metadata anomalies already visible before download:**
   - `GA13_SB_GL01.json` reports `CHANNEL_START = 2013-06-23T21:55:27` (24 hours before `DEPLOYMENT_TIME = 2013-06-24T21:53:27` and first archived audio `SB-GAGL01-130624-215520.flac`), `SAMPLING.START = 2007-12-18T19:09:42`, `SAMPLE_BITS = ""` (unspecified bit depth), and `QUALITY_DETAILS.high_freq = "28000"` Hz (exceeding the `24,000 Hz` Nyquist frequency of a `48,000 Hz` recording).
   - `QUALITY_DETAILS.comments` explicitly warns that VHF link quality varies strongly as the vessel transits away from a buoy, recordings can degrade catastrophically to unusable static, and unmonitored periods may contain extensive static.
   - `GA13_SB_GL01_file_mapping.xlsx` lists `1,900` rows (all with `.wav` extensions, all `48,000 Hz`, `1,820` 1-channel and `80` 2-channel, `1,472` files of exact `600 s` duration): `1,874` match GCS stems (`1,863` `.flac` + `11` `.wav`) and `26` mapped filenames are absent from GCS.
   - Two shallow deployments (`SB#115` at `152 m` water depth and `SB#120` at `176 m` water depth) list nominal `ActualSensorDepth = 304 m` exceeding bottom depth.
3. **Hardware models and habitat stratification (`SonobuoyDeployments.xlsx`, `186` sonobuoys deployed, `174` marked `Success = 1`, `12` marked `Success = 0`):**
   - **`AN/SSQ-53F` (`115` deployed, `106` `Success = 1`):** `100` labeled `co-of` / `co-of-TIED` / `co-of-Tied` (`98` over deep water `>= 1,000 m`), `2` labeled `cs-of` (deep), and `4` labeled `df-of` (deep). Most deep `53F` buoys were deployed at `304 m` sensor depth across `2013-06-25` through `2013-07-12`.
   - **`AN/SSQ-77C` (`71` deployed, `68` `Success = 1`):** `22` deep (`>= 1,000 m`, `21` blank settings at `304 m` sensor depth + `1` `Tied` at `48 m`), `3` slope (`500-999 m`), and `43` shallow Kodiak shelf (`< 500 m`, `41` `Tied` at `48 m` sensor depth, concentrated on `2013-07-14` through `2013-07-19`).
4. **HTTP `HEAD` verification (0 audio bytes fetched):** All `24` selected GCS URLs returned HTTP `200`, `Accept-Ranges: bytes`, exact `Content-Length` matching the GCS JSON listing, and exact `x-goog-generation` pins.

## Prespecified deterministic 24-minute blind sample

To avoid cherry-picking short/aborted files (which `GA13_SB_GL01.json` warns often mark catastrophic signal loss) while staying strictly within a `<= 350 MB` total download budget, we sample standard full-length (`600 s`) 1-channel `48,000 Hz` `.flac` files and download a fixed HTTP byte-range prefix (`bytes=0-10485759`, exactly `10,485,760` bytes = `10.0 MiB` per file; `240.0 MiB` = `251.66 MB` total across all 24 files). At `48 kHz` mono (`5.76 MB` uncompressed 16-bit or `8.64 MB` uncompressed 24-bit per 60 s), a `10.0 MiB` FLAC prefix holds the complete `STREAMINFO` header plus well over `60.000 s` of lossless audio frames, allowing bit-exact decoding of the first `2,880,000` samples (`60.000000 s`).

### Deterministic selection algorithm (frozen before download)

1. **Date universe:** All `24` complete UTC calendar dates of the survey (`2013-06-25` through `2013-07-18`, indexed `k = 0..23`), excluding only the two partial edge dates (`2013-06-24`, 1 sonobuoy starting `21:55Z`; and `2013-07-19`, 3 shallow sonobuoys ending `06:00Z`). This yields **24 independent UTC dates** and **24 unique sonobuoys**.
2. **Eligible pool per date:** Files present in GCS as `.flac`, matched to `GA13_SB_GL01_file_mapping.xlsx` with `NumChannels == 1`, `SampleRate == 48000`, `FileDuration == 600 s`, and linked to a `SonobuoyDeployments.xlsx` record with `Success == 1` that has `>= 3` such `600 s` files on that UTC date.
3. **Prespecified hardware/habitat stratum per date:**
   - **`DEEP_53F_CO` (`13` dates: `2013-06-25..2013-06-30`, `2013-07-02..2013-07-06`, `2013-07-10`, `2013-07-11`):** `model == "53F"`, `other == "co-of"`, `water_depth >= 1,000 m`, `sensor_depth == 304 m` (primary deep-pelagic broadband candidate stratum).
   - **`DEEP_53F_DF` (`1` date: `2013-07-01`):** `model == "53F"`, `other == "df-of"`, `water_depth >= 1,000 m`, `sensor_depth == 304 m` (explicit hardware diagnostic of `53F` DIFAR mode).
   - **`DEEP_77C` (`6` dates: `2013-07-07`, `2013-07-08`, `2013-07-09`, `2013-07-12`, `2013-07-13`, `2013-07-14`):** `model == "77C"`, `water_depth >= 1,000 m`, `sensor_depth == 304 m` (deep-water `77C` hardware/yield test).
   - **`SHALLOW_77C` (`4` dates: `2013-07-15..2013-07-18`):** `model == "77C"`, `water_depth < 500 m`, `sensor_depth == 48 m` (shallow Kodiak shelf negative-habitat control and `77C Tied` hardware check).
4. **Diurnal and deployment-age balance:**
   - Target UTC hour `H_target(k) = (k * 5 + 1) mod 24` (`gcd(5, 24) = 1`, visiting every hour `0..23 UTC` exactly once across the 24 dates).
   - Pick the unused eligible sonobuoy in date `k`'s stratum whose median `600 s` file UTC hour has minimum circular 24-hour distance to `H_target(k)` (tie-break: smallest `SonobuoyNumber`).
   - Within that sonobuoy's `M >= 3` chronologically sorted `600 s` files on that date, select `file_index = 1` (2nd `600 s` file, `early`-settled) for even `k` (`12` slices) and `file_index = M // 2` (`mid`-deployment) for odd `k` (`12` slices), directly testing VHF degradation with deployment age while avoiding deployment splash transients in file 0.

### Frozen 24-slice sample table (base URL `https://storage.googleapis.com/noaa-passive-bioacoustic/afsc/audio/ga13/ga13_gl01/audio/`)

| # | UTC Date | Stratum | SB# | Model / Setting (MakeYr) | Lat, Lon | Water (m) | Sensor (m) | Age (Rank) | Filename | Full Bytes | Byte Range |
| ---: | --- | --- | --- | --- | --- | ---: | ---: | --- | --- | ---: | --- |
| 1 | 2013-06-25 | DEEP_53F_CO | SB#8 | 53F/co-of (SPW11) | 56.8431, -142.6735 | 3695 | 304 | early (2/9) | `SB-GAGL01-130625-211000.flac` | 42,089,680 | `0-10485759` |
| 2 | 2013-06-26 | DEEP_53F_CO | SB#11 | 53F/co-of (SPW11) | 57.5522, -142.7677 | 3732 | 304 | mid (5/8) | `SB-GAGL01-130626-065000.flac` | 44,933,176 | `0-10485759` |
| 3 | 2013-06-27 | DEEP_53F_CO | SB#20 | 53F/co-of (SPW11) | 55.8270, -142.9464 | 3786 | 304 | early (2/8) | `SB-GAGL01-130627-124000.flac` | 46,802,789 | `0-10485759` |
| 4 | 2013-06-28 | DEEP_53F_CO | SB#28 | 53F/co-of (SPW11) | 55.5154, -142.1931 | 3640 | 304 | mid (4/7) | `SB-GAGL01-130628-165000.flac` | 48,216,057 | `0-10485759` |
| 5 | 2013-06-29 | DEEP_53F_CO | SB#37 | 53F/co-of (SPW11) | 56.1424, -144.1219 | 2491 | 304 | early (2/6) | `SB-GAGL01-130629-192000.flac` | 46,029,583 | `0-10485759` |
| 6 | 2013-06-30 | DEEP_53F_CO | SB#38 | 53F/co-of (SPW11) | 56.2612, -144.5497 | 3895 | 304 | mid (5/9) | `SB-GAGL01-130630-050000.flac` | 46,449,400 | `0-10485759` |
| 7 | 2013-07-01 | DEEP_53F_DF | SB#51 | 53F/df-of (SPW11) | 58.1548, -144.9867 | 3758 | 304 | early (2/4) | `SB-GAGL01-130701-225000.flac` | 50,053,534 | `0-10485759` |
| 8 | 2013-07-02 | DEEP_53F_CO | SB#54 | 53F/co-of (SPW11) | 57.2978, -145.9744 | 3906 | 304 | mid (4/7) | `SB-GAGL01-130702-074000.flac` | 51,953,903 | `0-10485759` |
| 9 | 2013-07-03 | DEEP_53F_CO | SB#64 | 53F/co-of (SPW11) | 56.6018, -147.3199 | 3984 | 304 | early (2/8) | `SB-GAGL01-130703-162000.flac` | 49,666,076 | `0-10485759` |
| 10 | 2013-07-04 | DEEP_53F_CO | SB#74 | 53F/co-of (SPW11) | 56.1026, -145.1192 | 3868 | 304 | mid (4/7) | `SB-GAGL01-130704-225000.flac` | 53,841,144 | `0-10485759` |
| 11 | 2013-07-05 | DEEP_53F_CO | SB#75 | 53F/co-of (SPW11) | 56.1003, -144.9082 | 3891 | 304 | early (2/8) | `SB-GAGL01-130705-014000.flac` | 52,750,855 | `0-10485759` |
| 12 | 2013-07-06 | DEEP_53F_CO | SB#85 | 53F/co-of (SPW11) | 56.4768, -146.7986 | 4047 | 304 | mid (6/10) | `SB-GAGL01-130706-080000.flac` | 49,428,620 | `0-10485759` |
| 13 | 2013-07-07 | DEEP_77C | SB#96 | 77C/blank (UND06) | 57.0707, -149.2391 | 4156 | 304 | early (2/7) | `SB-GAGL01-130707-213000.flac` | 47,788,814 | `0-10485759` |
| 14 | 2013-07-08 | DEEP_77C | SB#102 | 77C/blank (UND06) | 57.2827, -150.2056 | 1412 | 304 | mid (14/26) | `SB-GAGL01-130708-182000.flac` | 47,269,077 | `0-10485759` |
| 15 | 2013-07-09 | DEEP_77C | SB#105 | 77C/blank (UND06) | 57.1016, -149.2032 | 3922 | 304 | early (2/8) | `SB-GAGL01-130709-042000.flac` | 47,308,940 | `0-10485759` |
| 16 | 2013-07-10 | DEEP_53F_CO | SB#112 | 53F/co-of (UND04) | 57.6320, -148.9141 | 2664 | 304 | mid (4/7) | `SB-GAGL01-130710-044000.flac` | 50,903,470 | `0-10485759` |
| 17 | 2013-07-11 | DEEP_53F_CO | SB#119 | 53F/co-of (UND04) | 57.9612, -148.2511 | 1597 | 304 | early (2/10) | `SB-GAGL01-130711-042000.flac` | 52,381,176 | `0-10485759` |
| 18 | 2013-07-12 | DEEP_77C | SB#132 | 77C/blank (SPW05) | 58.4053, -147.3595 | 2378 | 304 | mid (4/7) | `SB-GAGL01-130712-125000.flac` | 47,631,251 | `0-10485759` |
| 19 | 2013-07-13 | DEEP_77C | SB#143 | 77C/blank (SPW05) | 58.8865, -146.5542 | 2468 | 304 | early (2/7) | `SB-GAGL01-130713-225000.flac` | 44,885,996 | `0-10485759` |
| 20 | 2013-07-14 | DEEP_77C | SB#144 | 77C/blank (SPW05) | 58.6170, -146.0890 | 4714 | 304 | mid (6/11) | `SB-GAGL01-130714-020000.flac` | 46,290,661 | `0-10485759` |
| 21 | 2013-07-15 | SHALLOW_77C | SB#152 | 77C/Tied (SPW05) | 58.8852, -148.9488 | 260 | 48 | early (2/4) | `SB-GAGL01-130715-042000.flac` | 45,247,605 | `0-10485759` |
| 22 | 2013-07-16 | SHALLOW_77C | SB#160 | 77C/Tied (SPW05) | 58.4643, -150.0329 | 131 | 48 | mid (6/10) | `SB-GAGL01-130716-080000.flac` | 49,967,801 | `0-10485759` |
| 23 | 2013-07-17 | SHALLOW_77C | SB#170 | 77C/Tied (SPW05) | 57.9335, -150.1134 | 164 | 48 | early (2/7) | `SB-GAGL01-130717-124000.flac` | 47,792,373 | `0-10485759` |
| 24 | 2013-07-18 | SHALLOW_77C | SB#181 | 77C/Tied (SPW05) | 56.5565, -152.5179 | 248 | 48 | mid (2/3) | `SB-GAGL01-130718-183000.flac` | 52,375,441 | `0-10485759` |

## Prespecified acoustic analysis protocol

All numerical conventions are frozen here so an independent reader can reproduce every metric from this text and the 24 audio slices:
- `EPS = 1e-20`.
- `median(vals)` on sorted `v[0..m-1]`: `v[m // 2]` if `m` is odd, else `0.5 * (v[m // 2 - 1] + v[m // 2])`.
- `quantile(vals, q)` on sorted `v[0..m-1]` (`0 <= q <= 1`): linear interpolation `v[lo] + (pos - lo) * (v[hi] - v[lo])`, where `pos = q * (m - 1)`, `lo = floor(pos)`, `hi = ceil(pos)`.
- `IQR(vals) = quantile(vals, 0.75) - quantile(vals, 0.25)`.
- `stdev(vals)`: sample standard deviation (`ddof = 1`), `sqrt(sum((v_i - mean(v))^2) / (m - 1))`.
- `MAD_sigma(vals) = 1.4826 * median([|v_i - median(vals)| for v_i in vals])`.
- Discrete Fourier transform convention: `X[m] = sum_{n=0}^{W-1} y[n] * exp(-i * 2 * pi * m * n / W)`.

### 1. SHA-256 verification, FLAC `STREAMINFO` check, and time-domain hardware integrity

1. **Fail-closed SHA-256 gate:** Before parsing any FLAC header or decoding any audio, verify the exact byte count (`10,485,760` bytes) and SHA-256 digest of all 24 local `.flac` slice files against `manifest.csv`. Abort immediately on any mismatch.
2. **Binary FLAC `STREAMINFO` header check (bytes `0..41`):** Require bytes `0..3 == b"fLaC"`, metadata block type `(byte[4] & 0x7F) == 0`, block length `bytes[5..7]` big-endian `== 34`, and from the 64-bit packed field at bytes `18..25`: `sample_rate == 48000`, `channels == 1`, `bits_per_sample in {16, 24}`, and `total_samples >= 2,880,000`.
3. **Bit-exact 60.000 s PCM extraction (`N = 2,880,000` samples):** Decode strictly the first `2,880,000` signed little-endian integer samples `s[0..N-1]` (`analyze.py` via `flac -d --until=2880000`, `recount.py` independently via `ffmpeg`), verify exact decoded count `== 2,880,000`, and normalize by `full_scale = 2^(bits_per_sample - 1)` (`32,768.0` for 16-bit, `8,388,608.0` for 24-bit): `x[i] = s[i] / full_scale`. Set `header_ok = True` iff both `STREAMINFO` and exact decoded length pass.
4. **DC offset, RMS, peak, and clipping:**
   - `dc_fs = sum(s) / (N * full_scale)`, `dc_ppm = dc_fs * 1e6`. Flag `dc_fail` if `|dc_fs| > 0.01` (`> 10,000 ppm`).
   - `ac_var = max(sum(x[i]^2) / N - dc_fs^2, EPS)`, `rms_dbfs = 10 * log10(ac_var)`.
   - `peak_abs = max(|s[i]|) / full_scale`, `peak_dbfs = 20 * log10(max(peak_abs, EPS))`.
   - `clip_exact_n = count(s[i] <= -int(full_scale) or s[i] >= int(full_scale) - 1)`, `clip_99_n = count(|s[i]| >= int(0.99 * full_scale))`. Flag `clip_fail` if `clip_exact_n > 288` (`> 0.01%` of `2,880,000` samples).
5. **Flatline / zero-dropout runs:** Partition `N` samples into `60,000` consecutive `1.0 ms` (`48`-sample) blocks. A block is flatline if `min(block) == max(block)`. Record `flatline_1ms_n` and longest consecutive run `max_flatline_run_ms`. Flag `dropout_fail` if `max_flatline_run_ms >= 10` or `flatline_1ms_n >= 100`.
6. **VHF carrier-dropout and sustained static burst check (click-immune):** Partition `N` samples into `600` non-overlapping `100.0 ms` (`4,800`-sample) windows `m = 0..599`. Subdivide each `100.0 ms` window into `20` non-overlapping `5.0 ms` (`240`-sample) sub-blocks `q = 0..19`, compute sub-block AC variance `v[m, q] = max(mean(x_sub^2) - mean(x_sub)^2, EPS)`, and take `L_sust[m] = median_{q=0..19}(10 * log10(v[m, q]))` (`dBFS`). Taking the median over `5 ms` sub-blocks makes `L_sust[m]` immune to brief impulsive whale clicks (`2-15 ms`) while faithfully tracking sustained VHF static bursts and carrier squelch dropouts. Compute:
   - `sust_p10_db = quantile(L_sust, 0.10)`, `sust_p50_db = median(L_sust)`, `sust_p90_db = quantile(L_sust, 0.90)`, `sust_span_db = sust_p90_db - sust_p10_db`.
   - `vhf_step_max_db = max_{m=0..598} |L_sust[m+1] - L_sust[m]|`.
   - `vhf_mute_drop_n = count(L_sust[m] < sust_p50_db - 15.0 or L_sust[m] < -85.0)`.
   - `vhf_static_burst_n = count(L_sust[m] > sust_p50_db + 12.0)`.
   - Flag `vhf_dropout_fail` if `vhf_mute_drop_n >= 10` (`>= 1.0 s` carrier mute/drop) OR `vhf_static_burst_n >= 30` (`>= 3.0 s` sustained static burst) OR `sust_span_db >= 20.0`.

### 2. Usable bandwidth, DIFAR pilot/subcarrier tones, and narrowband radio lines (`0-24 kHz`)

1. Extract `60` non-overlapping `W_psd = 4,096`-sample (`85.333 ms`, `df = 11.71875 Hz`) windows starting at sample `k * 48,000` (`k = 0..59`).
2. For each window: subtract window mean, apply periodic Hann window `w[n] = 0.5 * (1 - cos(2*pi*n / 4096))` (`sum(w^2) = 1536.0`), compute exact `4,096`-pt DFT `X_k[m]`, and one-sided PSD `P_k[m] = (2.0 if 0 < m < 2048 else 1.0) * |X_k[m]|^2 / (48000.0 * 1536.0)` (`FS^2/Hz`).
3. Bin-wise median across the 60 windows: `P_med[m] = median_k(P_k[m])`, `L_med[m] = 10 * log10(max(P_med[m], EPS))` (`dBFS/Hz`). Report band medians of `L_med[m]` in six bands:
   - `VLF` (`58.6-503.9 Hz`, bins `5..43`)
   - `OMNI_LOW` (`515.6-2,003.9 Hz`, bins `44..171`)
   - `SW_LOW` (`2,015.6-6,000.0 Hz`, bins `172..512`)
   - `SW_MID` (`6,011.7-12,000.0 Hz`, bins `513..1024`)
   - `SW_HIGH` (`12,011.7-15,996.1 Hz`, bins `1025..1365`)
   - `HF` (`16,007.8-23,496.1 Hz`, bins `1366..2005`)
4. **Narrowband tonal / DIFAR carrier scan (`1.0-23.5 kHz`, bins `85..2005`):**
   - For each bin `m in [85, 2005]`, let flanking median `B[m] = median({L_med[m+d] : d in [-16..-4, +4..+16]})` (`26` flanking bins = `+/- 187.5 Hz` outside `+/- 35.2 Hz` core), and `prom[m] = L_med[m] - B[m]`.
   - A bin `m` is a detected tonal peak iff `L_med[m] >= L_med[m-1]` AND `L_med[m] > L_med[m+1]` AND `prom[m] >= 12.0 dB`.
   - Record `n_tonal_lines` (`prom >= 12.0 dB`), `n_strong_tonal_lines` (`prom >= 20.0 dB`), `max_tonal_prom_db`, `max_tonal_khz`.
   - **DIFAR pilot/subcarrier diagnostic:** `difar_7p5_prom_db = max(prom[623..657])` (`7.30-7.70 kHz`), `difar_15p0_prom_db = max(prom[1254..1306])` (`14.70-15.30 kHz`), `difar_pilot_detected = (difar_7p5_prom_db >= 12.0) or (difar_15p0_prom_db >= 12.0)`.
   - **Stationary tonal mask:** `tonal_mask_4096[u] = True` iff `|u - m_p| <= 3` (`+/- 35.2 Hz`) for any detected tonal peak `m_p`.
   - **In-band tonal power fraction (`2-16 kHz`):** `tonal_power_frac_sw = sum(P_med[m] for m in 172..1365 if tonal_mask_4096[m]) / max(sum(P_med[m] for m in 172..1365), EPS)`.
   - **Clean background band means:** `W_sw_bg_clean` = mean of `P_med[m]` over unmasked bins in `172..1365` (fallback to all `172..1365` if empty); `W_hf_bg_clean` = mean of `P_med[m]` over unmasked bins in `1366..2005` (fallback to all `1366..2005` if empty).
   - Flag `tonal_fail` if `tonal_power_frac_sw >= 0.50` OR `n_strong_tonal_lines >= 10`.
5. **Effective passband width (`bw_20db_khz` and `bw_30db_khz`):**
   - Partition `0.5-23.5 kHz` into `46` contiguous `500 Hz` sub-bands `s = 0..45` (`[0.5 + 0.5*s, 1.0 + 0.5*s) kHz`). For each `s`, take the median of `L_med[m]` across unmasked 4,096-pt bins inside that `500 Hz` interval (fallback to all bins in the interval if all masked): `B_sub[s]`.
   - Let `ref_omni_db = max(B_sub[0], B_sub[1], B_sub[2])` (`0.5-2.0 kHz`). Starting at `s = 3` (`[2.0, 2.5) kHz`) upward, advance while `B_sub[s] >= ref_omni_db - T` (`T = 20.0` or `30.0 dB`). Define `bw_T_khz` as the upper frequency edge of the last contiguous passing sub-band (`2.0` if `s = 3` fails, up to `23.5` if all `s = 3..45` pass).
   - Flag `narrowband_fail` if `bw_30db_khz < 8.0` (non-tonal floor drops `> 30 dB` below `0.5-2 kHz` before `8.0 kHz`, far steeper than Knudsen/Wenz ocean noise and indicative of an instrumental/DIFAR low-pass cutoff).
6. **File-level hardware gate:**
   - `hw_integrity_ok = header_ok and (not dc_fail) and (not clip_fail) and (not dropout_fail) and (not vhf_dropout_fail) and (not narrowband_fail) and (not tonal_fail)`.

### 3. Full-minute continuous transient detector (`2-16 kHz` vs tonal control and `16-23.5 kHz`)

1. **Continuous `2.667 ms` scan (100% of recording, zero skipped samples):** Partition `N = 2,880,000` samples into `22,500` non-overlapping `W_f = 128`-sample (`df = 375.0 Hz`) frames `j = 0..22,499`. Using periodic Hann window `h[n] = 0.5 * (1 - cos(2*pi*n / 128))` (`sum(h^2) = 48.0`; exact zero DC leakage for all `k in [2, 126]`), compute one-sided DFT PSD `P_j[k] = 2.0 * |X_j[k]|^2 / (48000.0 * 48.0)` at:
   - Candidate SW probes (chosen strictly off the `7.5 kHz` [`k=20`] and `15.0 kHz` [`k=40`] DIFAR carriers): `k in (8, 13, 17, 24, 30, 36)` (`3.000, 4.875, 6.375, 9.000, 11.250, 13.500 kHz`). Exclude any probe `k` whose center frequency `375*k Hz` lies within `+/- 375.0 Hz` of any detected `>= 12 dB` tonal peak from Module 2 (fallback to all 6 if none remain). Let `E_sw[j]` be the mean PSD across active SW probes.
   - Candidate HF control probes (`16-23.5 kHz`): `k in (46, 51, 56, 61)` (`17.250, 19.125, 21.000, 22.875 kHz`). Exclude any probe within `+/- 375.0 Hz` of any detected `>= 12 dB` tonal peak (fallback to all 4 if none remain). Let `E_hf[j]` be the mean PSD across active HF probes.
2. **Robust trigger SNR and greedy refractory merge:** Compute `bg_sw = max(median(E_sw), EPS)`, `bg_hf = max(median(E_hf), EPS)`, `snr_sw[j] = 10 * log10(max(E_sw[j], EPS) / bg_sw)`, `snr_hf[j] = 10 * log10(max(E_hf[j], EPS) / bg_hf)`, and `score[j] = max(snr_sw[j], snr_hf[j])`. Over interior frames `j in [263, 22236]` (`0.7013..59.2960 s`, guaranteeing `>= 700 ms` margin before and after every peak for `304 m` surface-echo windows), collect all `j` with `score[j] >= 12.0 dB`, sort by `(-score[j], j)`, and greedily accept `j` if no previously accepted `j'` satisfies `|j - j'| <= 8` (`<= 21.33 ms`). Sort accepted frames ascending by `j`.
3. **Full-band `256`-sample (`5.333 ms`, `df = 187.5 Hz`) transient classification:**
   - For each accepted frame `j`, extract `seg = x[128*j - 64 : 128*j + 192]`, subtract window mean, apply periodic Hann window `w256` (`sum(w256^2) = 96.0`), and compute exact `256`-pt one-sided PSD `S[m]` (`m = 0..128`).
   - Mask any bin `m` whose frequency `187.5 * m Hz` lies within `+/- 187.5 Hz` of any detected `>= 12 dB` tonal peak from Module 2 (fallback to unmasked band bins if all bins in a band are masked):
     - `P_lf`: mean of `S[m]` over unmasked bins in `3..8` (`0.5625-1.500 kHz`)
     - `P_sw`: mean of `S[m]` over unmasked bins in `11..85` (`2.0625-15.9375 kHz`)
     - `P_hf`: mean of `S[m]` over unmasked bins in `86..125` (`16.125-23.4375 kHz`)
   - **Transient narrowband tonal concentration control:** Using unmasked `SW` bins `m in 11..85` (with masked bins set to `0.0` in the array `S_sw_clean`), compute `tonal_conc_3bin = max_{m=11..83} (S_sw_clean[m] + S_sw_clean[m+1] + S_sw_clean[m+2]) / max(sum_{m=11..85} S_sw_clean[m], EPS)`. Broadband sperm whale clicks spread energy across dozens of bins (`tonal_conc_3bin <= 0.35`), whereas narrowband radio bursts, whistles, or echosounder pings concentrate power in `<= 3` adjacent bins (`562.5 Hz`).
   - Spectral ratios and SNRs:
     - `sw_over_hf_db = 10 * log10(max(P_sw, EPS) / max(P_hf, EPS))`
     - `sw_over_lf_db = 10 * log10(max(P_sw, EPS) / max(P_lf, EPS))`
     - `peak_freq_khz = 0.1875 * argmax_{m in unmasked(6..125)} S[m]` (`1.125-23.4375 kHz`, smallest `m` on tie)
     - `band_snr_sw_db = 10 * log10(max(P_sw, EPS) / max(W_sw_bg_clean, EPS))`
     - `band_snr_hf_db = 10 * log10(max(P_hf, EPS) / max(W_hf_bg_clean, EPS))`
     - Local pre-click impulsiveness over `[-160.0 ms, -26.7 ms)` (`50` frames `[j - 60, j - 10)`):
       - `local_imp_sw_db = 10 * log10(max(E_sw[j], EPS) / max(median(E_sw[j-60:j-10]), EPS))`
       - `local_imp_hf_db = 10 * log10(max(E_hf[j], EPS) / max(median(E_hf[j-60:j-10]), EPS))`
4. **Transient classification labels:**
   - **`SW_CLICK` (broadband sperm-whale-band candidate):** `band_snr_sw_db >= 10.0` AND `sw_over_hf_db >= 3.0` AND `sw_over_lf_db >= 3.0` AND `2.0 <= peak_freq_khz <= 16.0` AND `local_imp_sw_db >= 8.0` AND `tonal_conc_3bin <= 0.35`.
   - **`TONAL_TRANSIENT` (narrowband ping / radio burst / whistle):** not `SW_CLICK`, AND `band_snr_sw_db >= 10.0` AND `local_imp_sw_db >= 8.0` AND `tonal_conc_3bin > 0.35`.
   - **`HF_CLICK` (high-frequency delphinid / VHF-HF spike candidate):** not `SW_CLICK` and not `TONAL_TRANSIENT`, AND `band_snr_hf_db >= 10.0` AND `sw_over_hf_db < 0.0` AND `peak_freq_khz >= 16.0` AND `local_imp_hf_db >= 8.0`.
   - **`OTHER_TRANSIENT`:** all remaining accepted peaks.
5. **Exact `20.833 us` (`1 / 48,000 s`) arrival timestamp `p_k`:**
   - Define cosine-tapered `2-16 kHz` frequency weight `H(f)`: `0.0` for `f <= 1500` or `f >= 17500 Hz`; `1.0` for `2000 <= f <= 16000 Hz`; `0.5 * (1 - cos(pi * (f - 1500) / 500))` on `(1500, 2000) Hz`; `0.5 * (1 + cos(pi * (f - 16000) / 1500))` on `(16000, 17500) Hz`; multiplied by `0.0` whenever `f` lies within `+/- max(df, 40.0) Hz` of any detected `>= 12 dB` stationary tonal peak from Module 2.
   - For `SW_CLICK`: zero-phase bandpass-filter the zero-mean `256`-sample snippet `seg` using `H(f)` (`df = 187.5 Hz`) and set `p_k = 128*j - 64 + argmax_{n in 64..191} |y_bp[n]|` (smallest `n` on tie). For all other labels: `p_k = 128*j - 64 + argmax_{n in 64..191} |seg[n] - mu|`. Arrival time `t_k = p_k / 48,000.0`.

### 4. Periodic electronic tick screen and candidate SW click trains (usual + slow clicks `0.35-2.50 s`)

1. **File-level `CLOCK_LOCKED_TICK` screen:** Evaluated on all accepted transients (`n >= 10`) and separately on `SW_CLICK` events (`n >= 10`). Compute `1.000 s` Rayleigh concentration `R_1hz = sqrt(mean(cos(2*pi*t_k))^2 + mean(sin(2*pi*t_k))^2)` and `p_rayleigh = exp(-n * R_1hz^2)`, plus consecutive intervals `dt_i = t_{i+1} - t_i` in `[0.05, 10.5] s`. Flag the file `CLOCK_LOCKED_TICK` if any of:
   - `n >= 10` AND `R_1hz >= 0.80` AND `p_rayleigh < 1e-4`, OR
   - `>= 8` intervals in `[0.05, 10.5] s` have `cv_dt = stdev(dt) / mean(dt) < 0.015`, OR
   - `>= 8` intervals in `[0.05, 10.5] s` satisfy `|median(dt) - P| <= 0.005 s` AND `IQR(dt) <= 0.005 s` for any `P in {0.5, 1.0, 2.0, 5.0, 10.0} s`.
2. **Candidate sperm whale click trains (`SW_TRAIN`):**
   - Collapse short echo shadows among ascending `SW_CLICK` events: retain click `k` if `t_k - t_last_kept >= 0.250 s`.
   - Partition retained `SW_CLICK`s into maximal consecutive trains where every adjacent interval `ICI_i = t_{i+1} - t_i` lies in `[0.35, 2.50] s` (explicitly encompassing both usual foraging clicks `0.35-1.10 s` and slow male/hunting clicks `1.10-2.50 s`).
   - Require `n_clicks >= 6` (`>= 5` consecutive ICIs) and `median_ici in [0.35, 2.50] s`.
   - Reject as `TRAIN_CLOCK_TICK` if `cv_ici < 0.015` OR (`min_{P in {0.5, 1.0, 1.5, 2.0, 2.5}} |median_ici - P| <= 0.005 s` AND `IQR(ICI) <= 0.005 s`).
   - Reject as `TRAIN_IRREGULAR` if `cv_ici > 0.35`.
   - Remaining trains (`cv_ici in [0.015, 0.35]`, non-clock-locked) are **Candidate Sperm Whale Trains (`SW_TRAIN`)**, sub-labeled `USUAL_TRAIN` (`0.35 <= median_ici < 1.10 s`) or `SLOW_TRAIN` (`1.10 <= median_ici <= 2.50 s`).

### 5. `20.833 us` IPI structure (`2.0-9.0 ms`) and physical surface-echo depth-bound test

For every `SW_TRAIN`, select up to `30` clicks with highest `band_snr_sw_db` (ties broken by earliest `p_k`), sorted chronologically `k = 0..K-1`.

1. **Multipulse IPI test (`2.0-9.0 ms`, lag resolution `1 / 48,000 s = 20.833 us`):**
   - Note on physical resolution: at `48 kHz`, one sample lag is `20.833 us` (`~0.5%` quantization at `4.0 ms`, `~0.3%` at `7.0 ms`), which is coarse for very short calf/female IPIs `< 3 ms` but well-suited to mature Gulf of Alaska males (`4.5-9.0 ms`).
   - For each selected click `p_k`, extract `1,024` samples (`21.333 ms`, `[p_k - 128, p_k + 896)`), subtract window mean, compute the `2-16 kHz` (tonal-notched) analytic Hilbert envelope `env[0..1023]` via `1,024`-pt FFT (`H(f)` times analytic multiplier `1` at `m=0, 512`, `2` for `1..511`, `0` for `513..1023`), set `e0[n] = env[n] - mean(env)`, and compute normalized autocorrelation `R_k[tau] = (sum_{n=0}^{1023-tau} e0[n] * e0[n+tau]) / max(sum_{n=0}^{1023} e0[n]^2, EPS)` for `tau in [0, 512]`.
   - Stack `R_mean[tau] = mean_k(R_k[tau])`, `R_even[tau]` (even `k`), and `R_odd[tau]` (odd `k`).
   - Detrend over `tau in [96, 432]` (`2.0000..9.0000 ms`, `337` lags) by subtracting symmetric flanking mean `B[tau] = mean(R[tau-24 : tau-6] + R[tau+7 : tau+25])` (`36` flanking lags covering `+/- 0.50 ms` outside central `+/- 0.125 ms` peak core): `D[tau] = R[tau] - B[tau]`.
   - Compute `z_ipi[tau] = (D_mean[tau] - median(D_mean)) / max(MAD_sigma(D_mean), EPS)`. Let `ipi_ms = argmax(z_ipi) / 48.0`, `ipi_even_ms = argmax(D_even) / 48.0`, `ipi_odd_ms = argmax(D_odd) / 48.0` (smallest `tau` on tie).
   - **`IPI_CONFIRMED`** iff `z_ipi_max >= 5.0` AND `|ipi_odd_ms - ipi_even_ms| <= 0.15 ms`.
2. **Physical surface-echo depth-bound test:**
   - By the triangle inequality, direct-to-surface-reflection lag cannot exceed `2 * z_h / c`. Using conservative cold Gulf of Alaska sound speed `c_min = 1,465 m/s` plus deployment depth tolerance:
     - Deep sensor (`z_h = 304 m`): `2 * 304 / 1465 = 415.0 ms` -> freeze **`bound_ms = 435.0 ms`**.
     - Shallow sensor (`z_h = 48 m`): `2 * 48 / 1465 = 65.5 ms` -> freeze **`bound_ms = 75.0 ms`**.
   - For each selected click `p_k`, extract `32,768` samples (`682.667 ms`, `[p_k - 256, p_k + 32512)`), subtract mean, compute the `2-16 kHz` (tonal-notched) analytic Hilbert envelope `env_e` via `32,768`-pt FFT, bin into `1,024` RMS bins of `32` samples (`0.66667 ms` per bin; bin `8` starts at exact `p_k`, center lag `(b - 8 + 0.5) * (32 / 48.0)` ms), and normalize each click by its direct-arrival peak over bins `6..14` (`[-1.333, +4.667) ms`).
   - **Next-click guard (essential at `304 m` sensor depth):** For each click `k`, let `t_next(k)` be the next retained `SW_CLICK` after `t_k` with `t_next - t_k >= 0.35 s` (or `t_k + 1.0` if none exists), and set `valid_end_ms(k) = (t_next(k) - t_k) * 1000.0 - 40.0`. At each bin `b`, `E_stack[b]` is the median of normalized click values over clicks satisfying `lag_ms(b) < valid_end_ms(k)` (defined iff `n_valid[b] >= 4`). This prevents real fast clicks (`ICI = 0.45-0.65 s`) from being mistaken for impossible late surface echoes beyond `435 ms`.
   - Over bins `b = 26..996` (`lag_ms = 12.333..659.000 ms`) where `E_stack[b]` and all `30` symmetric flanking bins `E_stack[b-18 : b-3]` and `E_stack[b+4 : b+19]` (`+/- 12.0 ms` outside central `+/- 2.0 ms` core) are defined, compute `E_det[b] = E_stack[b] - B_e[b]` and `z_echo[b] = (E_det[b] - median(E_det)) / max(MAD_sigma(E_det), EPS)`.
   - Split defined bins into physically allowed (`lag_ms <= bound_ms`) and physically forbidden (`lag_ms > bound_ms`). Let `(z_in, lag_in_ms)` and `(z_out, lag_out_ms)` be the maxima in each non-empty zone (`-inf` if empty).
   - Classify each `SW_TRAIN`:
     - **`ECHO_BOUND_VIOLATION`:** forbidden zone non-empty AND `z_out >= 6.0` AND `z_out > z_in`.
     - **`ECHO_PHYSICAL_PASS`:** allowed zone non-empty AND `z_in >= 6.0` AND NOT `ECHO_BOUND_VIOLATION`.
     - **`ECHO_ABSENT`:** otherwise.

## Prespecified archive verdict rules

Evaluated once across all 24 blind independent dates (`13` `DEEP_53F_CO`, `1` `DEEP_53F_DF`, `6` `DEEP_77C`, `4` `SHALLOW_77C`):

1. **`HARDWARE_OR_UNSUITABLE`** if ANY of the following holds:
   - In the primary deep-pelagic broadband candidate stratum (`DEEP_53F_CO`, `13` dates), `>= 4` of `13` files fail `hw_integrity_ok` (`header_ok`, `dc_fail`, `clip_fail`, `dropout_fail`, `vhf_dropout_fail`, `narrowband_fail`, or `tonal_fail`), OR
   - Across all `24` slices, `>= 12` of `24` files fail `hw_integrity_ok`, OR
   - `>= 6` of `24` files trigger `CLOCK_LOCKED_TICK`, OR
   - `>= 2` candidate `SW_TRAIN`s trigger `ECHO_BOUND_VIOLATION`.
2. **`USABLE_ARCHIVE`** if NOT `HARDWARE_OR_UNSUITABLE` AND:
   - `>= 3` distinct deep dates (`water_depth >= 1,000 m`) with `hw_integrity_ok == True` contain at least one `SW_TRAIN`, AND
   - `>= 2` of those deep dates have at least one `SW_TRAIN` passing either `IPI_CONFIRMED` or `ECHO_PHYSICAL_PASS`.
   (If only `DEEP_53F_CO` passes hardware gates while `77C`/`df-of` buoys fail DIFAR bandwidth or tonal checks, `USABLE_ARCHIVE` is explicitly qualified as restricted to the `53F co-of` subset.)
3. **`LOW_YIELD_ARCHIVE`** if NOT `HARDWARE_OR_UNSUITABLE` and the `USABLE_ARCHIVE` deep-water yield thresholds are not met (`< 3` clean deep dates with `SW_TRAIN` or `< 2` clean deep dates with IPI/echo confirmation).

## Competing explanations, limitations, and replay discipline

- **VHF radio artifacts and DIFAR multiplexing:** Sonobuoys can suffer FM static bursts, squelch dropouts, `7.5/15.0 kHz` DIFAR pilot/subcarrier lines, narrowband radio interference, and passband roll-off. Every sub-check is scored and reported per file, per hardware model/setting (`53F/co-of`, `53F/df-of`, `77C/blank`, `77C/Tied`), and per deployment age (`early` vs `mid`).
- **Delphinids, killer whales, and vessel noise:** Guarded by `sw_over_hf_db >= 3.0 dB`, `sw_over_lf_db >= 3.0 dB`, `peak_freq_khz in [2.0, 16.0] kHz`, `tonal_conc_3bin <= 0.35`, `local_imp_sw_db >= 8.0 dB`, `ICI in [0.35, 2.50] s`, and IPI/surface-echo corroboration. `TONAL_TRANSIENT`, `HF_CLICK`, and `OTHER_TRANSIENT` counts plus the `4` shallow-shelf (`SHALLOW_77C`) negative-habitat control slices are reported transparently.
- **Single-channel and 24-minute pilot limits:** A single sonobuoy channel provides no 3D localization (`Hear 3 -> 4` remains unaffected). A 24-minute blind draw (`20` deep dates) has 95% binomial upper bound `~16.8%` on `0/20` deep dates, so `LOW_YIELD_ARCHIVE` means unscreened 1-minute occupancy is low, not that sperm whales are absent across the full 186-sonobuoy cruise.
- **Independent verification:** Commit C2 delivers `analyze.py` (`--self-test`, `--no-write`, `WHALES_DATA_DIR`), a completely independent `recount.py` (zero shared imports with `analyze.py`, independent FLAC decoder and DSP implementation, own `--self-test`, 100% line-by-line verification of `summary.txt`), `manifest.csv`, `summary.txt`, and `results.md`. `plan.md` stays frozen byte-for-byte after C1.
