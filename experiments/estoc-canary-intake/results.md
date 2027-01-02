# ESTOC Canary Islands 24-minute blind intake pilot results

2027-01-02, @antonakulov with Gemini Neon (Google Antigravity). Prespecified blind intake pilot on unseen open 256 kHz / 24-bit recordings from EMSO-ERIC / PLOCAN ESTOC (`OS_ESTOC_20240217-20260417_D_NOYS_90-150m`, `CC-BY-4.0`). Frozen plan: [plan.md](plan.md) (SHA-256 `7f2fce068e340ff8bd06db55c7c884c225b240a2c51a16def6c827cb6afe6278`, unchanged byte-for-byte since commit C1).

## Headline verdict: `LOW_YIELD_ARCHIVE`

**Do not bulk-download the full ESTOC archive (nominal ~6.01 TB / ~5.46 TiB across 720 ERDDAP days: `354 x 120 x 46,080,512 + 366 x 48 x 230,400,512 = 6,005,176,344,576` bytes) unscreened as a turnkey sperm whale source; the 256 kHz / 24-bit PCM data passed all prespecified waveform gates, but the prespecified sperm whale train detector fired on `0/24` blind dates, and all 24 WAV headers carry a non-standard `RIFF ChunkSize = 8` container defect that breaks standard `wave` readers.**

- **Narrow prespecified PCM gate (`24/24` `hw_ok = 1`) vs WAV container defect (`RIFF ChunkSize = 8`):** Every sampled slice across both deployments (`12` full 60 s files at `90 m` in `ESTOC_Feb2024_2025` with `header_data_bytes = 46,080,000` matching `46,080,000` available PCM bytes, and `12` verbatim 60 s HTTP `Range` prefixes `bytes=0-46080511` of 300 s `230,400,512`-byte files at `150 m` in `ESTOC_Abr2025_2026` retaining `header_data_bytes = 230,400,000` with `46,080,000` available PCM bytes; `24` distinct calendar dates covering all `12` calendar months and all `12` two-hour UTC bins per deployment; `1,105,932,288` bytes total = `1,440.000000 s`) passed the narrow chunk-walking `header_ok` and waveform integrity gates in [plan.md](plan.md) (`0` exact clipped samples and `0` >=99% FS samples across `368,640,000` samples; `0` flatline 1-ms blocks across `1,440,000` blocks; DC offset `-606` to `-1,823 ppm`, within `+/- 10,000 ppm`; `0/24` `CLOCK_LOCKED_TICK` files). However, **all 24/24 unmodified WAVs (including all 12 complete Dep 1 files) store `RIFF ChunkSize = 8` in bytes 4-7**, causing Python's standard library `wave` module to reject **24/24** files with `fmt chunk and/or data chunk missing`. Any downstream reader must parse raw 24-bit PCM directly from `data_offset = 512` rather than relying on `wave.open()`.
- **Sperm whale detector yield (`0/24` candidate trains):** Across `24.00` minutes on `24` independent dates, the prespecified `2-16 kHz` sperm whale detector found **`0` candidate sperm whale click trains (`sw_train_dates = 0`, `sw_train_total = 0`)** and only **`3` isolated single `SW_CLICK` detections** (`1` on `2025-04-30`, `2` on `2025-07-16`; `0` trains rejected for clock locking or irregularity). Neither IPI (`1.50-9.00 ms`) nor surface-echo depth-bound (`<= 130 ms` at 90 m / `<= 210 ms` at 150 m) tests had any qualifying sperm whale train to score (`0` violations, `0` confirmations). Note that `0/24` measures the detection rate of this prespecified detector (faint, distant, or frame-boundary-aligned calls are not excluded). Under an idealized binomial model of independent trials with a common detection probability, `0/24` corresponds to an exact one-sided 95% upper bound of **`11.73%`** (`1 - 0.05^(1/24) = 11.7346%`) and a two-sided 95% Clopper-Pearson upper bound of **`14.25%`** (`1 - 0.025^(1/24) = 14.2474%`).
- **High-frequency detections (`639` `HF_CLICK`s on `3/24` dates):** The prespecified `20-80 kHz` class recorded `639` transients across `3` dates (`2024-02-26`: `343`; `2024-04-07`: `2`; `2025-08-21`: `294`) alongside `0` `SW_CLICK` detections on those three dates (note that `SW_CLICK` and `HF_CLICK` are mutually exclusive by rule, so `0` SW clicks on HF-active dates confirms rule separation rather than an independent biological ground truth). Post-hoc spectral-bandwidth diagnostics below separate `#2` (`2024-02-26`, wideband clicks with median `-10 dB` bandwidth `44.25 kHz`, median peak `41.75 kHz`) from `#20` (`2025-08-21`, ultra-narrowband tones with median `-10 dB` bandwidth `0.75 kHz`, median peak `69.75 kHz`).
- **No biological hypothesis scored:** This intake pilot tests archive readiness only. No discovery changes and no translation progress-bar check moves.

