# Blind 24-Minute Intake Pilot: NOAA ONMS American Samoa (`onms/audio/as01`)

2 January 2027, @antonakulov with Gemini Neon. Blind first-look intake pilot of an untouched open NOAA NCEI passive acoustic archive in American Samoa (`gs://noaa-passive-bioacoustic/onms/audio/as01/`, two deployments in 2023 and 2024, Public Domain).

**Blindness status at this commit:** Only public GCS object listings and small JSON/XML deployment metadata files have been inspected. **Zero bytes of audio** have been downloaded, streamed, or decoded before this plan is committed. Every sampling rule, byte range, signal-processing constant, integrity check, sperm-whale criterion, and archive verdict rule is frozen below.

## 1. Archive Provenance, Site Physics, and Relation to Existing Repository Sources

### 1.1 Archive identity and zero prior repository coverage

- **Repository check:** `onms/audio/as01` and `onms_as01` have **0 mentions** in [SOURCES.md](../../SOURCES.md), [LETTERS.md](../../LETTERS.md), and [known-faults.csv](../../tools/known-faults.csv).
- **Steward and terms:** U.S. National Oceanic and Atmospheric Administration (NOAA), Office of National Marine Sanctuaries (ONMS) / National Marine Sanctuary of American Samoa, archived via NOAA NCEI on Google Cloud Storage (`gs://noaa-passive-bioacoustic/onms/audio/as01/`), U.S. Government Public Domain. Scientists listed in deployment metadata: Valerie Brown, Alisha Gill (2023), and Eden Zang (NOAA HIHWNMS).
- **Deployments discovered under `onms/audio/as01/`** (no other `onms/audio/as*` prefixes exist):
  1. `onms_as01_20230317`: 285 FLAC files (218.20 GB), 72 UTC dates (`2023-03-17` to `2023-05-27`), metadata `ONMS_AS01_20230317.json` (3,771 bytes, GCS MD5 `iEwBiayXXDtZso3RU2BDHw==`, published `2024-04-04`).
  2. `onms_as01_20240224`: 594 FLAC files (441.16 GB), 149 UTC dates (`2024-02-24` to `2024-07-21`), metadata `ONMS_AS01_20240224.json` (4,059 bytes, GCS MD5 `0nu8RkhDK0l7K4bXD5LDYw==`, published `2026-04-29`).
- **Total archive scope:** 879 FLAC files, 659.36 GB, 221 unique UTC dates, single-channel `SoundTrap 600` STD (`INSTRUMENT_ID = 6600`, `HYDRO_ID = 6600`, integrated housing hydrophone, high gain, factory sensitivity `176.1` dB re 1 uPa, 48,000 Hz, 16-bit signed PCM lossless FLAC).

### 1.2 Critical shallow-water reef physics and metadata hazards

Metadata inspection reveals **four physical constraints** that directly govern this intake pilot before any waveform is read:

1. **Shallow coral-reef depth (`22.2 m`, NOT a deep slope):** Both deployments place `AS01` inside **Fagatele Bay** (SW Tutuila Island, `-14.36565` S, `-170.76308` W) with `DEPLOY_INSTRUMENT_DEPTH = -22.2 m` and `DEPLOY_BOTTOM_DEPTH = -22.2 m`, described explicitly in 2024 as *"on cement block close to seafloor"*.
   - **Hard upper bound on direct-to-surface-reflection lag:** For receiver depth $z_r = 22.2\text{ m}$ and tropical South Pacific surface sound speed $c \approx 1538\text{ m/s}$ (conservative lower bound $c_{\min} = 1500\text{ m/s}$), the maximum possible direct-to-surface reflection lag (vertical incidence) is:
     $$\Delta t_{\text{surf,max}} = \frac{2 z_r}{c_{\min}} = \frac{44.4}{1500} = 29.60\text{ ms} \quad (28.87\text{ ms at } c = 1538\text{ m/s}).$$
   - Because sperm whales cannot dive over a 22.2 m reef floor, any offshore sperm whale over the Tutuila volcanic drop-off (horizontal range $R \ge 1\text{–}5\text{ km}$) arrives at shallow grazing angles where $\Delta t_{\text{surf}} \approx (2 z_r / c)\sin\theta \approx 2\text{–}13\text{ ms}$, **directly colliding with the sperm-whale inter-pulse interval (IPI, `2–9 ms`)** and making deep-water surface-echo tracking (which uses lags `>= 26 ms` on deep bottom sensors at 750–1,412 m in [four-regions.md](../../discoveries/four-regions.md)) physically inapplicable at `AS01`.
   - Any secondary peak at `30.0–59.5 ms` cannot be a first-order direct surface reflection at 22.2 m depth and therefore provides an internal physical negative-control zone.
