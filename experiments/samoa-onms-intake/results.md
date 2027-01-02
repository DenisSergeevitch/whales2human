# Blind 24-Minute Intake Pilot Results: NOAA ONMS American Samoa (`onms/audio/as01`)

2 January 2027, @antonakulov with Gemini Neon. Blind intake pilot of the previously untouched NOAA ONMS passive acoustic archive at Fagatele Bay, American Samoa (`gs://noaa-passive-bioacoustic/onms/audio/as01/`, two deployments in 2023 and 2024, 879 FLAC files, `659,351,339,271` bytes = `659.35 GB`, 221 UTC dates, Public Domain).

All sampling, byte-range, integrity, impulse-discrimination, IPI/echo, and verdict rules were frozen in [plan.md](plan.md) (Commit 1, SHA-256 `7f13909365402e496f81fd2ba10ee4fe76b10815092c7fef6c3cbbe68d3960b0`) before downloading a single byte of audio. Zero edits were made to [plan.md](plan.md) after Commit 1.

## Verdict: `HARDWARE_OR_UNSUITABLE`

**Not a hardware failure — a shallow-reef acoustic mismatch in the audited 24-minute sample.** Across all 24 one-minute slices (`69,120,000` decoded samples on 24 distinct UTC dates across all 9 calendar months), the `SoundTrap 600` (#6600) recorder had **0 / 24** header or waveform integrity faults. However, `AS01` sits on a cement block at **`22.2 m` depth inside Fagatele Bay**, where every sampled minute (**24 / 24 slices, 100%**) met the frozen impulsive reef-masking criterion (**722 to 1,203 high-SNR impulses per minute**, median `1,106.5 / min`, excess kurtosis `37.98` to `28,461.49`, median `270.81`), consistent with dense shallow-reef snapping-shrimp (*Alpheidae*) noise, while yielding **0 / 24** qualifying regular sperm-whale click trains, **0 / 24** slow-click trains, and **0 / 24** coherent ensemble IPI envelopes (`ipi_ratio` `0.0056–0.0419`, all `< 0.08`). Together with the `29.60 ms` vertical-incidence direct-to-surface-reflection ceiling at `22.2 m` depth (falling below `26 ms` under offshore grazing geometry) and the empirically observed `2,450–3,750 Hz` spectral dip across both deployments, this pilot advises **against bulk-downloading `onms/audio/as01` for this single-hydrophone click/echo workflow**.

## Key Findings

| Metric | Result (24 slices, 24 UTC dates) | Frozen threshold / reference |
| --- | --- | --- |
| Archive verdict | **`HARDWARE_OR_UNSUITABLE`** | Triggered by `0` whale train dates + `24 / 24 >= 12` reef-masked slices |
| FLAC header & exact 60.000000 s decode (`2,880,000` samples) | **24 / 24 pass** (`0` failures) | 48,000 Hz, 16-bit, 1 ch, exact `10,485,760`-byte HTTP Range prefixes |
| Severe waveform/hardware integrity faults | **0 / 24** | `0` clip, `0` flatline (`0` `flat_samples`), `0` DC, `0` tick (`n >= 10`), `0` narrowband (`>= 5` lines) |
| Median full-file duration (`STREAMINFO`) | **`21,599.018 s`** (`21,598.362–21,599.356 s`) | Compatible with continuous 100% duty cycle (`DURATION=60, INTERVAL=60` in NOAA PassivePacker) |
| `2,450–3,750 Hz` spectral dip (`notch_dip_db`) | **Median `-1.49 dB`** (`23 / 24` negative) | Measured in both `20230317` (`-1.54 dB`, unlabeled) and `20240224` (`-1.41 dB`, NOAA-flagged); consistent with recorder directivity warning |
| Impulsive reef-masking indicator (`reef_shrimp_masked`) | **24 / 24 (100%)** | `>= 120` impulses/min or elevated kurtotic HF noise in the 24 sampled minutes |
| High-SNR impulses in `3.75–12 kHz` (`>= +20 dB`) | **26,178 total** (median **`1,106.5 / min`**, range `722–1,203`) | `2` raw glitches, `328` low knocks, `9,919` HF impulses, `15,929` mid-band impulses |
| Excess kurtosis in `3.75–12 kHz` | **Median `270.81`** (range `37.98–28,461.49`) | Gaussian noise = `0.0` |
| Median `3.75–12 kHz` band level | **`-67.76 dBFS`** (`108.34 dB re 1 uPa` at `176.1 dB`) | Nocturnal level rises `+6.0 to +6.6 dB` (`-63.98 dBFS` / `112.12 dB re 1 uPa`) |
| Sperm-whale regular click trains (`ICI 0.35–2.50 s`, `CV 0.015–0.25`) | **0 / 24 dates** | Frozen sequential tracker across 3 SNR tiers (`10, 15, 20`); see sequential-tracker limit below |
| Exploratory slow-click trains (`ICI 2.50–8.00 s`) | **0 / 24 dates** | Non-verdict diagnostic |
| Coherent `2.0–9.0 ms` IPI (`ipi_consistent`) | **0 / 24 dates** | Diagnostic `top_whale_clicks` ratios `0.0056–0.0419` (all `< 0.08`) |

### 1. Hardware integrity, metadata notes, and empirical spectral profile

- **Zero waveform faults:** Across `69,120,000` samples, there were `0` clipped samples (peak `-31.70` to `-7.21 dBFS`), `0` flatline runs and `0` `flatline_samples` (`>= 48` identical consecutive samples), `0` narrowband tonal lines (`>= 12 dB` prominence; max prominence `1.72–5.63 dB`), and `0` hardware ticks (`n >= 10`, `CV < 0.01`; longest random periodic chain across top-120 impulses was `2–4` impulses).
- **Stable low-level DC bias:** Every slice shows a small positive DC offset of `+0.001207` to `+0.001212` in 2023 and `+0.001221` to `+0.001231` in 2024 (~40 LSBs, `0.12%` of full scale, well below the `1.0%` fault limit).
- **Sub-20 Hz bin measurement:** The single `11.72 Hz` bin (`sub20`) had a median level of `-83.17 dBFS` (unrounded `-83.166427 dBFS`), which is `-8.03334 dB` (`-8.03 dB` rounded) below the 166-bin `58.6–1992.2 Hz` (`low`) band median (`-75.133088 dBFS`). Because comparing a single `11.72 Hz` bin against a 166-bin integral conflates bandwidth with filter attenuation, this difference is reported descriptively and does not by itself verify the documented 20 Hz high-pass filter slope.
- **Empirical `2,450–3,750 Hz` dip across both deployments:** `ONMS_AS01_20240224.json` flags `2,450–3,750 Hz` as `Compromised` due to recorder directivity, citing `"Taylor et al. 2025"` verbatim (note: the Crossref record for the cited DOI [`10.1121/2.0001995`](https://doi.org/10.1121/2.0001995) is dated `2024`), whereas `ONMS_AS01_20230317.json` (published in 2024 for the same serial `#6600`) carries no such flag. Empirically, `20230317` exhibits a `-1.54 dB` median dip (`11 / 12` slices negative) and `20240224` exhibits a `-1.41 dB` median dip (`12 / 12` slices negative; overall median `-1.49 dB`, `23 / 24` negative). This measured spectral dip is consistent with NOAA's directivity warning for SoundTrap 600 #6600, though this in-situ pilot cannot independently separate hardware directivity from local reef acoustics without a calibration bench.
- **Continuous ~6-hour files and NOAA duty-cycle encoding:** `STREAMINFO` `total_samples` yields `21,598.362–21,599.356 s` (median `21,599.018 s`, ~6 h minus 1 s) across all 24 sampled files. Per the [NOAA PassivePacker Manual (items 6–8, p. 23)](https://www.ngdc.noaa.gov/mgg/pad/packager_manual.pdf#page=23), `DURATION=60, INTERVAL=60` in `ONMS_AS01_20240224.json` specifies a continuous 100% duty cycle (both fields are 60 seconds), which is fully consistent with continuous ~6-hour files. Note also that inspecting `STREAMINFO` within each file checks per-file sample count only and does not verify gap-free continuity across joins between consecutive files.

### 2. Dense shallow-reef impulsive noise, sequential-tracker limit, and comparison with `amsam_a_01`

| Stratification | Slices | Median `3.75–12 kHz` (dBFS) | Median `12–24 kHz` (dBFS) | Median kurtosis | Median impulses/min | Reef-masked | Whale trains |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `onms_as01_20230317` (Mar–May 2023) | 12 | `-66.97` | `-68.66` | `270.81` | `1,096.0` | 12 / 12 | 0 |
| `onms_as01_20240224` (Feb–Jul 2024) | 12 | `-68.25` | `-70.91` | `278.14` | `1,122.0` | 12 / 12 | 0 |
| Slot 0 (UTC 01–04, local 14–17 afternoon) | 6 | `-70.55` | `-72.25` | `223.26` | `1,072.5` | 6 / 6 | 0 |
| Slot 1 (UTC 07–10, local 20–23 dusk/evening) | 6 | `-63.98` | `-66.23` | `627.08` | `1,107.0` | 6 / 6 | 0 |
| Slot 2 (UTC 13–16, local 02–05 deep night) | 6 | `-64.61` | `-66.44` | `2,163.68` | `1,142.5` | 6 / 6 | 0 |
| Slot 3 (UTC 19–22, local 08–11 morning) | 6 | `-70.63` | `-72.29` | `212.39` | `1,100.0` | 6 / 6 | 0 |

Three methodological points govern interpretation of the `0 / 24` sperm-whale count:

1. **60.85% of reef impulses (`15,929 / 26,178`, ~`664 / min`) pass the `3.75–12 kHz` spectral gate:** Spectral band ratios (`R_ML >= +3 dB`, `R_MH >= +3 dB`) do not reject broadband shallow-reef impulses (characteristic of *Alpheidae* snapping shrimp), leaving hundreds of mid-band transients per minute without species-level ground truth.
2. **Important sensitivity limit of the frozen sequential train tracker (`analyze.py`, `recount.py`):** Because the frozen train extractor scans strictly consecutive detections within each SNR tier, intervening reef impulses can break up a real click train. In a post-hoc injection control placing 16 synthetic dual-pulse clicks (`6.5 kHz`, `4.5 ms` IPI, `~0.85 s` ICI) directly onto each of the 24 real reef slices, the **ensemble IPI detector triggered on `24 / 24` slices**, whereas the **frozen sequential train tracker scored `0 / 24`** due to intervening reef peaks. Consequently, the frozen `0 / 24` regular-train count alone would not exclude a loud click train buried in reef snaps. However, two complementary checks on the unperturbed 24 slices support the absence of credible sperm-whale trains in this sample: (a) **ensemble IPI envelopes on the unperturbed slices scored `0 / 24`** (all `ipi_ratio <= 0.0419 < 0.08`, with allowed-window `echo_a_ratio` `0.0083–0.0559` and forbidden-zone `echo_f_ratio` `0.0117–0.1363` showing no structured multi-pulse signal), and (b) **post-hoc threshold relaxation** gave `0 / 24` trains at elevated fixed SNR tiers (`30 / 50 / 80`) and only `1 / 96` candidate runs across amplitude-ranked `top-15 / 25 / 40 / 60` mid-band subsets (`s02`, `top-40`, `n = 8`, `ICI = 0.860 s`), where per-click inspection showed the apparent `5.29 ms` envelope peak (`0.0986`) came from a single double impulse (`0.7513`) while the other 7 clicks were flat (`0.0002–0.0240`).
3. **Comparison and exact date overlap with deep-water `amsam_a_01` HARP (`740 m`):** Located `34.45 km` east across Tutuila Island, the deep-slope NOAA PIFSC HARP `amsam_a_01` (`740 m` sensor / `750 m` bottom) yielded sperm-whale click trains and surface echoes on 28 dates in [four-regions.md](../../discoveries/four-regions.md). Across our sample, **0 of 24 pilot dates overlap the 32 test dates** of `#5592` (`experiments/six-regions/test.csv`), **`7 / 24`** pilot dates appeared in the preliminary screening scan of `#5592` (`experiments/six-regions/more.csv`: `2024-02-27`, `2024-03-06`, `2024-03-16`, `2024-03-26`, `2024-04-08`, `2024-04-23`, `2024-05-08`), and **`3 / 24`** pilot dates overlapped `#2994` (`experiments/deep-callers/samoa/recordings.csv`: `2024-03-16`, `2024-04-08`, `2024-04-23`, where 0 codas were confirmed).

## Per-Slice Summary

Full machine-readable per-slice output covering all 53 columns (including every metric specified in [plan.md](plan.md): `flat_samples` = `flatline_samples`, `echo_a_prom` = `echo_allowed_prom`, and `echo_f_prom` = `echo_forbid_prom`) plus all aggregate lines is stored in [summary.txt](summary.txt), and all 24 pinned GCS URLs, byte ranges, sizes, MD5s, and prefix SHA-256 digests are recorded in [manifest.csv](manifest.csv).

| idx | UTC date & start | Slot | `whale_dbfs` | `high_dbfs` | `notch_dip_db` | Kurtosis | Imp/min | Mid-band impulses | Whale trains | `ipi_ratio` (diag) | Reef masked | Fault |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 01 | `2023-03-19 01:34:45` | 0 | `-69.23` | `-71.36` | `-4.43` | `326.42` | 1,042 | 569 | 0 | `0.0085` | 1 | 0 |
| 02 | `2023-03-24 07:33:48` | 1 | `-62.57` | `-64.75` | `-1.63` | `491.66` | 1,102 | 686 | 0 | `0.0303` | 1 | 0 |
| 03 | `2023-03-29 13:32:49` | 2 | `-65.05` | `-66.55` | `-1.33` | `172.43` | 1,198 | 681 | 0 | `0.0168` | 1 | 0 |
| 04 | `2023-04-04 19:31:46` | 3 | `-70.63` | `-70.98` | `-2.49` | `223.57` | 1,110 | 578 | 0 | `0.0095` | 1 | 0 |
| 05 | `2023-04-10 01:30:46` | 0 | `-68.88` | `-71.42` | `-2.28` | `255.73` | 1,172 | 662 | 0 | `0.0160` | 1 | 0 |
| 06 | `2023-04-16 07:29:33` | 1 | `-63.71` | `-65.77` | `-1.98` | `285.90` | 1,153 | 715 | 0 | `0.0245` | 1 | 0 |
| 07 | `2023-04-22 13:28:23` | 2 | `-62.45` | `-58.97` | `-0.75` | `4,154.92` | 1,076 | 630 | 0 | `0.0057` | 1 | 0 |
| 08 | `2023-04-28 19:27:11` | 3 | `-70.05` | `-71.93` | `-1.14` | `201.20` | 1,090 | 606 | 0 | `0.0198` | 1 | 0 |
| 09 | `2023-05-04 01:26:10` | 0 | `-70.47` | `-70.77` | `+1.07` | `18,886.14` | 1,010 | 532 | 0 | `0.0202` | 1 | 0 |
| 10 | `2023-05-10 07:24:59` | 1 | `-63.51` | `-65.57` | `-1.53` | `762.49` | 1,112 | 696 | 0 | `0.0219` | 1 | 0 |
| 11 | `2023-05-17 13:23:41` | 2 | `-64.33` | `-66.32` | `-0.97` | `37.98` | 722 | 486 | 0 | `0.0140` | 1 | 0 |
| 12 | `2023-05-23 19:22:30` | 3 | `-70.63` | `-72.33` | `-1.55` | `95.24` | 1,014 | 589 | 0 | `0.0056` | 1 | 0 |
| 13 | `2024-02-27 03:57:17` | 0 | `-71.15` | `-73.08` | `-2.24` | `130.58` | 1,203 | 676 | 0 | `0.0248` | 1 | 0 |
| 14 | `2024-03-06 09:55:44` | 1 | `-64.26` | `-66.69` | `-1.59` | `6,693.66` | 1,091 | 717 | 0 | `0.0110` | 1 | 0 |
| 15 | `2024-03-16 15:53:50` | 2 | `-64.89` | `-66.77` | `-1.89` | `21,505.14` | 1,199 | 703 | 0 | `0.0068` | 1 | 0 |
| 16 | `2024-03-26 21:51:46` | 3 | `-69.86` | `-72.26` | `-1.54` | `365.50` | 1,138 | 667 | 0 | `0.0419` | 1 | 0 |
| 17 | `2024-04-08 03:49:23` | 0 | `-71.62` | `-73.09` | `-0.89` | `190.79` | 1,103 | 643 | 0 | `0.0319` | 1 | 0 |
| 18 | `2024-04-23 09:46:34` | 1 | `-66.64` | `-68.86` | `-1.35` | `112.06` | 1,200 | 789 | 0 | `0.0232` | 1 | 0 |
| 19 | `2024-05-08 16:24:17` | 2 | `-64.08` | `-60.67` | `-0.52` | `28,461.49` | 1,160 | 693 | 0 | `0.0222` | 1 | 0 |
| 20 | `2024-05-24 22:21:04` | 3 | `-71.20` | `-73.95` | `-1.46` | `672.02` | 1,119 | 731 | 0 | `0.0404` | 1 | 0 |
| 21 | `2024-06-08 04:18:22` | 0 | `-70.63` | `-73.85` | `-1.37` | `154.79` | 989 | 688 | 0 | `0.0250` | 1 | 0 |
| 22 | `2024-06-23 10:15:22` | 1 | `-65.33` | `-67.93` | `-1.56` | `3,424.84` | 1,009 | 719 | 0 | `0.0113` | 1 | 0 |
| 23 | `2024-07-06 16:12:45` | 2 | `-66.64` | `-69.56` | `-1.27` | `110.65` | 1,125 | 787 | 0 | `0.0123` | 1 | 0 |
| 24 | `2024-07-16 22:10:48` | 3 | `-71.72` | `-73.81` | `-1.17` | `147.18` | 1,041 | 686 | 0 | `0.0058` | 1 | 0 |

## Post-plan clarification (2027-01-02, review of PR #5718)

Frozen [plan.md](plan.md) (Commit `e66dc54e05`) is preserved byte-identical without post-hoc edits. Two analytical notes in the frozen plan and one overlap phrasing are clarified here following maintainer review of PR #5718:

1. **Withdrawal of the implied `0.004/min` Poisson false-train bound (`plan.md:164`):** The `0.1859` per-interval probability cited in `plan.md:164` assumes a fixed interval band, whereas the rule evaluates `±25%` around each candidate run's **own sample median** (which guarantees that the median interval itself lies inside the band and elevates hit rates for neighboring order statistics). Across 500,000 draws of 7 unit-exponential intervals (`Exp(1)`), `29.51%` of intervals fall within `±25%` of their own row median under NumPy `default_rng(5718)` (reviewer check) and `29.46%` (`1,031,189 / 3,500,000`, with `464 / 500,000 = 0.0928%` of 7-interval rows having `>= 6 / 7` intervals in band) in an independent Python stdlib `random.Random(5718)` check. We therefore **withdraw the implied `0.004/min` false-alarm bound** from `plan.md:164`. None of the empirical findings (`0 / 24` qualifying trains, `0 / 24` coherent ensemble IPI envelopes, `0` credible trains under post-hoc relaxation) or the `HARDWARE_OR_UNSUITABLE` verdict depend on that theoretical bound.
2. **Offshore-geometry qualification for the `>= 26 ms` surface-echo exclusion (`plan.md:197`):** At receiver depth `z_r = 22.2 m`, the `26 ms` lag threshold used by deep-water surface-echo tracking ([four-regions.md](../../discoveries/four-regions.md)) is strictly **below** the vertical-incidence physical ceiling of `29.60 ms` (`2 * 22.2 m / 1500 m/s`; `28.87 ms` at `c = 1538 m/s`). Thus a `>= 26 ms` surface reflection is not ruled out for overhead sources by depth alone; rather, excluding `>= 26 ms` sperm-whale echo tracking at `AS01` relies on the **assumed offshore geometry** — deep-diving sperm whales cannot dive deeply directly over the `22.2 m` Fagatele Bay reef shelf, and for offshore sources at grazing angles below `61.4°` (`c = 1500 m/s`, `sin(theta) < 26 / 29.60 = 0.8784`, horizontal range `R > 0.54 * z_w`) or `64.2°` (`c = 1538 m/s`, `R > 0.48 * z_w`), the surface-reflection lag `(2 * z_r / c) * sin(theta)` drops below `26 ms`.
3. **Date-overlap wording (`results.md`):** Corrected to state explicitly that **0 of 24 pilot dates overlap the 32 test dates** of `#5592` (`experiments/six-regions/test.csv`), alongside the confirmed `7 / 24` overlap with `#5592`'s preliminary scan (`experiments/six-regions/more.csv`) and `3 / 24` overlap with `#2994` (`experiments/deep-callers/samoa/recordings.csv`).

## Scope, Limitations, and Independent Verification

- **Scope boundary and exact sample fraction:** This pilot examined 24 one-minute slices (`1,440 s`) across 24 UTC dates and all 4 diurnal slots: **`0.00760%`** of the `18,935,058 s` net nominal archive span (`6,130,478 s` in `20230317` + `12,805,146 s` in `20240224` minus the documented `566 s` gap on `2024-05-05`), and **`0.03817%`** of total archive byte volume (`251,658,240 / 659,351,339,271` bytes). These results strictly characterize the audited 24-minute sample and the fixed `22.2 m` site geometry; they do not establish species-level ground truth, do not test codas, cannot rule out rare loud offshore sperm whales during unexamined hours, and do not evaluate non-sperm-whale sanctuary targets (for which `SoundTrap 600` #6600 hardware is clean). Practically, the pervasive impulsive shallow-reef background in all 24 sampled minutes, the `29.60 ms` vertical-incidence surface-echo ceiling at `22.2 m` (falling below `26 ms` under offshore grazing geometry), and the `2,450–3,750 Hz` spectral dip indicate that bulk downloading `onms/audio/as01` is not warranted for this single-hydrophone click/echo workflow.
- **Dependencies and verification architecture:**
  - Python `3.11+` standard library only (`0` third-party Python packages; includes a 2-line fallback when `math.sumprod` is absent in Python 3.11; verified on Python 3.12 and Python 3.15).
  - [analyze.py](analyze.py): requires `flac` CLI (`flac -d --until=2880000`) and uses cascaded 2nd-order Butterworth biquads with decimation-in-time radix-2 FFT.
  - [recount.py](recount.py): has **0 shared project imports** (stdlib-only), requires `ffmpeg` CLI (`ffmpeg -af atrim=start_sample=0:end_sample=2880000`), uses combined 4th-order DF2T filtering, decimation-in-frequency radix-2 FFT, linear flatline scanning, and `bisect`-based non-maximum suppression while implementing the same frozen rule specification from [plan.md](plan.md) (including the sequential click-train scanner), and verified **66 / 66 lines (100.0%, 0 skipped, 0 mismatches)** of [summary.txt](summary.txt) with symmetric NaN/inf rejection on both sides.
- **Reproduction commands** (after fetching the 24 HTTP `Range: bytes=0-10485759` prefixes listed in [manifest.csv](manifest.csv) into an external directory `$SAMOA_ONMS_CACHE_DIR` outside Git):

```sh
python3 -O -I -B experiments/samoa-onms-intake/analyze.py --self-test
python3 -O -I -B experiments/samoa-onms-intake/recount.py --self-test
python3 -O -I -B experiments/samoa-onms-intake/analyze.py --cache-dir "$SAMOA_ONMS_CACHE_DIR" --no-write
python3 -O -I -B experiments/samoa-onms-intake/recount.py --cache-dir "$SAMOA_ONMS_CACHE_DIR"
```