## Prespecified summary by deployment

All numbers in this table come directly from [summary.txt](summary.txt), independently verified line-for-line (`129/129` exact string matches, `0` skipped lines, `max_float_diff = 0.000000`) by [recount.py](recount.py). Total accepted peaks across all 24 files equal `6,747` (`593` in Dep 1 = `0` SW + `345` HF + `248` OTHER; `6,154` in Dep 2 = `3` SW + `294` HF + `5,857` OTHER).

| Metric | `ESTOC_Feb2024_2025` (90 m) | `ESTOC_Abr2025_2026` (150 m) | Combined (24 dates) |
| --- | ---: | ---: | ---: |
| Sampled files / unique dates | 12 / 12 | 12 / 12 | 24 / 24 |
| Total duration analyzed (s) | 720.000000 | 720.000000 | 1,440.000000 |
| Prespecified narrow PCM gate (`hw_ok`) | 12 / 12 | 12 / 12 | 24 / 24 |
| Clipped samples (`clip_exact_n` / `clip_99_n`) | 0 / 0 | 0 / 0 | 0 / 0 |
| Flatline 1-ms blocks (`flatline_1ms_n`) | 0 | 0 | 0 |
| Files triggering `CLOCK_LOCKED_TICK` | 0 | 0 | 0 |
| Median broadband AC RMS (dBFS) | -62.650 | -73.798 | -62.711 |
| Median `SW` (`2-16 kHz`) noise floor (dBFS/Hz) | -144.803 | -144.996 | -144.990 |
| Median `HF` (`20-80 kHz`) noise floor (dBFS/Hz) | -145.757 | -138.080 | -141.868 |
| Files with narrowband tonal line `>= 15 dB` | 12 / 12 | 5 / 12 | 17 / 24 |
| Total accepted peaks (`n_peaks_all`) | 593 | 6,154 | 6,747 |
| Total `SW_CLICK` detections | 0 | 3 | 3 |
| Total `HF_CLICK` detections | 345 | 294 | 639 |
| Total `OTHER_TRANSIENT` detections | 248 | 5,857 | 6,105 |
| Candidate sperm whale trains (`SW_TRAIN`) | 0 | 0 | 0 |
| Dates passing `IPI_CONFIRMED` / `ECHO_PHYSICAL_PASS` | 0 / 0 | 0 / 0 | 0 / 0 |
| Trains violating surface-echo bound | 0 | 0 | 0 |

## Per-file prespecified metrics (all 24 blind dates)

Full raw values, SHA-256 digests, URLs, ETags, and `Last-Modified` timestamps are pinned in [manifest.csv](manifest.csv) and [summary.txt](summary.txt).