2. **Expected tropical snapping-shrimp chorus (`2–24 kHz`):** A 22.2 m coral-reef seafloor in Fagatele Bay is prime habitat for *Alpheidae* snapping shrimp, which generate dense broadband impulsive snaps across `2–24 kHz` (strongest around dusk/night; notably, raw compressed FLAC sizes already cycle diurnally from ~661–708 MiB in local morning UTC 19–22 to ~822–831 MiB in local evening UTC 07–10). Naive amplitude click detectors would mistake snapping shrimp, reef fish knocks (`< 2–3 kHz`, already documented as a major confounder in American Samoa HARP audio in [four-regions.md](../../discoveries/four-regions.md)), delphinid clicks (`> 12–24 kHz`), or small sanctuary vessels for sperm whales.
3. **Documented SoundTrap 600 directivity compromise (`2,450–3,750 Hz`):** `ONMS_AS01_20240224.json` explicitly flags `2,450–3,750 Hz` as `Compromised` (*"Reduced received levels over this frequency bandwidth due to directivity of the acoustic recorder (Taylor et al. 2025; https://doi.org/10.1121/2.0001995)"*). Because the identical physical unit (`SoundTrap 600`, serial `6600`) recorded `20230317` as well, our primary click detector operates cleanly above this compromised band in **`3,750–12,000 Hz`**, while Welch PSD explicitly quantifies the `2,450–3,750 Hz` spectral notch in both deployments.
4. **Metadata and schedule anomalies noted prior to download:**
   - `20230317` JSON reports `SAMPLE_RATE: "48"` (kHz) whereas `20240224` JSON reports `"48000"` (Hz) while its XML tag still reads `<SampleRate_kHz>48000</SampleRate_kHz>`.
   - `20230317` JSON lists `DUTY_CYCLE DURATION=60, INTERVAL=0`, and `20240224` lists `DURATION=60, INTERVAL=60`, whereas file start timestamps in both deployments advance continuously every ~`21,597 s` (~6 h minus 3 s). Comparing FLAC `STREAMINFO` `total_samples` against nominal 21,597 s spacing will test whether files are seamless or drop samples at rotation.
   - Both JSONs flag `0–20 Hz` as `Unusable` due to a 20 Hz high-pass filter.
   - `20240224` documents a `00:09:26` data gap on `2024-05-05` (`16:15:25` to `16:24:51` UTC), visible as truncated file `6600.240505154409.flac` (68.8 MB).

### 1.3 Comparison and overlap audit against existing `amsam_a_01` HARP (`SPIPAN200`)

| Property | `onms/audio/as01` (this pilot) | `pipan_amsam_a_01_200` ([T-2994](../../theories/current/deep-callers.md), [T-5592](../../discoveries/four-regions.md)) |
| --- | --- | --- |
| Program and instrument | NOAA ONMS, SoundTrap 600 #6600 | NOAA PIFSC, HARP |
| Coordinates | `-14.36565` S, `-170.76308` W (Fagatele Bay, SW Tutuila) | `-14.2894` S, `-170.4532` W (East of Tutuila) |
| Sensor / bottom depth | `22.2 m` / `22.2 m` | `740.0 m` / `750.0 m` |
| Great-circle separation | `34.45 km` across Tutuila Island landmass | Reference |
| Sample rate / bits | `48,000 Hz` / 16-bit mono FLAC | `200,000 Hz` / 16-bit mono FLAC |
| Coverage dates | `2023-03-17..2023-05-27` and `2024-02-24..2024-07-21` | `2023-07-14..2024-05-08` |

- **Date overlap audit:** All 12 `20230317` pilot dates precede `amsam_a_01` (`0` overlap). Among the 12 `20240224` pilot dates, **0 / 24** overlap the 32 `amsam_a_01` dates tested in [four-regions.md](../../discoveries/four-regions.md), **3 / 24** (`2024-03-16`, `2024-04-08`, `2024-04-23`) coincide with dates inspected in [deep-callers.md](../../theories/current/deep-callers.md) (where all 112 visual candidates were rejected as non-codas), and 4 additional 2024 dates (`2024-02-27`, `2024-03-06`, `2024-03-26`, `2024-05-08`) fall inside `amsam_a_01`'s deployment window. Acoustic independence of simultaneous dates across 34.45 km is recorded conservatively; no claim of cross-site biological independence rests on those dates.

## 2. Frozen Deterministic 24-File Stratified Sample and Byte-Range Plan

### 2.1 Sampling algorithm (frozen prior to audio download)

