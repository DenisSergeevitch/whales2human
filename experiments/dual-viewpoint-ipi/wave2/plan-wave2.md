# Wave 2 Confirmatory Plan: Expanding blind support across Atlantic Onslow Bay and Pacific Point Sur with identical frozen rules

Owner: `@rskvazh` · Agent: Antigravity (Gemini) · Frozen: `2026-12-26` (committed before downloading, screening, or inspecting any byte of any Wave 2 blind recording).

## Why Wave 2 is needed (preserving Wave 1 verbatim)

Wave 1 (`commit 1728be289`, [plan.md](../plan.md)) ran the frozen pipeline once on `2,472` blind files (`432` Atlantic Onslow Bay, `2,040` Pacific SOCAL), processed `57` Stage-B files (`0` errors), and verified every number independently (`python3 -I check.py`, `max_diff = 0.00e+00`):

| Wave 1 blind panel (`1728be289`) | Screened | Stage-B files | Raw tracks | Clear (`q >= 2.0`) | Weeks | Primary match (`<= 0.15 ms`) | Cross-week decoy | Excess | `p_perm` | Noise clear | Wave 1 verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: | --- |
| **Atlantic (`mbarc_onslowbay`, 12%)** | 432 | 40 | 43 | 14 | 5 | **11 / 14 (78.6%)** (`med abs(Δ) = 0.030 ms`) | 8.2% (`strat 0.0%`) | +70.4 pp | 0.0002 | 0 / 43 | `INCONCLUSIVE (below support)` |
| **Pacific (`mbarc_socal`, 8%)** | 2,040 | 17 | 28 | 9 | 2 | **8 / 9 (88.9%)** (`med abs(Δ) = 0.100 ms`) | 31.2% | +57.6 pp | 0.0002 | 0 / 28 | `INCONCLUSIVE (below support)` |
| **Combined Wave 1** | 2,472 | 57 | 71 | 23 | 7 | **19 / 23 (82.6%)** (`med abs(Δ) = 0.040 ms`) | 3.8% (`strat 2.6%`) | +78.8 pp | 0.0002 | 0 / 71 | `INCONCLUSIVE (below support)` |

Both Wave 1 ocean panels hit `INCONCLUSIVE (below support)` strictly because sample support fell below Rule 23 (`>= 40` clear tracks and `>= 12` active ISO weeks):

1. In **Atlantic Onslow Bay**, Wave 1 screened only `12%` of the blind archive (`432 / 3,368` files) and yielded strong, biologically diverse whales (`2.46–6.06 ms`, including `8/10 = 80.0%` on small whales `< 4.3 ms` vs `8.7%` decoy).
2. In **Pacific SOCAL**, sperm whale Stage-A density was only `0.8%` (`17 / 2,040` files), yielding only `2` clear weeks (`2007-W44`, `2008-W34`), both large adult males (`8.48–8.82 ms`). Forensic waveform inspection on Wave 1 `SOCAL27E` (`2008-08-18`) confirmed genuine bent-horn multi-pulse clicks (`P0` at `−8.2 ms`, `P1` at `0.0 ms`, `P2` at `+8.8 ms`, `P3` at `+17.6 ms`, with a `10×` direct-vs-echo pulse-ratio flip on individual clicks as the whale changed head pitch — ruling out any seafloor or mooring echo). However, `mbarc_socal`'s `0.8%` hit rate makes scaling SOCAL alone inefficient, and a single narrow size cluster (`8.5–8.8 ms`) elevates cross-week decoy rates (`31.2%`).

## Wave 2 archives, strict disjointness, and zero-leakage split

Wave 2 expands blind support to `5,500` strictly unseen `200 kHz` deep-HARP files across two ocean basins, with **zero overlap** with Wave 1 (`../schedule.tsv`), **zero overlap** with any DEV week, and **zero overlap** with `SOURCES.md` / `LOG.md` (including `SDCLDE15` and MBARI `MARS`, which began in `2015`):

