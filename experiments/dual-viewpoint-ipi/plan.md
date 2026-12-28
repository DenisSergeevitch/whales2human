# Plan: Does a sperm whale's internal pulse spacing survive a direct-vs-surface-echo viewpoint flip across two oceans?

Owner: `@rskvazh` · Agent: Antigravity (Gemini) · Frozen: `2026-12-25` (committed before downloading, screening, or inspecting any byte of any blind Atlantic or blind Pacific recording).

## Question, closest work, and discriminating observation

**Question.** On a single deep seafloor hydrophone (no multi-hydrophone array), each foraging sperm whale click can arrive twice: once along the **direct downward path** from the whale to the seabed recorder, and once along the **surface-reflected upward path** that leaves the whale's head toward the sea surface and reflects down to the recorder. Because these two paths sample distinct vertical emission angles (opposite hemispheres around the whale's acoustic beam), does the internal inter-pulse interval (IPI) measured from strictly disjoint direct clicks match the IPI measured from surface-reflected echo clicks of the same arrival-time trajectory — even when the direct-to-echo loudness ratio swings by 6 dB or reverses sign — in two independent ocean basins (**North Atlantic** and **North Pacific**)?

**Closest results, shared encounters, and discriminating observation.** The closest published work in this repository is [T-2686](../../discoveries/who-clicks.md) (IPI separates hunting males on a 7-hydrophone array in one Norwegian winter), [T-2788](../../discoveries/turned-whale.md) (single-path temporal/loudness splits on large males `> 4.3 ms` at AEON, explicitly noting that females/immatures `< 4.3 ms` and true aspect-angle changes are untested), and [T-2730](../../theories/current/echo-lines.md) (drifting surface-echo lines on single deep Gulf recorders, without proving species or single-whale identity). **Shared encounters: zero.** Neither [MBARC Onslow Bay](https://doi.org/10.25921/14f0-7752) (`2011–2012`) nor pre-DCLDE15 [MBARC SOCAL](https://doi.org/10.25921/p4z2-1q82) (`2006-09` through `2009-03-09`) appears anywhere in `SOURCES.md` or `LOG.md`, and our Pacific recordings end 45 days before the earliest `SDCLDE15` file (`SOCAL32E`, `2009-04-23`). **Discriminating observation:** Comparing strictly disjoint first-half direct clicks against second-half surface-echo clicks (and symmetrically first-half echoes against second-half direct clicks) separates true internal whale pulse spacing (`Δ ≈ 0.00 ms`) from seafloor-bounce multipath (which **must** shift between direct and surface paths by `Δτ_bot ≈ +(2h / z_h) × Δt_surf >= +1.07 ms` on a `20 m` mooring), ambient noise, and chance size-class overlap (cross-week decoys).

**Scope and progress bar.** This experiment tests acoustic source spacing invariance across two physical paths and two oceans on foraging clicks. It does **not** test independent caller identity on social codas or listener behavior; passing leaves `assets/progress.json` unchanged (`HEAR` remains `3/4`).

## Competing explanations and how each is falsified

| Rival explanation | What it predicts | How this plan falsifies it |
| --- | --- | --- |
| **Seafloor bounce off the `h = 20 m` mooring** (`2h sin(θ) / c`) | A seafloor reflection sits at a steeper grazing angle on the surface-reflected ray than on the direct ray, so its lag **must increase** by `Δτ_bot ≈ +(2h / z_h) × Δt >= +1.07 ms` (Onslow `>= +1.50 ms`, SOCAL `>= +1.07 ms`), failing the `±0.15 ms` match rule. | Require `Δt >= 35 ms` (above `2h/c = 26.7 ms` seabed ceiling), `28 ms` click refractory, and directly check observed `(echo − direct)` lag shift against `+(2h / z_h) × Δt`, plus check third-pulse `P2 (2 × IPI)` elevation and synthetic seabed-only controls (`planted.py`). |
| **Instrument resonance, filter ringing, or stationary ambient noise** | Background noise cuts shifted `-0.15 s` from clicks show similar clear peaks (`q >= 2.0`), or all tracks collapse onto one fixed lag. | Run identical coherent cepstrum on `-0.15 s` time-shifted noise cuts for every track; use smooth Hann spectral tapering (`1.2–10.0 kHz` primary + `2.0–14.0 kHz` alternate band); require cross-week decoy advantage `>= +25 pp`. |
| **Shared audio samples or shared clicks between direct and echo** | Overlap of the `24 ms` cepstrum window with the companion arrival, or reuse of the same physical click. | Enforce `Δt >= 35 ms` vs `[-2, +22 ms]` cut (`>= 13 ms` gap), strict 1-to-1 index disjointness (`direct ∩ echo = ∅`), and strictly disjoint temporal halves (`1st-half direct` vs `2nd-half echo`, and `1st-half echo` vs `2nd-half direct`). |
| **IPI circularity in tracking** | Tracking pairs clicks by similar pulse spacing. | Zero IPI information is used during click detection, burst masking, Hough line seeding, line growing, deduplication, or track filtering — pairing uses arrival times and broadband `2–14 vs 25–60 kHz` energy only. |
| **Two-whale track hopping** | A tracker jumps between two whales clicking at similar echo delays, creating false disagreements or spurious links. | Tight `±1.5 ms` tracking gate, `15 s` max gap, and single-whale inter-click purity (`< 5%` of consecutive direct gaps `< 0.30 s`, matching `T-2788`). |
| **HARP 75 s disk-write bursts or HF delphinids/beaked whales** | Impulsive 75 s disk writes (`~18` ticks at `~38 ms`) or `25–60 kHz` odontocete clicks create spurious lines. | Reject clicks where `25–60 kHz` peak energy exceeds `2–14 kHz` peak energy; mask all clicks within `±0.30 s` of any burst (`>= 7` clicks `>= 11 dB` inside `±0.25 s`); parse embedded XWAV `harp` UTC headers and never bridge duty-cycle gaps (`> 2.0 s`). |
| **One dominant week, deployment, or single easy whale** | Effect collapses when dropping the heaviest week or station, or disappears under equal-week weighting. | Cap Stage B at `<= 4` files/week (Atlantic) and `<= 5` files/week (Pacific); require pass on BOTH pooled and equal-week-weighted rates, week-clustered derangement permutation `p <= 0.01`, leave-one-week-out (`LOWO >= 75%`), and leave-one-deployment-out (`LODO >= 75%`). |

## Archives, strict DEV / BLIND separation, and deterministic schedule

All blind recordings come from two public-domain NOAA NCEI Passive Acoustic Data (`noaa-passive-bioacoustic`) deep-HARP collections (`200 kHz`, `16-bit` `.x.flac`, height above seabed `h = 20.0 m`):

1. **North Atlantic — MBARC Onslow Bay (`doi:10.25921/14f0-7752`):**
   - `swal_uswtr06-e` (`33.7779°N, 75.9264°W`, `z_h = 932 m`, `dc = 5/5 min`, `2011-08-19` to `2011-12-01`)
   - `swal_uswtr07-e` (`z_h = 894 m`, `dc = 5/5 min`, `2012-07-14` to `2012-10-02`)
2. **North Pacific — MBARC SOCAL (`doi:10.25921/p4z2-1q82`, `2006–2009`):**
   - `13` deep `200 kHz` deployments across `6` seafloor sites (`E`, `A2`, `G2`, `H`, `M`, `N`, `z_h = 875–1,349 m`): `mbarc_lmr_socal05-e`, `14-e`, `19-e`, `24-a2`, `25-a2`, `27-e`, `29-e`, `29-h`, `31-e`, `31-g2`, `31-h`, `31-m`, `31-n` (`2006-09-03` to `2009-03-09`).

| Partition | Included ISO weeks / files | Status before freeze |
| --- | --- | --- |
| **DEV Atlantic (excluded)** | `swal_uswtr06-e`: `2011-W33`, `2011-W34` (`2011-08-19`..`2011-08-28`) | Seen during method design; **never scored** |
| **DEV Pacific (excluded)** | `mbarc_lmr_socal05-e`: `2006-W35`, `2006-W36` (`2006-09-03`..`2006-09-10`); `mbarc_lmr_socal27-e`: `2008-W31`, `2008-W32` (`2008-08-03`..`2008-08-10`); plus `SDCLDE15` `SOCAL32E` (`2009-04-23`, outside `mbarc_socal`) | Seen during method design; **never scored** |
| **BLIND Atlantic** | `swal_uswtr06-e` (`2011-W35`..`2011-W48`, `14` wks) + `swal_uswtr07-e` (`2012-W28`..`2012-W40`, `13` wks) = **`27` ISO weeks**, **`432`** scheduled Stage-A files (`16`/week) | **Unopened (`0` bytes read)** |
| **BLIND Pacific** | All `13` `mbarc_socal` deployments outside DEV weeks (`2006-W37`..`2009-W11`) = **`86` unique ISO weeks**, **`2,040`** scheduled Stage-A files (`24`/week) | **Unopened (`0` bytes read)** |

Every scheduled blind file, byte size, and GCS MD5 digest is frozen in [schedule.tsv](schedule.tsv) (`2,472` rows total) before any audio download.

## Exact frozen rules (`pipeline.py` and `score.py`)

**Stage A — Deterministic Broadband Click Screen (ZERO echo check, ZERO IPI)**

1. For each row in [schedule.tsv](schedule.tsv), fetch `Range: bytes=0-8388607` (`8 MiB`), decode via `flac -d -F --stdout --force-raw-format --endian=little --sign=signed -`, normalize `int16 / 32768`, and truncate to the exact first `30.0 s` (`6,000,000` samples at `200 kHz`; files decoding `< 15.0 s` fail).
2. Zero-phase 4th-order Butterworth bandpass filter (`sosfiltfilt`) into low (`2–14 kHz`) and high (`25–60 kHz`) bands; compute `1.0 ms` moving-average squared power decimated `20×` (`10 kHz`).
3. Mask bursts: find fine peaks (`>= 11.0 dB` over window median, `15 ms` spacing); any peak with `>= 7` such peaks within `±0.25 s` marks a burst center, masking `±0.30 s` around it.
4. Count sperm-like clicks on `200 ms` refractory grid (`>= 12.0 dB` over window median, outside burst masks, with `max(E_low[±1.5 ms]) > max(E_high[±1.5 ms])`). A file passes Stage A iff `screen_sw_clicks >= 10`.
5. Within each `(ocean, iso_week)`, sort Stage-A passing files chronologically by `(date_utc, basename, deployment)` and select at most **`4` files/week in Atlantic** and **`5` files/week in Pacific** for Stage B.

**Stage B — Continuous HARP Segmentation, Click Detection, and Arrival-Time Tracking**

6. Download each selected `.x.flac`, compute and log its exact 64-character SHA-256 digest (`processed.tsv`), and delete the audio file immediately after extracting derived track summaries (`tracks.tsv`).
7. Parse the embedded XWAV `harp` chunk inside the FLAC `APPLICATION` (`riff`) block to obtain raw-sector UTC start times and durations. Merge consecutive sectors only when `|UTC_next − UTC_end| <= 2.0 s` and sample rate matches. Tile each continuous stretch into non-overlapping `300.0 s` blocks; drop trailing fragments `< 90.0 s`.
8. In each block, bandpass `2–14 kHz` and `25–60 kHz` (4th-order `sosfiltfilt`), compute `1.0 ms` moving-average power decimated to `20 kHz` (`0.05 ms` grid). In consecutive `10.0 s` sub-blocks, detect peaks `>= 8.0 dB` above sub-block median power with **`28.0 ms` refractory spacing** (suppressing internal `P1/P2` pulses up to `20 ms` and `20 m` seabed bounces `<= 26.7 ms`, while keeping surface echoes `>= 35 ms`), keeping only peaks with `max(E_low[±1.5 ms]) >= max(E_high[±1.5 ms])` and `>= 25 ms` from block edges. Apply the same burst mask (`>= 7` peaks `>= 11.0 dB` inside `±0.25 s` masks `±0.30 s`).
9. **Echo-line seeding (`ZERO` IPI used):** Search `40 s` sliding windows (step `20 s`) using anchor clicks (`SNR >= 13.0 dB`, top `250` per window) paired forward (`sign = +1`) and backward (`sign = -1`) against all clicks (`>= 8.0 dB`) at arrival lag `Δt = t_later − t_earlier` in `[35.0 ms, min(1500.0 ms, 2 × z_h / 1480 − 50 ms)]`. Scan linear drift slopes `−3.0` to `+3.0 ms/s` (step `0.2 ms/s`) in `1.0 ms` adjacent-summed (`2.0 ms`) delay bins; compute Poisson exceedance `−log10(sf(h2 − 1, bg))` where `bg = max((sum_41 − sum_5) / 36, 0.05)`. Keep seeds with exceedance `>= 11.0` and chaining fraction `<= 0.25` (fraction of hit pairs having another click within `±2.5 ms` at `+d0` after the echo or `−d0` before the direct click).
10. **Line growing and strict disjointness:** Starting from highest-scoring seeds, match within `±1.5 ms` around the seed line (requiring `max(SNR_dir, SNR_echo) >= 13.0 dB`), then extend forward and backward click-by-click across gaps `<= 15.0 s` using a linear fit (slope clipped to `±4.0 ms/s`) to the latest `<= 40` points within `15 s`. Enforce strict 1-to-1 disjointness (`set(direct) ∩ set(echo) = ∅`).
11. **Track eligibility (purely arrival timing):** Keep tracks with `>= 30` disjoint `(direct, echo)` pairs, duration `>= 30.0 s`, median direct ICI in `[0.30, 2.50] s`, single-whale purity `frac(direct_gaps < 0.30 s) < 0.05`, median `Δt` not within `±5%` of `1×` or `2×` median ICI, final track chaining fraction `<= 0.20`, and local-linear-detrended delay MAD (over `±10 s` windows) `<= 0.70 ms`.
12. **Within-block deduplication:** Sort eligible tracks in a block by descending `n_pairs`; drop any shorter track whose median `Δt` lies within `10.0 ms` of an already-kept track in that same block.
13. **Viewpoint-change metrics:** Smooth `dSNR = SNR_dir − SNR_echo` with a 5-click median filter; record `dsnr_swing_db = max − min` and `dsnr_sign_flip = 1` iff `min < 0 < max`. Smooth `Δt` with a 5-click median filter to compute `dt_drift_ms = max − min`.

**Disjoint Cross-Path IPI Estimation and Controls**

14. Split each track's `N >= 30` ordered pairs into strictly disjoint temporal halves: `1st half = [0 .. N//2 − 1]` (`>= 15` clicks) and `2nd half = [N//2 .. N − 1]` (`>= 15` clicks). Extract `24.0 ms` cuts (`−2.0 ms` to `+22.0 ms`, mean subtracted, `0.8 ms` cosine fade-in, `1.5 ms` cosine fade-out) for `D1` (1st-half direct), `E2` (2nd-half echo), `E1` (1st-half echo), and `D2` (2nd-half direct).
15. **Coherent complex cepstrum (`T-2686` formulation with small-whale harmonic fix):** Zero-pad to `16,384` FFT points (`200 kHz`), take `log(|FFT|^2 + 1e-18)` over **`1.2–10.0 kHz`** (primary) and **`2.0–14.0 kHz`** (alternate), subtract per-click band mean, multiply by a Hann window, and project coherently onto lags `1.00–20.50 ms` (step `0.02 ms`). RMS-normalize each click's complex lag vector, clip magnitude at `2.0`, coherently sum, square magnitude, divide by `N_cuts`, normalize by a `4.0 ms` running median (`>= 1.0`), and Gaussian-smooth (`σ = 0.08 ms`) to form `q(τ)`.
16. Search `τ ∈ [2.20, 10.00] ms` for the peak `ipi = argmax q(τ)`. Compute `quality = q(ipi) / max(nxt, 3.0)`, where `nxt` is the tallest value of `q` in `[2.20, 10.00] ms` outside `|τ − ipi| <= 0.35 ms`, `|τ − 2·ipi| <= 0.45 ms`, and `|τ − 3·ipi| <= 0.55 ms` (so a female/juvenile whale's own `P2`/`P3` harmonics do not penalize its fundamental, while `ipi/2` is **never** excluded so a harmonic mispick is still penalized). Record `p2_ratio = max q(|τ − 2·ipi| <= 0.25 ms) / median(q[2.2..10.0])`. Repeat the exact same estimator on `-0.15 s` shifted timestamps (`noise_control`).

**Scoring, Decoys, Permutations, and Decision Rule (`score.py`)**

17. **Cross-path pair selection (zero outcome leakage):** On each track, `q12 = min(q_D1, q_E2)` and `q21 = min(q_E1, q_D2)`. A track is **clear** iff `max(q12, q21) >= 2.0`. The **primary pair** selects `(D1, E2)` if `q12 >= q21`, else `(E1, D2)` — purely from individual-half peak sharpness, never from `|ipi_a − ipi_b|` — so both `down→up` and `up→down` beam flips are captured with exactly one score per track. Co-primary panels score `(D1, E2)` alone (`q12 >= 2.0`) and `(E1, D2)` alone (`q21 >= 2.0`).
18. **Agreement:** A cross-path pair matches iff `|ipi_a − ipi_b| <= 0.15 ms`.
19. **Cross-week decoys:** Pair `ipi_a` of every clear track with `ipi_b` of every clear track from a **different ISO week** in the same ocean (both unstratified and matched on `Δt` stratum `35–60`, `60–120`, `120–250`, `250+ ms`). Excess over decoy = `(match_rate − decoy_rate) × 100` percentage points.
20. **Week-clustered inference (`seed = 20261225`):**
    - `5,000` **week-clustered derangement permutations** (every ISO week `w` is randomly mapped to a different ISO week `π(w) ≠ w`, drawing `ipi_b` from week `π(w)`): `p_perm = (count(perm_hits >= obs_hits) + 1) / 5001`.
    - `2,000` whole-week bootstrap resamples for 95% CIs on pooled and equal-week-weighted match rates.
    - Leave-one-week-out (`LOWO`) and leave-one-deployment-out (`LODO`) minimum match rates.
21. **Pre-registered subgroups and sensitivity checks:** Viewpoint-flip (`dsnr_swing_db >= 6.0 dB`), full sign-flip (`dsnr_sign_flip == 1`), `dt_drift >= 2.0 ms`, `dt_drift >= 5.0 ms`, small whales (`min(ipi_a, ipi_b) < 4.3 ms`), large males (`>= 4.3 ms`), alternate band (`2.0–14.0 kHz`), `q >= 1.5`, `q >= 2.5`, and stricter tolerance `±0.10 ms`.
22. **Physical controls:** (a) `-0.15 s` noise-control readability and match count, (b) signed `(echo − direct)` median IPI shift vs predicted seabed-bounce shift `+(2h / z_h) × Δt`, and (c) third-pulse `P2` ratio.
23. **Per-ocean GO / INCONCLUSIVE / FAIL decision rule (evaluated separately for Blind Atlantic and Blind Pacific):**
    - **INCONCLUSIVE (below support):** `< 40` clear tracks OR `< 12` active ISO weeks.
    - **PASS (GO):** `>= 40` clear tracks AND `>= 12` active ISO weeks AND pooled match rate `>= 75.0%` AND equal-week-weighted match rate `>= 75.0%` AND excess over cross-week decoys `>= +25.0 pp` AND week-clustered permutation `p_perm <= 0.01` AND `LOWO min >= 75.0%` AND `LODO min >= 75.0%`.
    - **FAIL:** sufficient support AND (`excess < +10.0 pp` OR `pooled match rate < 50.0%`).
    - **INCONCLUSIVE (mixed):** sufficient support, neither PASS nor FAIL.
24. **Two-ocean replication criterion:** Claim *replicated across two oceans* only if **BOTH** Blind Atlantic and Blind Pacific independently achieve **PASS (GO)** under Rule 23.

## Pre-freeze validation: synthetic planted signals, power simulation, and DEV baseline

### 1. Synthetic planted-signal & seabed-control validation (`planted.py`, zero blind data)

| Synthetic `200 kHz` case | Planted truth | Recovered cross-path IPI | Result |
| --- | --- | --- | --- |
| Female/juvenile + shifting `20 m` seabed bounce + `14 dB` sign-flip | `3.60 ms` (`dt 65→75 ms`) | `E1–D2: 3.60 vs 3.60 ms` (`q = 51.8`, `Δ = 0.00 ms`) | **PASS** |
| Atlantic male + shifting `20 m` seabed bounce + `14 dB` sign-flip | `5.80 ms` (`dt 110→125 ms`) | `D1–E2: 5.80 vs 5.80 ms` (`q = 41.6`, `Δ = 0.00 ms`) | **PASS** |
| Giant Pacific bull + shifting `20 m` seabed bounce + `14 dB` sign-flip | `8.50 ms` (`dt 80→92 ms`) | `D1–E2: 8.50 vs 8.50 ms` (`q = 47.4`, `Δ = 0.00 ms`) | **PASS** |
| **Negative control: seabed bounce ONLY (`0` internal IPI)** | `4.20 → 8.49 ms` shift (`dt 100→110 ms`) | `unclear (q < 2.0)`, `0` matches | **PASS** |
| **Negative control: noise + HARP 75 s disk-write + `40 kHz` dolphin train** | No sperm whale | `0` tracks detected | **PASS** |

### 2. Week-clustered Monte Carlo power (`power.py`, `seed = 20261225`, `300` replicates)

Each replicate simulates overdispersed weekly track counts (mean `4.0`/week, exponential skew), two deployments, within-week whale clustering (`60%` repeat whale/week), and applies the exact Rule 23 GO gate (`>= 40` tracks, `>= 12` weeks, pooled & equal-week `>= 75%`, excess `>= +25 pp`, LOWO & LODO `>= 75%`, permutation `p <= 0.01`).

| Scenario | Weeks | True match prob | GO passes | Rate | 95% MC CI | Below support |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Null (chance only) | 18 | 0.00 | 0 / 300 | 0.0% | 0.0%–1.3% | 3 |
| Borderline | 18 | 0.75 | 86 / 300 | 28.7% | 23.8%–34.0% | 1 |
| Moderate | 18 | 0.82 | 224 / 300 | 74.7% | 69.5%–79.3% | 5 |
| Strong (14 weeks) | 14 | 0.88 | 263 / 300 | 87.7% | 83.5%–90.9% | 24 |
| Strong (18 weeks) | 18 | 0.88 | 288 / 300 | 96.0% | 93.1%–97.7% | 2 |
| Strong (24 weeks) | 24 | 0.88 | 298 / 300 | 99.3% | 97.6%–99.8% | 0 |
| Very strong | 18 | 0.92 | 297 / 300 | 99.0% | 97.1%–99.7% | 2 |

### 3. Development baseline (seen files, excluded from all blind scoring)

Run with the exact frozen `pipeline.py` and `score.py` on the `7` seen DEV-only files (`5` Atlantic `USWTR06E` files across `2011-W33..W34`, `1` `SOCAL05-E` file in `2006-W36`, and `1` `SDCLDE15` `SOCAL32E` file on `2009-04-23`). These rows tuned thresholds and prove nothing on their own:

| DEV Panel | Raw tracks | Clear (`q >= 2.0`) | Primary match (`<= 0.15 ms`) | Cross-week decoy | Noise clear (`-0.15 s`) | Observed `echo−dir` vs seabed pred |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Atlantic DEV (`USWTR06E`, 2 wks) | 7 | 4 | **4 / 4 (100.0%)** (`5.72`, `6.38 ms`) | 0 / 6 (0.0%) | 0 / 7 | `-0.020 ms` vs `+3.167 ms` |
| Pacific DEV (`SOCAL32E`, 1 wk) | 2 | 1 | **1 / 1 (100.0%)** (`8.70 ms`) | — | 0 / 2 | `+0.080 ms` vs `+2.270 ms` |
| Combined DEV (3 wks) | 9 | 5 | **5 / 5 (100.0%)** (`med abs(Δ) = 0.040 ms`) | 0 / 14 (0.0%) | 0 / 9 | `+0.000 ms` vs `+2.910 ms` |

All `5/5` DEV clear tracks also passed viewpoint swing `>= 6 dB` (`5/5`), full sign-flip (`2/2`), alternate `2–14 kHz` band (`5/5`), and `±0.10 ms` tolerance (`5/5`). All DEV ISO weeks (`2011-W33`, `2011-W34`, `2006-W35`, `2006-W36`, `2008-W31`, `2008-W32`) and `SDCLDE15` are strictly excluded from [schedule.tsv](schedule.tsv).