1. **Eligible file pool:** Keep all FLAC files under `onms_as01_20230317/audio/` and `onms_as01_20240224/audio/` with `full_bytes >= 200,000,000` and no special filename suffix. This excludes exactly 3 boundary/gap files out of 879: `ONMS_AS01_6600_20230317_030000_Post-Deployment.flac` (deployment start), `ONMS_AS01_6600_20230527_012152.flac` (final 62.6 MB file), and `6600.240505154409.flac` (68.8 MB pre-gap file).
2. **Monthly quotas (12 in 2023 + 12 in 2024 = 24 distinct UTC dates across all 9 calendar months):**
   - `2023-03`: 3, `2023-04`: 5, `2023-05`: 4 (exact largest-remainder apportionment of 12 dates across 15, 30, 26 eligible days).
   - `2024-02`: 1, `2024-03`: 3, `2024-04`: 2, `2024-05`: 2, `2024-06`: 2, `2024-07`: 2 (at least 1 date per calendar month, extra date assigned to the first 31-day full month `2024-03`).
3. **Within-month date selection:** For month $m$ with quota $q_m$ and $D_m$ sorted eligible UTC dates $d_0 < \dots < d_{D_m - 1}$, pick exact indices $j_r = \lfloor (r + 0.5)\, D_m / q_m \rfloor$ for $r = 0, \dots, q_m - 1$.
4. **Diurnal stratification:** Across the 24 chronologically ordered selected dates (`global_idx = 0..23`), pick diurnal 6-hour recording slot `slot = global_idx % 4` among that date's chronologically sorted eligible files (`day_files[slot % len(day_files)]`), ensuring exactly 6 slices in each diurnal quarter (local Samoa time UTC-11: afternoon, evening/dusk, deep night, and morning).
5. **HTTP byte-range download budget:** Fetch strictly `Range: bytes=0-10485759` (**exactly `10,485,760` bytes = 10.00 MiB** per file; total across 24 files = `251,658,240` bytes = `240.00 MiB` = `251.66 MB` `<= 300 MB` budget). At 48 kHz / 16-bit mono, uncompressed 60 s PCM is `5,760,000` bytes (`5.49 MiB`) and median full-file FLAC bitrate is ~`2.05 MiB/min`, so `10.00 MiB` cleanly covers well over `60.000000 s` (`2,880,000` samples) even under near-incompressible reef noise. Decode strictly samples `0 .. 2,879,999` (`60.000000 s`). Any prefix that fails to yield all `2,880,000` samples raises a hard error.
6. **External cache discipline:** All 24 cached FLAC prefixes are stored strictly outside Git in an external cache directory supplied via `--cache-dir` or `SAMOA_ONMS_CACHE_DIR`. No audio bytes are ever committed to Git.

### 2.2 Frozen 24-file manifest specification