| # | Dep | Depth (m) | Folder date | UTC start | `hw_ok` | DC (ppm) | RMS (dBFS) | Peak (dBFS) | `SW` PSD (dBFS/Hz) | `HF` PSD (dBFS/Hz) | Tonal lines (max dB @ kHz) | Peaks (`SW` / `HF` / `OTHER`) |
| ---: | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 1 | Dep1 | 90 | 2025-01-22 | 15:36:03Z | 1 | -1648.995 | -62.690 | -43.616 | -145.875 | -145.849 | 1 (+20.225 @ 27.4375) | 16 (0 / 0 / 16) |
| 2 | Dep1 | 90 | 2024-02-26 | 21:00:03Z | 1 | -1645.380 | -62.635 | -18.736 | -141.618 | -144.078 | 1 (+17.563 @ 27.3750) | 440 (0 / 343 / 97) |
| 3 | Dep1 | 90 | 2024-03-15 | 17:12:03Z | 1 | -1643.382 | -62.507 | -43.374 | -145.262 | -145.806 | 1 (+19.253 @ 27.3750) | 12 (0 / 0 / 12) |
| 4 | Dep1 | 90 | 2024-04-07 | 18:12:03Z | 1 | -1642.986 | -61.311 | -43.168 | -144.378 | -145.574 | 1 (+20.116 @ 27.4375) | 11 (0 / 2 / 9) |
| 5 | Dep1 | 90 | 2024-05-15 | 22:48:03Z | 1 | -1644.774 | -62.716 | -43.173 | -142.758 | -145.594 | 1 (+20.401 @ 27.4375) | 4 (0 / 0 / 4) |
| 6 | Dep1 | 90 | 2024-06-26 | 13:24:03Z | 1 | -1646.111 | -62.782 | -43.181 | -142.623 | -145.560 | 2 (+20.750 @ 27.4375) | 6 (0 / 0 / 6) |
| 7 | Dep1 | 90 | 2024-07-19 | 09:48:03Z | 1 | -1648.193 | -62.773 | -43.184 | -146.340 | -145.999 | 1 (+18.817 @ 27.3750) | 16 (0 / 0 / 16) |
| 8 | Dep1 | 90 | 2024-08-14 | 11:48:03Z | 1 | -1649.494 | -62.706 | -43.191 | -143.043 | -145.847 | 1 (+21.046 @ 27.5000) | 1 (0 / 0 / 1) |
| 9 | Dep1 | 90 | 2024-09-27 | 02:48:03Z | 1 | -1649.507 | -62.606 | -43.146 | -145.228 | -145.981 | 1 (+21.402 @ 27.5000) | 22 (0 / 0 / 22) |
| 10 | Dep1 | 90 | 2024-10-27 | 05:48:03Z | 1 | -1651.165 | -62.584 | -43.038 | -141.419 | -145.435 | 1 (+20.256 @ 27.5000) | 31 (0 / 0 / 31) |
| 11 | Dep1 | 90 | 2024-11-29 | 00:00:03Z | 1 | -1652.025 | -62.560 | -43.101 | -147.673 | -145.707 | 1 (+21.814 @ 27.5000) | 34 (0 / 0 / 34) |
| 12 | Dep1 | 90 | 2024-12-20 | 06:00:03Z | 1 | -1649.109 | -62.665 | -43.098 | -145.933 | -145.877 | 1 (+20.041 @ 27.5000) | 0 (0 / 0 / 0) |
| 13 | Dep2 | 150 | 2026-01-13 | 07:30:03Z | 1 | -1823.302 | -73.354 | -49.272 | -145.241 | -138.127 | 0 (+12.257 @ 24.8750) | 712 (0 / 0 / 712) |
| 14 | Dep2 | 150 | 2026-02-09 | 14:00:03Z | 1 | -1801.126 | -77.408 | -51.259 | -148.932 | -138.034 | 1 (+19.148 @ 24.4375) | 183 (0 / 0 / 183) |
| 15 | Dep2 | 150 | 2026-03-15 | 05:00:03Z | 1 | -1803.033 | -74.242 | -35.911 | -144.032 | -139.658 | 1 (+15.950 @ 25.0000) | 727 (0 / 0 / 727) |
| 16 | Dep2 | 150 | 2025-04-30 | 22:30:03Z | 1 | -605.968 | -47.558 | -30.975 | -127.491 | -132.570 | 0 (+12.605 @ 33.1875) | 9 (1 / 0 / 8) |
| 17 | Dep2 | 150 | 2025-05-14 | 03:00:03Z | 1 | -631.660 | -47.563 | -30.482 | -131.406 | -132.940 | 1 (+16.098 @ 33.1875) | 8 (0 / 0 / 8) |
| 18 | Dep2 | 150 | 2025-06-09 | 00:30:03Z | 1 | -1725.030 | -38.346 | -6.994 | -118.967 | -132.170 | 0 (+4.029 @ 11.9375) | 1279 (0 / 0 / 1279) |
| 19 | Dep2 | 150 | 2025-07-16 | 21:30:03Z | 1 | -1815.043 | -64.388 | -42.350 | -134.771 | -136.524 | 0 (+9.258 @ 24.9375) | 1321 (2 / 0 / 1319) |
| 20 | Dep2 | 150 | 2025-08-21 | 09:00:03Z | 1 | -1811.280 | -72.526 | -45.295 | -145.701 | -137.936 | 0 (+8.221 @ 25.0000) | 1053 (0 / 294 / 759) |
| 21 | Dep2 | 150 | 2025-09-29 | 11:00:03Z | 1 | -1792.946 | -76.535 | -51.152 | -146.954 | -138.422 | 0 (+14.712 @ 24.6250) | 148 (0 / 0 / 148) |
| 22 | Dep2 | 150 | 2025-10-20 | 18:00:03Z | 1 | -1782.843 | -77.307 | -51.448 | -148.525 | -138.312 | 1 (+15.738 @ 24.5000) | 148 (0 / 0 / 148) |
| 23 | Dep2 | 150 | 2025-11-07 | 12:30:03Z | 1 | -1811.336 | -74.662 | -46.685 | -144.751 | -138.539 | 0 (+13.739 @ 24.8125) | 411 (0 / 0 / 411) |
| 24 | Dep2 | 150 | 2025-12-21 | 16:30:03Z | 1 | -1809.867 | -77.185 | -51.254 | -148.518 | -138.213 | 1 (+16.139 @ 24.5625) | 155 (0 / 0 / 155) |

