# Plan: Strictly Causal 6-Channel S08 Multi-Microphone Test of W01

**Status:** Frozen BEFORE downloading any Stratum A or Stratum B audio.
**Branch:** `research/s08-causal-6ch-w01` · **Owner:** `@kirill-developer` (scripted execution and checks with Antigravity)
**Source:** [S08 Hawaiian array](../../SOURCES.md#s08-hawaiian-array) (`doi:10.25921/e12p-gj65`, public GCS bucket `https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2022/dclde_2022_{cruise}/audio/{file}`, pre-surveyed physical array geometry from `experiments/hawaii-codas-encounters.csv` and MD5s from `experiments/hawaii-coda-effect-minutes.txt`).

## Question & Closest Results

**Question.** In untouched 6-channel Hawaiian towed-array recordings (`S08`), when clicks are extracted **strictly causally** and **bearing-locked across 3 hydrophones** (resolving single-mic caller ambiguity), does the first `>= 100 ms` gap from click 9 onward predict that at most two more same-bearing clicks arrive in the next `1.00 s` (`h10`) — beating both standard W01 counting peers AND `T-3477` previous-gap-matched peers (`±10 ms`) across two independent strictly causal readers?

**Closest results & what distinguishes this test:**
- **[W01](../../discoveries/closing.md)** found `154/162` (Caribbean) and `268/285` (Pacific) on human/program-segmented coda tables, leaving open whether annotation cuts or single-caller attribution created the ending.
- **[T-3250](../../discoveries/own-clicks.md)** tested single-channel raw audio in the Gulf (`795/846` retrospective; `767/918` live for Reader 1, `733/1,226` live for Reader 2). It left two explicit gaps open: (1) single-microphone caller ambiguity and (2) live missed clicks inside wide gaps (`113/145` misses).
- **[T-1564](../../theories/current/blind-audio-w01.md)** tested `S08` 6-ch audio on 14 dates (`2017-07-19` `DEV` + `2017-07-31` `R2`, only 5 held-out trains on 1 date) and used a **non-causal** whole-file `max(abs(delay_ms))` end-fire screen.
- **[T-3477](../../theories/current/ending-guide.md)** showed that W01's published peers were not matched on the gap immediately preceding the trigger (`87.4` vs `73.5 ms` Pacific), and **[T-184](../../discoveries/closing-ceiling.md)** noted that `≤11`-click calls cannot miss under a click-9 trigger.

**What this test adds:** (1) strictly causal end-fire veto using pre-surveyed physical `delay_full_ms`; (2) sample-continuous multi-minute stitching across contiguous 60 s FLACs; (3) a strictly causal 3-channel beamformed in-gap missed-click probe (`t <= t_curr + 25 ms`); (4) a second independent strictly causal 3-channel beamformed matched-filter follower (Reader 2); (5) true boundary-free `1.00 s` same-bearing `h10` counts for both forecasts and untriggered peers; (6) `k >= 12` trigger split alongside `k >= 9`; (7) `±10 ms` previous-gap-matched peer control; (8) zero overlap with `T-1564` dates or `field_encounters` in primary Stratum A.

## Data Split (Strictly Zero Overlap, Metadata-Selected Before Scoring)

Generated deterministically by `make_manifest.py` from `hawaii-codas-encounters.csv`, `hawaii-codas-minutes.csv`, and `hawaii-coda-effect-minutes.txt` (`clicks_meta >= 20`, expanded ±1 strictly contiguous minute with `MAX_GAP_S = 62.0 s`):

| Split | Files (core ≥20 clk) | Contiguous blocks | `field_encounters` | Dates | Meta clicks | Overlap rule |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **`DEV`** | 91 (89) | 3 | 1 (`1706-58`) | 1 (`20170719`) | 14,811 | Calibration ONLY (never scored). `20170718` also excluded from Test. |
| **`Stratum A` (Primary)** | **246 (207)** | **28** | **13** | **12** | **12,452** | **ZERO** overlap with `T-1564` dates, **ZERO** overlap with `T-1564` `field_encounters` (`1706-83` excluded), **ZERO** overlap with `1706-58`. |
| **`Stratum B` (Secondary)** | 310 (276) | 16 | 5 | 5 | 54,094 | **ZERO** overlap with `T-1564` dates or files (`1705-304`, `1706-121`, `1706-187`, `1706-285`, `1706-41`). |

`Stratum A` `field_encounters`: `1705-175`, `1705-235`, `1705-337`, `1705-392`, `1705-420`, `1706-140`, `1706-162`, `1706-172`, `1706-174`, `1706-176`, `1706-271`, `1706-39`, `1706-77`.
Zero missing MD5s in `Stratum A` or `Stratum B`. Every downloaded FLAC is MD5-verified before decoding and deleted immediately after decoding to `/tmp/w2h_s08_w01/`.

## Frozen Method & Constants (`extract_causal_6ch.py`, `dev_calibration.json`)

- **Audio:** 3 encounter-calibrated hydrophones `(pair_a, pair_b, far_c)` decoded directly at `50,000 Hz` via `ffmpeg` (`pan=3c|c0=c{pair_a}|c1=c{pair_b}|c2=c{far_c}`, verified bit-for-bit identical `max_abs_diff = 0.0`).
- **Filtering:** Forward-only 4th-order Butterworth SOS bandpass `[2500, 15000] Hz` (`scipy.signal.sosfilt`, state `zi` carried across contiguous minutes; reset on gaps `> 1.5 s`).
- **Time continuity:** Contiguous 60 s FLACs (`|start_s - prev_end_s| <= 1.5 s`) use `file_t0 = prev_end_s` for exact sample continuity.
- **Click detection & causal end-fire veto:** `thr = 8.0` (0.5 ms trailing boxcar pair energy / 0.5 s trailing block median floor), `ref_ms = 14.0`, `high_max = 0.30` (`>12 kHz / >2 kHz`), `half_corr = 40` (±0.8 ms), `r_front = 0.60`, `r_rear = 0.50`, `agree_ms = 1.0`, **causal end-fire veto `|delay_ms| >= delay_full_ms - 0.40`**, `merge_delay_ms = 0.30`.
- **Online bearing-locked tracker (Reader 1):** `same_delay_ms = 0.20`, `max_gap_s = 0.60`, rival audit threshold `rival_delay_ms = 0.50`.
- **Causal in-gap missed-click probe (`r1_prb`):** Triggered only on `W.opening`-eligible trains at `k >= 9` when gap `>= 100 ms`; uses **strictly `t <= t_curr + 0.025 s`** audio; 3-ch beamformed template from up to last 9 prior clicks; tests `n_miss in (1, 2)` equal-beat sub-intervals (`0.65–1.50 × recent_pace`, `±15%` slack) vs halfway-between off-beat controls; inserts recovered click(s) if `mean(on) - mean(off) >= 0.12` AND `mean(on) >= 0.35`. Both `r1_raw` (no probe) and `r1_prb` (with probe) are reported.
- **Independent Reader 2 (`r2`):** 3-ch beamformed matched-filter follower initialized solely from the first 9 bearing-confirmed clicks; noise estimated strictly before click 9; walks forward up to `max_gap_s = 0.60` with `r2_bank = 9`, `r2_votes = 3`, `r2_like = 0.75`, `r2_fainter_db = -10.0`, `r2_louder_db = 10.0`, `r2_floor = 30.0`, `r2_least_s = 0.018`.
- **W01 rule (unchanged):** `words.opening(g[:8])` (`min >= 15 ms`, `max(g[:2]) <= 230 ms`, median of 6 gaps `∈ [30, 60] ms`); first gap `>= 100 ms` from gap index 7 (click 9) onward. Hit means `<= 2` clicks follow within **`1.00 s`** (`h10`, true boundary-free same-bearing count including clicks arriving at `0.60–1.00 s` for both forecasts AND untriggered peers). `end60` (0.60 s silence-cut) is reported alongside `h10`.
- **Peer matching (`score.py`):** Exact `closing.py` rule within the same `field_encounter` (`|elapsed_peer - elapsed_fc| <= 100 ms`, `|pace_peer - pace_fc| <= 10 ms`, top 3 ranked by `dt + 4 * dp`). Second peer rule (`T-3477`) additionally requires `|prev_gap_peer - prev_gap_fc| <= 10 ms`. Both `k >= 9` and `k >= 12` splits reported.
- **Inference:** Encounter-clustered bootstrap (`10,000` draws, seed `20261228`), leave-one-encounter-out (LOEO) minimum, suffix permutation (`2,000` draws, seed `20261228`).

## DEV Calibration Results (Saved in `dev_calibration.json`, Before Any Test Audio)

Run on the 4 densest consecutive minutes of `DEV` `2017-07-19_b001` (`00:45:46–00:48:46`, `2,173` meta clicks, `40` isolated real click templates):

- **Causal truncation self-test (truncate at `t_trig + 0.025 s` vs full 4-min block):**
  - `r1_raw`: **`6/6` exact matches**, `mismatches = []`
  - `r1_prb`: **`6/6` exact matches**, `mismatches = []`
- **Planted 3-ch rapid calls (`300` calls in real dense `DEV` noise):**
  - True endings (`n = 100`): `r1_raw` **`79/80` (`98.8%`)**, `r1_prb` **`76/80` (`95.0%`)**, `r2` **`74/83` (`89.2%`)** right of issued.
  - Continuing controls (`n = 100`, 3–8 clicks past trigger): `r1_raw` **`78/86` (`90.7%`)**, `r1_prb` **`78/86` (`90.7%`)**, `r2` **`85/85` (`100.0%`)** wrong of issued.
  - Post-gap click recovery sensitivity: **`r1_prb = 91.6%`**, **`r2 = 98.1%`** (both far exceed `>= 80%`).
  - Shuffled-gap null excess (conservative check):
    - `r1_prb`: **`-0.1905` `[-0.2881, -0.0810]`** (`n = 70` matched)
    - `r2`: **`-0.1643` `[-0.2676, -0.0563]`** (`n = 71` matched)
    *(Zero positive detector-induced bias; upper bounds well below `+0.05`.)*
- **Note on Reader 2 tuning:** Initial uncalibrated `r2_like = 0.55` hallucinated noise peaks past true endings (`68/96` right, null `+0.1232 [+0.0459, +0.2126]`). Tightened solely on `DEV` to `r2_like = 0.75, r2_fainter_db = -10.0, r2_floor = 30.0`.
- **Full `DEV` block `b001` yield:** `8,438` 6-ch clicks and **`21`** strictly causal W01 openings (passing the `>= 15` feasibility floor on block 1 alone).

## Pre-Registered Pass / Fail Gates (Evaluated on Primary `Stratum A`; Reported Separately on `Stratum B` and `A+B`)

1. **Gate 0 (Support):** `>= 30` W01-triggered `1.00 s`-covered trains across `>= 5` independent `field_encounters` (`>= 20` matched forecasts for `k >= 9`; `k >= 12` requires `>= 15` matched forecasts for a formal `k >= 12` verdict). Below this floor = `UNDERPOWERED / INCONCLUSIVE`.
2. **Gate 1 (DEV Planted Calibration):** Post-gap click recovery `>= 80%` AND shuffled-gap null 95% CI upper bound `< +0.05` (or CI includes `0`). **Already PASSED on `DEV` (`91.6% / 98.1%`; upper bounds `-0.0810 / -0.0563`).**
3. **Gate 2 (Beat Counting — Standard W01 peers, `h10`, `k >= 9`):** Encounter-clustered bootstrap 95% CI lower bound `> 0`, LOEO minimum `> 0`, AND raw `h10` hit rate `>= 0.75` for **both** `r1_prb` and `r2` (also report Rogan-Gladen de-biased rate using `DEV` confusion matrix).
4. **Gate 3 (Kill Prior-Slowing Rival — `T-3477` prev-gap-matched `±10 ms`, `h10`):** Encounter-clustered bootstrap 95% CI lower bound `> 0` for `r1_prb` (and report `r2` and `k >= 12` subset).
5. **Gate 4 (Stage 1 Attribution Audit):** Report `same_clicks_1s_le02`, `ambig_clicks_1s_02_05`, and `rival_clicks_1s_gt05`, plus how many `h10` hits (`<= 2`) would flip to misses (`> 2`) if ambiguous or rival-bearing clicks were included.

**Progress bar rule (`assets/progress.json`):** Modify Stage 1 or Stage 2 checks **ONLY** if ALL primary Gates 0–3 genuinely pass on strictly independent `Stratum A` with clean Stage 1 attribution in Gate 4. Never relax any gate post-hoc.