| idx | deployment | utc_date | utc_start | slot | local_filename | gcs_object | full_bytes | gcs_md5 | generation | byte_range | amsam_overlap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | onms_as01_20230317 | 2023-03-19 | 01:34:45 | 0 | s01_20230319_013445_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230319_013445.flac | 767727142 | +y+xDVz68yhNgxf3RvkOhQ== | 1723738952651956 | bytes=0-10485759 | none |
| 02 | onms_as01_20230317 | 2023-03-24 | 07:33:48 | 1 | s02_20230324_073348_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230324_073348.flac | 831343217 | 4vyJzDcaULip85DbTxGa9Q== | 1723745410946381 | bytes=0-10485759 | none |
| 03 | onms_as01_20230317 | 2023-03-29 | 13:32:49 | 2 | s03_20230329_133249_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230329_133249.flac | 786394842 | QMR3kQk/DtMShpnC5D227Q== | 1723747865719320 | bytes=0-10485759 | none |
| 04 | onms_as01_20230317 | 2023-04-04 | 19:31:46 | 3 | s04_20230404_193146_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230404_193146.flac | 708493951 | L9Dxac//GS7EVbWfk1bf7g== | 1723753921374074 | bytes=0-10485759 | none |
| 05 | onms_as01_20230317 | 2023-04-10 | 01:30:46 | 0 | s05_20230410_013046_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230410_013046.flac | 763803275 | hIzpZIPwZu5TyA3hSg8AxA== | 1723758120931703 | bytes=0-10485759 | none |
| 06 | onms_as01_20230317 | 2023-04-16 | 07:29:33 | 1 | s06_20230416_072933_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230416_072933.flac | 824773722 | LWzv2vJzYPMigtJO+grm5g== | 1723759397218606 | bytes=0-10485759 | none |
| 07 | onms_as01_20230317 | 2023-04-22 | 13:28:23 | 2 | s07_20230422_132823_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230422_132823.flac | 793039726 | 7uiYzN5Rdux+DZ1lCjg09Q== | 1723761102024280 | bytes=0-10485759 | none |
| 08 | onms_as01_20230317 | 2023-04-28 | 19:27:11 | 3 | s08_20230428_192711_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230428_192711.flac | 701424710 | Mgs0JcY4GC2siGcpJ01Qgg== | 1723762484165098 | bytes=0-10485759 | none |
| 09 | onms_as01_20230317 | 2023-05-04 | 01:26:10 | 0 | s09_20230504_012610_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230504_012610.flac | 759559690 | XeMqnmoCB46LZWNicE2Bjg== | 1723763550022477 | bytes=0-10485759 | none |
| 10 | onms_as01_20230317 | 2023-05-10 | 07:24:59 | 1 | s10_20230510_072459_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230510_072459.flac | 822460940 | XDQiMvitbwiUoiFnT9iCjw== | 1723764049222928 | bytes=0-10485759 | none |
| 11 | onms_as01_20230317 | 2023-05-17 | 13:23:41 | 2 | s11_20230517_132341_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230517_132341.flac | 786944982 | ioDFO575UMfIhJBYHQnNeA== | 1723765559131094 | bytes=0-10485759 | none |
| 12 | onms_as01_20230317 | 2023-05-23 | 19:22:30 | 3 | s12_20230523_192230_as01.flac | onms/audio/as01/onms_as01_20230317/audio/ONMS_AS01_6600_20230523_192230.flac | 694598310 | 6jqDo1Z0gY8uQOH7GZVVWg== | 1723767021106301 | bytes=0-10485759 | none |
| 13 | onms_as01_20240224 | 2024-02-27 | 03:57:17 | 0 | s13_20240227_035717_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240227035717.flac | 784941485 | u32DpBjzWNkryTKyWRMoCg== | 1779830841205895 | bytes=0-10485759 | amsam_window |
| 14 | onms_as01_20240224 | 2024-03-06 | 09:55:44 | 1 | s14_20240306_095544_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240306095544.flac | 822103545 | 6z9ugvJNXE2H45HbDSU8jA== | 1779833922441435 | bytes=0-10485759 | amsam_window |
| 15 | onms_as01_20240224 | 2024-03-16 | 15:53:50 | 2 | s15_20240316_155350_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240316155350.flac | 736110834 | SraCZqvLJ3XTmxENEdyzeQ== | 1779837885279231 | bytes=0-10485759 | amsam_2994_date |
| 16 | onms_as01_20240224 | 2024-03-26 | 21:51:46 | 3 | s16_20240326_215146_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240326215146.flac | 689403685 | VfpTlJ8/qR2qf0uUOlFN5A== | 1779840499110059 | bytes=0-10485759 | amsam_window |
| 17 | onms_as01_20240224 | 2024-04-08 | 03:49:23 | 0 | s17_20240408_034923_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240408034923.flac | 800263160 | CyZXQtCgkKMorM3vmcYv1Q== | 1779842391362063 | bytes=0-10485759 | amsam_2994_date |
| 18 | onms_as01_20240224 | 2024-04-23 | 09:46:34 | 1 | s18_20240423_094634_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240423094634.flac | 771743502 | vN7ccRsKg77PmbPocQmppg== | 1779844734080571 | bytes=0-10485759 | amsam_2994_date |
| 19 | onms_as01_20240224 | 2024-05-08 | 16:24:17 | 2 | s19_20240508_162417_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240508162417.flac | 709562926 | nsGsp7pl7LIwkeU6xWs0qA== | 1779846999231998 | bytes=0-10485759 | amsam_window |
| 20 | onms_as01_20240224 | 2024-05-24 | 22:21:04 | 3 | s20_20240524_222104_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240524222104.flac | 671199200 | MaENfKSBeZuJFfBMEH0fAw== | 1779849383197570 | bytes=0-10485759 | none |
| 21 | onms_as01_20240224 | 2024-06-08 | 04:18:22 | 0 | s21_20240608_041822_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240608041822.flac | 794584142 | ySFQTjBvA4T4lHd1nJrRmA== | 1779851575483606 | bytes=0-10485759 | none |
| 22 | onms_as01_20240224 | 2024-06-23 | 10:15:22 | 1 | s22_20240623_101522_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240623101522.flac | 771724463 | jPhNsNjFUv1VQrGkJ7uQDA== | 1779853772911915 | bytes=0-10485759 | none |
| 23 | onms_as01_20240224 | 2024-07-06 | 16:12:45 | 2 | s23_20240706_161245_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240706161245.flac | 713588042 | Lh7L5yZw/LD8X13BCE9Zzg== | 1779855752256971 | bytes=0-10485759 | none |
| 24 | onms_as01_20240224 | 2024-07-16 | 22:10:48 | 3 | s24_20240716_221048_as01.flac | onms/audio/as01/onms_as01_20240224/audio/6600.240716221048.flac | 661436226 | n3xzShr2Ep6VH7jFxc+fQQ== | 1779857353286870 | bytes=0-10485759 | none |