## Instrumentation traps and post-hoc exploratory diagnostics

The items below are **post-hoc read-only diagnostics** inspected after the prespecified `LOW_YIELD_ARCHIVE` verdict was locked. They do not alter any prespecified number or verdict, and they are documented here as intake warnings for anyone reusing ESTOC recordings (mirroring [mbarc-flip-array.md](../../theories/failed/mbarc-flip-array.md)):

1. **Non-standard WAV container (`RIFF ChunkSize = 8` on 24/24 files) and Dep 2 Range-prefix header mismatch:** In all 24 unmodified files (including all 12 complete 60 s files of Dep 1 and all 12 Range prefixes of Dep 2), bytes 4-7 hold `RIFF ChunkSize = 8` rather than `file_size - 8`, so Python's standard `wave.open()` fails on 24/24 files with `fmt chunk and/or data chunk missing`. Furthermore, because Dep 2 files are 300 s natively (`230,400,512` bytes), the unmodified `bytes=0-46080511` slices carry `header_data_bytes = 230,400,000` versus `46,080,000` available PCM bytes (unlike Dep 1, where both equal `46,080,000`). Passing `header_ok` therefore reflects only the narrow chunk-walking PCM gate in [plan.md](plan.md); consumers should read raw 24-bit little-endian PCM directly from byte `512` rather than rewriting archive headers or calling `wave.open()`.
2. **RTSYS `conf:460` binary header fields (clock offset and `-15 dB` scale factor):** Every WAV file embeds a 460-byte `conf` chunk (`data_offset = 512`) carrying the recorder ID (`EA-SDALP_2304018` in Dep 1, `EA-SDALP_2304022` in Dep 2), sample rate (`256,000 Hz` float32 at payload offset 20), hydrophone sensitivity (`-183.0` in Dep 1 vs `-183.41` in Dep 2 at offset 24), an internal Unix timestamp at offset 8, and a float32 scale factor at offset 40:
   - **Internal RTC vs archive `Last-Modified`:** In Dep 1, the embedded Unix timestamp equals the filename verbatim (`2025-01-22T15:36:03Z` for `channelA_2025-01-22_15-36-03.wav`), consistent with `UTC+00:00` in ERDDAP. In Dep 2, the embedded Unix timestamp also matches the filename (`2026-01-13T08:30:03Z` for `channelA_2026-01-13_08-30-03.wav`), confirming the recorder RTC was set to fixed `UTC+01:00` (`+3,600 s` ahead of UTC). HTTP `Last-Modified` on `datafiles.plocan.eu` sits `-3,601 s` behind the filename in **both** deployments, pointing to a server/filesystem timezone artifact during archiving rather than a UTC+01:00 clock in Dep 1.
   - **`-15 dB` scale factor at offset 40 (inferred field meaning):** Payload offset 40 reads `1.0` (`0 dB`) in Dep 1 versus `0.17783` (`10^(-15/20) = -15.0 dB`) in Dep 2, closely matching the ~14.7 dB lower quiet broadband RMS in Dep 2 (`-77.3 dBFS` vs `-62.6 dBFS`). While we do not have the manufacturer's proprietary binary `conf` specification to confirm the exact register name, anyone computing calibrated SPLs across both ESTOC deployments must verify this 15 dB scaling difference. Note also that uniform linear gain scaling affects signal and ambient noise identically and by itself does not change SNR unless electronic/ADC self-noise dominates.