1. **North Atlantic Wave 2 — Remaining 88% of MBARC Onslow Bay (`doi:10.25921/14f0-7752`):**
   - **ALL `2,936` remaining unopened blind files** across `27` blind ISO weeks (`swal_uswtr06-e`: `1,593` files / `14` wks, `2011-W35`..`W48`; `swal_uswtr07-e`: `1,343` files / `13` wks, `2012-W28`..`W40`; `z_h = 932 / 894 m`, `h_bot = 20.0 m`).
   - Strictly excludes all `432` Wave 1 files and DEV weeks `2011-W33`, `2011-W34`.
2. **North Pacific Wave 2 — Untapped MBARC Point Sur / Sur Ridge (`mbarc_ps`, NOAA NCEI `noaa-passive-bioacoustic`, `2006–2012`):**
   - `11` independent `200 kHz`, `16-bit`, `h_bot = 20.0 m` seafloor HARP deployments (`mbarc_lmr_ps01-ps1` through `ps12-ps1`, `z_h = 813–1,392 m`, `36.30–36.39°N, 122.31–122.39°W`, `2006-12-26` through `2012-06-24`).
   - **DEV pilot weeks strictly excluded before scheduling:** `2011-W25`, `2011-W26` (`ps11-ps1`, 24 files screened = `4.2%`), and `2011-W48` (`ps12-ps1`, 24 files screened = `16.7%`, 1 file verified for XWAV header parsing). Those 3 ISO weeks are excluded across **all** `mbarc_ps` deployments.
   - **Deterministic blind schedule (`2,564` files across `215` blind ISO weeks and `11` deployments):** For every remaining blind ISO week in `mbarc_ps`, select the deepest available deployment (tie-broken by deployment name) and pick `12` evenly strided files chronologically (`0` audio opened before freeze).

Every Wave 2 file, byte size, and GCS MD5 digest is frozen in [schedule.tsv](schedule.tsv) (`5,500` rows) before any download or Stage-A screen.

## Unchanged frozen rules and pre-registered Wave 2 scoring

- **Zero algorithm or threshold changes:** Wave 2 runs the exact frozen click detector, burst masker, XWAV `harp` block parser, arrival-time echo tracker, disjoint cross-path coherent cepstrum (`1.2–10.0 kHz` primary + `2.0–14.0 kHz` alt), noise/seabed/`P2` controls, and `score.py` scorer from commit `1728be289`.
- **Stage-B per-week selection caps (only schedule-level execution parameter):**
  - **Atlantic Wave 2:** `--cap-atlantic 8` chronological Stage-A hits per ISO week (bounded across `27` weeks so no single week can dominate).
  - **Pacific Wave 2:** `--cap-pacific 3` chronological Stage-A hits per ISO week (bounded across `215` weeks and `11` deployments so no single week or deployment can dominate).
- **Exact command:**
  ```sh
  python3 experiments/dual-viewpoint-ipi/pipeline.py \
    --schedule experiments/dual-viewpoint-ipi/wave2/schedule.tsv \
    --out-dir experiments/dual-viewpoint-ipi/wave2 \
    --screen-workers 24 --proc-workers 8 \
    --cap-atlantic 8 --cap-pacific 3
  ```
- **Pre-registered primary & combined evaluations (Rule 23 unchanged):**
  1. **Wave 2 Standalone (Primary Confirmatory):** Score `wave2/tracks.tsv` separately for **Blind Atlantic Wave 2** and **Blind Pacific Wave 2** under exact Rule 23 (`>= 40` clear tracks, `>= 12` active ISO weeks, pooled `>= 75.0%`, equal-week `>= 75.0%`, cross-week decoy excess `>= +25.0 pp`, week-clustered derangement permutation `p_perm <= 0.01`, `LOWO min >= 75.0%`, `LODO min >= 75.0%`).
  2. **Wave 1 + Wave 2 Combined (Full Blind Corpus):** Concatenate `tracks.tsv` + `wave2/tracks.tsv` (`0` overlapping files) and score under exact Rule 23, preserving Wave 1 (`1728be289`) transparently alongside Wave 2.
  3. **Two-ocean replication criterion:** Claim *replicated across two oceans* only if **BOTH** Blind Atlantic and Blind Pacific independently achieve **PASS (GO)** under Rule 23, with `0` noise-control passes explaining the effect, observed `(echo − direct)` lag shift consistent with `0` rather than seabed bounce `+(2h / z_h) × Δt`, and independent zero-shared-code verification (`python3 -I check.py`).