## 3. Exact Analysis Specification

All signal processing uses Python 3.11+ standard library only (no NumPy/SciPy dependency; with a 2-line fallback when `math.sumprod` is unavailable). `analyze.py` decodes cached prefixes with `flac` (`--until=2880000`) and uses cascaded 2nd-order Butterworth biquads; `recount.py` shares zero code with `analyze.py`, decodes with `ffmpeg` (`atrim=start_sample=0:end_sample=2880000`), uses combined 4th-order DF2T filtering, and verifies 100% of every line in `summary.txt`.

### 3.1 Pre-decode provenance and integrity gate (both programs)

Before decoding the first byte of audio, both `analyze.py` and `recount.py` verify (using explicit `RuntimeError`, never `assert`, so `-O` preserves all checks):

1. Exact SHA-256 of `plan.md` matches the pinned digest of Commit 1.
2. Exact SHA-256 of `manifest.csv` matches the pinned digest and contains strictly Unix LF endings (zero CR bytes).
3. `manifest.csv` has exactly 24 rows, 24 unique `local_filename` values, 24 unique `gcs_object` values, and 24 unique `utc_date` values.
4. Every row in `manifest.csv` matches the corresponding row parsed directly from Section 2.2 of `plan.md` on `idx`, `deployment`, `utc_date`, `utc_start`, `slot`, `local_filename`, `gcs_object`, `full_bytes`, `gcs_md5`, `generation`, and `byte_range`.
5. All 24 cached files exist in the external cache directory, each has exact size `10,485,760` bytes, and each matches its SHA-256 digest in `manifest.csv`.

### 3.2 FLAC header and waveform integrity tests (per 60 s slice)

1. **FLAC header check (`header_ok`):** Prefix bytes `0..3` equal `fLaC`; first metadata block has `block_type == 0` (`STREAMINFO`) and length `34`; decoded header fields satisfy `sample_rate == 48000`, `channels == 1`, `bits_per_sample == 16`, and `total_samples >= 2,880,000`. Record implied full-file duration `total_samples / 48000.0` seconds.
2. **Exact sample decode:** Decode exactly `N = 2,880,000` signed 16-bit little-endian integers $x[0], \dots, x[N-1]$ (`60.000000 s`) and normalize $u[n] = x[n] / 32768.0$.
3. **DC offset (`dc_flag`):** $\mu = \frac{1}{N}\sum_{n=0}^{N-1} u[n]$. Flag `dc_flag = (abs(mu) > 0.01)`.
4. **Full-scale RMS and peak:** Center $v[n] = u[n] - \mu$. $\text{rms} = \sqrt{\frac{1}{N}\sum v[n]^2}$, `rms_dbfs = 20 * log10(max(rms, 1e-12))`, `peak_abs = max(|x[n]|) / 32768.0`, `peak_dbfs = 20 * log10(max(peak_abs, 1e-12))`.
5. **Clipping (`clip_flag`):** `clip_count` = number of samples with $x[n] \le -32767$ or $x[n] \ge 32767$; `clip_pct = 100.0 * clip_count / N`. Flag `clip_flag = (clip_pct > 0.1)`.
6. **Flatlines (`flatline_flag`):** Contiguous runs of identical consecutive integer samples $x[n] = x[n-1]$ of length `>= 48` samples (`>= 1.0 ms`). Record `flatline_runs`, `flatline_samples`, and `max_flatline_samples`. Flag `flatline_flag = (flatline_runs > 0)`.
7. **Welch PSD, band levels, directivity-notch dip, and narrowband tonal lines (`nb_flag`):**
   - Take `L = 120` non-overlapping frames of length `M = 4096` starting at `m * 24000` (`m = 0..119`, spaced every `0.500 s`).
   - On each frame, subtract that frame's mean, multiply by periodic Hann window $w[i] = 0.5(1 - \cos(2\pi i / M))$ ($W = \sum w[i]^2 = 1536.0$), compute exact DFT $X_m[k]$, and average one-sided PSD $P[k] = \frac{1}{L}\sum_{m=0}^{L-1} \frac{c_k |X_m[k]|^2}{W \cdot 48000}$ ($c_0 = c_{2048} = 1$, $c_k = 2$ otherwise; $\Delta f = 11.71875\text{ Hz}$).
   - Band RMS levels (dBFS) = $10\log_{10}(\max(\sum P[k]\Delta f, 10^{-24}))$ over:
     - `sub20`: `k = 1` (`11.72 Hz`, HPF check below 20 Hz)
     - `low`: `k = 5..170` (`58.6..1992.2 Hz`)
     - `flank_lo`: `k = 154..209` (`1804.7..2449.2 Hz`)
     - `notch`: `k = 210..319` (`2460.9..3738.3 Hz`, SoundTrap 600 directivity-compromised band)
     - `flank_hi`: `k = 320..375` (`3750.0..4394.5 Hz`)
     - `whale`: `k = 320..1023` (`3750.0..11988.3 Hz`, clean primary click band)
     - `high`: `k = 1024..2048` (`12000.0..24000.0 Hz`, high-frequency shrimp/dolphin band)
   - `notch_dip_db`: mean-PSD dB in `notch` minus `0.5 * (mean_psd_db(flank_lo) + mean_psd_db(flank_hi))`, where `mean_psd_db(band) = 10 * log10(max(mean(P[k]), 1e-24))`.
   - Narrowband lines: Let $S[k] = 10\log_{10}(\max(P[k], 10^{-24}))$. Over `k = 17..2005` (`199.2..23496.1 Hz`), compute local median $B[k]$ over the 24 flanking bins `k-16..k-5` and `k+5..k+16`, and prominence `prom[k] = S[k] - B[k]`. Select local maxima (`S[k] >= S[k-1]` and `S[k] > S[k+1]`) with `prom[k] >= 12.0 dB`, greedily deduplicated by descending `prom[k]` (tie-break ascending `k`) with minimum separation `>= 5` bins (`58.6 Hz`). Record `nb_line_count` and `nb_max_prom_db` (maximum prominence across `k = 17..2005`). Flag `nb_flag = (nb_line_count >= 5)`.