3. **Persistent narrowband electronic tones inside `20-80 kHz`:** Every Dep 1 file (`12/12`) contains a sharp narrowband line at **`27.375-27.500 kHz`** (`+17.6` to `+21.8 dB` prominence above flanking bins). Dep 2 shows a corresponding line at **`33.1875 kHz`** in Apr-May 2025 (`+12.6` to `+16.1 dB`) shifting to **`24.4375-25.000 kHz`** from Jul 2025 through Mar 2026 (`+8.2` to `+19.1 dB`). Both sit above the `2-16 kHz` sperm whale band, but future `20-80 kHz` odontocete detectors should notch or mask them.
4. **Mid-deployment state transition in Deployment 2 (May to June 2025) and elevated `OTHER_TRANSIENT` counts:** In Dep 2, Apr-May 2025 (`#16`, `#17`) show DC offset `-606` to `-632 ppm`, broadband RMS `-47.56 dBFS`, and only `8` `OTHER_TRANSIENT`s/min (`9` and `8` total peaks). Beginning on or before `2025-06-09` (`#18`, the same day whose directory listing had `19` off-grid split files out of `66` WAVs), DC offset stepped permanently to **`-1,725` to `-1,823 ppm`**, `2025-06-09` reached `-38.346 dBFS` RMS (`-6.994 dBFS` peak) with `1,279` predominantly low-frequency (`1.0-3.0 kHz`) `OTHER_TRANSIENT`s, and the 9 post-June files (`#19-#24`, `#13-#15`) carried **`148-1,319` `OTHER_TRANSIENT`s per minute** (note `#19` had `1,321` total peaks = `1,319` `OTHER_TRANSIENT` + `2` `SW_CLICK`) with post-June median `HF` / `VHF` noise floors of **`-138.21` / `-133.46 dBFS/Hz`** (all-12 Dep 2 medians: `-138.08` / `-133.39 dBFS/Hz`; all-12 Dep 1 medians: `-145.76` / `-144.60 dBFS/Hz`). The physical cause of the May-June shift (e.g., mooring-hardware rattle, flow noise, or sensor-state change) is not established from single-channel audio alone, and our prespecified `sw_over_lf_db >= +3.0 dB` and `2-18 kHz` peak-frequency gates rejected these low-frequency transients.
5. **Reproducible `-10 dB` spectral-bandwidth audit of classified `HF_CLICK` events (`#2`, `#4`, `#20`) and `55 kHz` bursts (`#1`, `#4`):** For each classified `HF_CLICK`, compute the exact `1,024`-sample (`4.0 ms`, `df = 0.25 kHz`) Hann-windowed one-sided PSD `S[m]` over `1.0-120.0 kHz` (`m = 4..480`) and define `-10 dB` bandwidth as `0.25 kHz` times the count of bins in `4..480` with `S[m] >= 0.1 * max_{m in 4..480} S[m]`:
   - **`#2` (`2024-02-26T21:00:03Z`, Dep 1, `343` `HF_CLICK`s):** Peak frequency range `24.75-99.25 kHz`, median **`41.75 kHz`**; `-10 dB` bandwidth range `12.50-88.00 kHz`, median **`44.25 kHz`** (`0/343` at `0.75 kHz`), consistent with wideband odontocete echolocation clicks (species not determined from single-channel click spectra alone).
   - **`#4` (`2024-04-07T18:12:03Z`, Dep 1, `2` `HF_CLICK`s):** Two clicks at **`56.2789 s`** (frame start `56.278 s`, `-10 dB` bandwidth **`20.50 kHz`**) and **`56.3049 s`** (frame start `56.304 s`, `-10 dB` bandwidth **`19.75 kHz`**), both peaking at **`24.25 kHz`**.
   - **`#20` (`2025-08-21T09:00:03Z`, Dep 2, `294` `HF_CLICK`s):** Peak frequency range **`69.25-70.25 kHz`**, median **`69.75 kHz`** (`287/294` in `69.5-70.0 kHz`); `-10 dB` bandwidth range `0.50-1.50 kHz`, median **`0.75 kHz`** (`213/294` at exact `0.75 kHz`), consistent with narrowband `~70 kHz` acoustic instrumentation rather than wideband odontocete clicks. The observed `24.86 ms` median inter-detection interval is partly shaped by the prespecified `<= 20.0 ms` (`+/- 10` frame) refractory exclusion and does not by itself establish an intrinsic ~25 ms instrument ping period.
   - **`#1` (`2025-01-22`) and `#4` (`2024-04-07`, Dep 1):** Post-hoc peak inspection also shows narrowband **`55.0 kHz`** bursts recurring every **`~10.10 s`** (`20.2, 30.3, 40.4, 50.5 s`), explaining their elevated `r_1hz = 0.74-0.82` values (`p_rayleigh = 1.4e-4 .. 6.6e-4`).