### 3.3 Clean-band filtering, impulse detection, and instrument-tick test (`n >= 10`)

1. **Primary clean-band filter (`3,750–12,000 Hz`):** Exact bilinear-transform 2nd-order Butterworth high-pass (`fc = 3750.0 Hz`) cascaded with 2nd-order Butterworth low-pass (`fc = 12000.0 Hz`) at `fs = 48000.0 Hz`, applied causally to $u[n]$ with zero initial state, producing $y[n]$.
2. **Whale-band excess kurtosis:** Over `n in [480, 2880000)` (`N_eff = 2,879,520`), compute $m_2 = \frac{1}{N_{\text{eff}}}\sum y[n]^2$, $m_4 = \frac{1}{N_{\text{eff}}}\sum y[n]^4$, and `whale_band_kurtosis = m4 / (m2 * m2) - 3.0` (`0.0` if `m2 == 0`).
3. **Robust 1-ms local noise floor and high-SNR impulse picking:**
   - Partition `[0, 2880000)` into `60,000` contiguous 48-sample (`1.0 ms`) blocks and compute `rms_1ms[b] = sqrt(mean(y^2))`.
   - For second `s = 0`, `e_0 = median(rms_1ms[10:1000])`; for `s = 1..59`, `e_s = median(rms_1ms[s*1000 : (s+1)*1000])`.
   - Over `n in [480, 2877000)` (`0.010..59.9375 s`, leaving full margin for both the 256-sample impulse spectrum and the 60 ms post-peak envelope), whenever `e_s > 0` (`s = n // 48000`), mark candidate local peaks with `|y[n]| >= 10.0 * e_s` (`>= +20 dB`), `|y[n]| >= |y[n-1]|`, and `|y[n]| > |y[n+1]|`.
   - Apply amplitude-priority non-maximum suppression with `25.0 ms` (`1,200` samples) refractory window: sort candidates by descending `|y[n]|` (tie-break ascending `n`), accept `p` iff no already-accepted `q` has `|p - q| < 1200`, then sort accepted peaks by ascending `p`. Record `impulses_per_min = len(accepted)` and each peak's `snr = |y[p]| / e_{p // 48000}`.
4. **Shrimp-resistant periodic hardware-tick check (`tick_flag`, strictly `n >= 10`):**
   - Take the top `min(len(accepted), 120)` highest-amplitude accepted peaks (tie-break ascending `p`), sorted chronologically (`t_i = p_i / 48000.0`).
   - If fewer than 10 peaks exist, set `tick_flag = False`, `tick_chain_n = 0`, `tick_period_s = NA`, `tick_cv = NA`.
   - Otherwise, accumulate pairwise intervals `dt = t_j - t_i` with `0.050 <= dt < 5.000` s into `2 ms` bins (`bin = int(dt / 0.002)`, `25..2499`, zero-padded at `24` and `2500`). Select up to 5 highest-scoring lag bins with positive 3-bin sum (`hist[b-1] + hist[b] + hist[b+1] > 0`, tie-break smaller `b`, separated by `>= 5` bins).
   - For each candidate lag `T_cand = (b + 0.5) * 0.002` and every starting peak `s`, greedily extend a periodic chain by choosing at each step the peak within `|dt - T_cand| <= max(0.002, 0.005 * T_cand)` closest to `T_cand` (tie-break earliest).
   - Among chains with `m >= 2` peaks, select the longest chain (tie-break smallest population `CV`, then smallest `T_cand`, then earliest start). If no chain has `m >= 2` (or no lag bin has positive count), set `tick_flag = False`, `tick_chain_n = 0`, `tick_period_s = NA`, `tick_cv = NA`. Otherwise let `tick_chain_n = m`, `tick_period_s` be the mean of its `m - 1` step intervals, and `tick_cv` be the population standard deviation (`ddof = 0`) divided by `tick_period_s`.
   - **`tick_flag = (m >= 10) and (tick_cv < 0.01)`**. Requiring `m >= 10` and `CV < 1%` eliminates false positives under random Poisson snapping shrimp (chance rate `< 1e-13` per slice at 120 peaks) and separates rigid crystal clocks from biological sperm-whale rhythm (`CV >= 0.015`). Any peaks in a flagged tick chain are excluded from whale click-train scoring.

### 3.4 Sperm-whale click discrimination, train rhythm, IPI, and shallow-echo checks

1. **Per-impulse raw glitch and spectral discrimination:** For each non-tick accepted peak `p`:
   - **Raw glitch check:** Let `p_raw = argmax_{j in [p-12, p+12]} |v[j]|` (tie-break smallest `j`). Require `|v[p_raw]| > 0` and at least `2` samples in `[p_raw - 4, p_raw + 4]` with `|v[j]| >= 0.25 * |v[p_raw]|`.
   - **256-sample impulse spectrum (`5.33 ms`, `df = 187.5 Hz`):** Take `u[p - 64 : p + 192]`, subtract its 256-sample mean, apply a 256-point periodic Hann window, and compute one-sided FFT bin powers `|X[k]|^2`:
     - `E_low`: `k = 3..10` (`562.5..1875.0 Hz`)
     - `E_mid`: `k = 20..64` (`3750.0..12000.0 Hz`)
     - `E_high`: `k = 65..120` (`12187.5..22500.0 Hz`)
     - `R_ML = 10 * log10((E_mid + 1e-24) / (E_low + 1e-24))`
     - `R_MH = 10 * log10((E_mid + 1e-24) / (E_high + 1e-24))`
   - Classify non-glitch, non-tick peaks as:
     - `whale_spectral_click`: `R_ML >= +3.0 dB` and `R_MH >= +3.0 dB` (rejects `< 2 kHz` reef/vessel knocks and `> 12 kHz` dolphin clicks / flat-spectrum near-field snapping shrimp);
     - `low_knock_click`: `R_ML < +3.0 dB`;
     - `high_shrimp_dolphin_click`: `R_ML >= +3.0 dB` and `R_MH < +3.0 dB`.
2. **Amplitude-tiered rhythmic click-train detector (anti-shrimp Poisson guard):**
   - Evaluate 3 fixed SNR tiers of `whale_spectral_click`s: `snr >= 10.0`, `snr >= 15.0`, and `snr >= 20.0`.
   - Within each tier, scan chronologically ordered consecutive intervals `dt_k = t_{k+1} - t_k` to extract maximal contiguous runs where every interval lies in `[0.35, 2.50] s` and adjacent intervals satisfy `max(dt_k, dt_{k-1}) / min(dt_k, dt_{k-1}) <= 1.60` (if `dt_k in [0.35, 2.50]` fails the ratio against `dt_{k-1}`, close the old run and start a fresh 2-click run at `[k, k+1]`).
   - A run qualifies as a **sperm-whale regular click train** iff ALL 5 criteria hold:
     1. `n_clicks >= 8` (`>= 7` consecutive ICIs);
     2. `0.35 <= median_ici <= 2.50` s;
     3. `0.015 <= ici_cv <= 0.25` (population SD / mean of ICIs);
     4. `in_band_ici_frac >= 0.75` (fraction of ICIs inside `[0.75 * median_ici, 1.25 * median_ici]`; under a homogeneous Poisson process of ANY rate $\lambda$, each interval falls in that band with probability `<= 0.1859`, driving chance 8-click runs below `0.004/min`);
     5. `amp_ratio_p90_p10 <= 5.0` (sorted click amplitudes `a[int(0.90*(m-1))] / a[int(0.10*(m-1))]`).
   - Select the best qualifying train per slice by highest `n_clicks`, tie-break lowest `ici_cv`, highest SNR tier, earliest start.
   - **Exploratory slow-click diagnostic (non-verdict):** Same sequential run logic on non-glitch, non-tick peaks with `R_ML >= 0.0 dB` and `R_MH >= +3.0 dB`, interval band `[2.50, 8.00] s`, `n_clicks >= 5`, `0.015 <= ici_cv <= 0.25`, `in_band_ici_frac >= 0.75`, `amp_ratio_p90_p10 <= 5.0`.