## Limits and recommendation

- **What this pilot establishes:** EMSO-ERIC / PLOCAN ESTOC provides unclipped, zero-dropout `256 kHz / 24-bit` PCM data under `CC-BY-4.0`, and Deployment 1 (`90 m`, `SN2304018`) shows an exceptionally stable year-round broadband RMS (`-62.650 dBFS` median, `1.471 dB` annual spread) and records wideband high-frequency clicks consistent with odontocetes (`2024-02-26`). However, (a) every sampled WAV carries a non-standard `RIFF ChunkSize = 8` header defect that breaks Python's stdlib `wave` module; (b) our prespecified sperm whale train detector found `0/24` blind dates (one-sided 95% binomial upper bound `11.73%`, two-sided `14.25%` under independent-trial assumptions); (c) Deployment 2 (`150 m`, `SN2304022`) exhibits frequent off-grid split files (`9/12` days), a `-15 dB` scale change in `conf:460`, a May-June 2025 DC/noise/transient regime shift, and narrowband `~70 kHz` pings; and (d) single-channel recordings cannot provide 3D localization.
- **Detection-geometry caveat (frame-phase sensitivity):** Because the prespecified continuous scan uses non-overlapping `2.0 ms` Hann windows (`h[0] = 0`), pulse detection is sensitive to alignment with `2.0 ms` frame boundaries: even a synthetic three-pulse sperm whale click train can drop sharply in per-click detection if its pulse centers align precisely with frame boundaries. Consequently, `0/24` reflects the detection yield of the frozen prespecified detector and does not rule out faint, distant, or frame-boundary-aligned sperm whale clicks inside these 24 minutes.
- **Practical recommendation:** Keep ESTOC logged as a clean-PCM, container-quirky, low-yield `CC-BY-4.0` single-channel archive (`LOW_YIELD_ARCHIVE`). Do not bulk-download the nominal ~6.01 TB archive unscreened unless future PLOCAN/EMSO spectral summaries (LTSA / hourly band levels) or external Canary Islands sightings identify specific high-occupancy dates to target (preferring Deployment 1 at `90 m` with a custom raw-PCM reader starting at byte `512` and overlapping analysis frames).