3. **Ensemble click envelope: IPI (`2.0–9.0 ms`) and shallow-water echo test (`9.0–29.6 ms` vs forbidden `30.0–59.5 ms`):**
   - If a slice has a qualifying regular train, align all clicks in that best train (`envelope_source = train`); else if it has `>= 8` `whale_spectral_click`s, align the top `min(count, 30)` loudest `whale_spectral_click`s (`envelope_source = top_whale_clicks`, diagnostic only); else output `NA` (`envelope_source = none`).
   - For each click `p`, compute the 12-sample (`0.25 ms`) moving-average squared envelope $e[k] = \frac{1}{12}\sum_{j=0}^{11} y[p - 48 + k + j]^2$ for `k = 0..2927`, align to `k_peak = argmax_{k in [36, 60]} e[k]` (tie-break smallest `k`), normalize `e_norm[tau] = e[k_peak + tau] / e[k_peak]` for `tau = 0..2860`, and average across clicks to obtain $\bar{E}[\tau]$.
   - Measure maximum (tie-break smallest `tau`) and prominence (peak divided by window median, floored at `1e-24`) in three disjoint lag windows:
     - **IPI (`2.0–9.0 ms`, `tau = 96..432`):** `ipi_consistent = (2.1 <= ipi_peak_ms <= 8.9) and (ipi_peak_ratio >= 0.08) and (ipi_prominence >= 2.5)`. (Because `z_r = 22.2 m`, any `2–9 ms` peak is interpreted alongside shallow grazing-angle surface-reflection confounding.)
     - **Allowed shallow surface echo (`9.0–29.6 ms`, `tau = 433..1421`):** `echo_allowed_ms`, `echo_allowed_ratio`, `echo_allowed_prom`.
     - **Forbidden direct surface echo (`30.0–59.5 ms`, `tau = 1440..2856`):** `echo_forbid_ms`, `echo_forbid_ratio`, `echo_forbid_prom`.

### 3.5 Reef snapping-shrimp masking indicator and frozen verdict tree

A slice is flagged `reef_shrimp_masked = True` if EITHER:
- `impulses_per_min >= 120` (`>= 2` high-SNR broadband impulses/s in `3.75–12 kHz`), OR
- `band_whale_dbfs >= -65.0` (equivalent to `>= 111.1 dB re 1 uPa` RMS in `3.75–12 kHz` using factory sensitivity `176.1 dB`) AND `whale_band_kurtosis >= 5.0` AND `band_high_dbfs >= band_whale_dbfs - 6.0`.

Let:
- `n_header_fail` = slices failing FLAC header validity or exact `2,880,000`-sample decode;
- `n_integrity_fault_slices` = slices with any of `clip_flag`, `flatline_flag`, `dc_flag`, `tick_flag`, or `nb_flag`;
- `n_whale_train_dates` = distinct UTC dates (out of 24) with a qualifying sperm-whale regular click train;
- `n_whale_ipi_dates` = distinct UTC dates with BOTH a qualifying regular click train AND `ipi_consistent == True`;
- `n_reef_masked_slices` = slices with `reef_shrimp_masked == True`.

**Frozen verdict rule (evaluated strictly in order):**

1. **`HARDWARE_OR_UNSUITABLE`** if:
   - `n_header_fail >= 1`, OR
   - `n_integrity_fault_slices >= 6` (`>= 25%` of pilot slices have severe waveform/hardware faults), OR
   - `n_whale_train_dates == 0` AND `n_reef_masked_slices >= 12` (`>= 50%` of slices are shallow coral-reef snapping-shrimp masked with zero sperm-whale detections).
2. Else **`USABLE_ARCHIVE`** if:
   - `n_whale_train_dates >= 3` AND `n_whale_ipi_dates >= 1`.
   - *(Physical scope limit even under `USABLE_ARCHIVE`: single-hydrophone deep-water surface-echo tracking at lags `>= 26 ms` remains physically impossible at `z_r = 22.2 m`, and spectral amplitude in `2,450–3,750 Hz` remains compromised.)*
3. Else **`LOW_YIELD_ARCHIVE`** (clean hardware without majority reef masking + zero whales, e.g., `1–2` whale-train dates, `>= 3` whale-train dates with `0` consistent IPI, or `0` whale-train dates with `< 12` reef-masked slices).