## Reproduction and independent verification

Keep the 24 cached `46,080,512`-byte WAV slices strictly outside Git in a local directory pointed to by `WHALES_DATA_DIR`, matching the exact URLs, byte ranges (`0-46080511`), and SHA-256 digests in [manifest.csv](manifest.csv). All commands use pure CPython 3.11+ standard library only (including a fallback for `math.sumprod` on Python 3.11 and explicit `RuntimeError` checks rather than `assert`, so verification works identically under `python3 -O`):

```sh
# 1. Synthetic self-tests (no external audio required; also verified under -O)
python3 -I -B experiments/estoc-canary-intake/analyze.py --self-test
python3 -I -B experiments/estoc-canary-intake/recount.py --self-test

# 2. Full 24-file verification without modifying summary.txt (exact byte-for-byte check)
WHALES_DATA_DIR=/path/to/estoc-cache python3 -I -B experiments/estoc-canary-intake/analyze.py --no-write

# 3. Independent streaming recount (zero shared imports with analyze.py, 100% of 129 lines checked)
WHALES_DATA_DIR=/path/to/estoc-cache python3 -I -B experiments/estoc-canary-intake/recount.py
```

Observed verification outcomes:
- `analyze.py --self-test` (normal and `python3 -O`): `SELF-TEST PASS` (header/24-bit unpack, strict `n=9` vs `n=10` `CLOCK_LOCKED_TICK` boundary, synthetic 90 m SW IPI `4.20 ms` + physical `105 ms` echo pass, forbidden `165 ms` echo bound violation, 40 kHz HF separation, and 1.000 s clock-tick rejection).
- `recount.py --self-test` (normal and `python3 -O`): `RECOUNT SELF-TEST PASS` (AST check for zero `analyze` imports, strict `n=9` vs `n=10` clock boundary, `NaN`/`inf`/integer guards in `compare_line`, DIF FFT exact vs direct DFT, synthetic 150 m streaming WAV `2.85 ms` IPI + `175 ms` echo pass, and 15-ms dropout gate).
- `analyze.py --no-write`: `NO-WRITE CHECK PASS: exact byte-for-byte match with summary.txt (129 lines), verdict=LOW_YIELD_ARCHIVE` (with full pre-pass SHA-256 + `plan.md` row check before reading WAV #1).
- `recount.py`: `RECOUNT PASS: verified 129/129 lines (100.0%, 0 skipped, 0 mismatches; exact_string_matches=129/129, max_float_diff=0.000000)` (with full pre-pass SHA-256 + `plan.md` row check before opening WAV #1).
