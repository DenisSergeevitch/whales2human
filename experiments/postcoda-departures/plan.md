# Plan · Do sperm whales leave the surface 6 to 12 minutes after a coda? A pre-registered two-ocean test on continuous 200 kHz seafloor recordings

@rskvazh with Antigravity · 26 December 2026 · frozen BEFORE scanning any test recording or viewing any blind call or surface-departure outcome

## 1. Scientific question and closest prior results

Two earlier seafloor studies in this repository point to the same timing surplus, yet neither confirms it under a pre-registered rule:

1. **Gulf of Mexico ([T-2886](https://github.com/DenisSergeevitch/whales2human/pull/2886), 87 whole encounters, exploratory for 6–12 min):** In the quarter hour after a coda, 26 whales left the surface against 12.6–12.9 forecast (2.01×). Re-inspection by `@solucas1` showed that **16 of the 26 departures occurred 6 to 12 minutes after the coda** against 6.27 expected by within-encounter shift (2.55×; 0.184 vs 0.072 departures/encounter; 61.5% of the 0–15 min total). Because the 6–12 min window was chosen after seeing the Gulf distribution, it carried no confirmatory vote there.
2. **North Pacific — Pearl and Hermes Reef B ([T-2994](../../theories/current/deep-callers.md), 34 original / 35 mended whole encounters, undecided):** Count 3 tested 0–15 min first and gated 6–12 min behind it. With the 32-bit running-energy bug fixed (`mended`), 9 whales left in 0–15 min against 2.9 forecast (3.13×; `p = 0.022`, `0.0034`, `0.0028`), and **6 of the 9 left in 6 to 12 minutes** against 1.77 expected by within-encounter shift (3.40×; `p = 0.005` all moments, `p = 0.0027` pre-call moments; matched on time since last prior surfacing within ±3 min in the original 34 encounters: 5 vs 1.5, `p = 0.0057`; encounters with no prior surfacing heard: 4 vs 0.8, `p = 0.0019`). Despite passing every automated check in the mended run, T-2994 ended **undecided** because `N = 35 < 40`, blind-eye echograms marked 0–15 min rather than 6–12 min (`18` vs `9`, `p = 0.11`), and Count 3 was gated behind Count 1.

As T-2994's *Next* section explicitly proposes: *"One question about the surface, not three: do whales leave 6 to 12 minutes after a call? Two seas point the same way, and neither is enough."*

### Structured test specification

- **Acoustic event:** An isolated 5–9 click sperm-whale coda detected on a continuous 200 kHz seafloor HARP (Rules A–D below), verified by blinded visual inspection before anchor selection.
- **Prediction time:** Midpoint of the selected anchor coda (`clock_mid`).
- **Caller and actor:** On a single bottom hydrophone, the primary test evaluates whether *any* sperm whale leaves the surface; it does not assume that the departing whale is a listener rather than the caller itself. A pre-registered secondary diagnostic (no vote on primary) compares the caller's click-pulse voice (1.5–6.58 ms) to clicks along each 6–12 min departure curve.
- **Outcome behavior:** A surface-departure dive curve reconstructed from direct-plus-surface-reflection click delays (Rule E below).
- **Primary horizon:** **6 to 12 minutes** (`(360, 720]` s after `clock_mid`).
- **Unit of comparison:** **The encounter** (calls separated by at least 6 hours at one deployment; one anchor call per encounter; all permutations and bootstrap resamples strictly encounter-clustered).
- **Expected direction:** More surface departures in `(360, 720]` s after the anchor coda than after within-encounter control moments.

## 2. Competing explanations and how this design discriminates them

| Competing explanation | Prediction if rival drives the pattern | Built-in test in this plan |
| --- | --- | --- |
| **Shared surfacing cycle (strongest rival)** | Whales surface together, breathe ~8–10 min, call near the surface, and dive on schedule regardless of calling. Matching control moments by time since the last rising echo line removes the surplus. | **Primary gate `p_since <= 0.05`:** within-encounter shift restricted to whole moments matching the call's `s_since_up` within ±3 min (or both empty). Also stratified into *no prior surfacing heard* vs *prior surfacing heard* and ±2 / ±5 min tolerances. |
| **Post-call animal departure / silence artifact** | If whales swim out of range after calling, post-call control moments (`+15..+51` min) have artificially low rates, creating a spurious excess over all moments. | **Primary gate `p_pre <= 0.05`:** within-encounter shift restricted strictly to pre-call whole moments (`moment <= -12` min) whose entire 6–12 min window ends before the coda. |
| **Detector false positives, regular trains, or echo clutter** | Non-coda click trains (`amsam_a_01` failure mode) or spurious curve fits inflate automated counts. | **Two-stage blinded visual review:** (1) blinded call-card vetting BEFORE anchor selection; (2) blinded paired 6–12 min echogram scoring (`p_eye <= 0.05`) BEFORE unblinding; plus time-reversed (`sign = -1`) negative control. |
| **HARP rest-block clock jumps or float32 energy drift** | Unmapped internal XWAV rests (`hawaii_k_33`) shift clocks or stitch holes; float32 running sums (`T-2975`) corrupt click levels. | Fixed upfront in `core.py`: 64-bit floating-point running energy (`_energy64`) and embedded XWAV `harp` sector UTC placement leaving every gap > 0.5 s as explicit zeros (`whole == 0`), plus rejecting any coda crossing a rest. |
| **Single-site, single-ocean, or single-encounter dominance** | Excess comes from one unusual night or one local foraging site. | Multi-ocean roster (Western North Atlantic + Pacific), reported by ocean, site, deployment, coda kind, leave-one-encounter-out (dropping top contributor), and leave-one-site-out. |

## 3. Recordings, overlap audit, and blind-sample stopping rule

All test recordings are **200 kHz, mono, continuous (`dc ≈ 1.0`) deep seafloor HARP FLAC archives** hosted publicly in Google Cloud Storage bucket `noaa-passive-bioacoustic` (no audio is redistributed in Git).

### Independence and overlap audit (checked 26 December 2026)

- **Excluded — Gulf of Mexico (`T-2886`, `boem_ngomexpam`):** Already scored in T-2886 (`rockhopper`, 2018–2020); `shru_2018/2019` overlap in space and time (`SOURCES.md`) and are excluded.
- **Excluded — `T-2994` Pacific deployments:** `phr_b_13`, `phr_b_15`, `phr_b_16`, `hawaii_k_31`, `hawaii_k_32`, `hawaii_k_33`, `hawaii_k_36`, `amsam_a_01` are excluded.
- **Excluded — DEV calibration recordings:**
  - `phr_a_04` (PIPAN_200, 4,172 files, `H = 870` m): used strictly for synthetic planted-dive validation (`planted.py`), pipeline smoke testing, and independent recount parity; excluded from the test set.
  - `wat_bp_02` deck-test file (`WAT_BP_02_170626_180200.x.flac`) and DEV Week 1 (`2017-06-27` through `2017-07-03`): inspected during format/index verification; excluded from the test set (`wat_bp_02` blind test starts `2017-07-04T00:00:00Z`).
- **Excluded — duty-cycled or non-200 kHz archives:** ADEON (23/60 min), Onslow Bay (5/5 min), ESRF (64 s / 20 min), ESONS (2/60 min), SEFSC GoMex (2 kHz), PIPAN_10 (10 kHz — DEV check on `phr_a_04` E05 showed 4× spurious clicks and missed the 200 kHz departure curve), and California HARPs (near-zero codas per T-1507).
- **Partial prior non-departure use of test deployments (zero departure outcomes ever inspected):**
  - `wat_bp_02` (`nefsc_sc_201706_wat-bp`, Blake Plateau, 941 m, 2017-07-04 to 2018-06-13): Cohen et al. (2023) ([S2854C](../../SOURCES.md#s2854c-toothed-whales-at-eleven-atlantic-recorders), Zenodo 10017459, CC0 1.0) published 5-minute sperm-whale click counts (`SpermWhale_5minBin.csv`, 593 active 5-min bins across 192 hours and 88 days after DEV Week 1). That table contains **only** 5-min species click presence — zero coda, echo, or surface-departure information — and is used strictly as an unbiased presence filter to avoid downloading empty ocean across 13,479 files (probing every overlapping file ±30 min around active bins, plus a 100-file random zero-bin audit).
  - `DCLDE 2018 HF` (`hat-a_04`, `wat-nc_01`, `wat-hz_01`, `jax-d_11`, 2,289 continuous files across 4 Western North Atlantic sites, 800–977 m): [T-2873](../../theories/failed/peak-spacing.md) inspected only the first 30 s of 92 files for click spectral peak spacing; zero codas or surface departures were ever analyzed.
  - `PIPAN_200` (`phr_a_02`, `hawaii_k_29`, `kauai_a_02`, `hawaii_k_17`, `hawaii_k_28`): [T-3086](../../experiments/who-calls-next/plan.md) inspected short 4-min stretches around T-2639's 10 kHz depth-line calls strictly for inter-coda voice similarity; zero surface departures were ever computed. `palmyra_ns_09`, `kingman_a_01`, `palmyra_ns_10`, and `equator_a_01` have never been scanned at 200 kHz.

### Pre-registered ordered deployment roster ([deployments.csv](deployments.csv))

| Order | Deployment | Ocean | Site | Collection | `H` (m) | Files | Scan mode |
| ---: | --- | --- | --- | --- | ---: | ---: | --- |
| 1 | `wat_bp_02` | Atlantic | Blake Plateau | NEFSC HARP | 941 | 13,479 | `s2854c_active` (post-2017-07-04) |
| 2 | `dclde_hat_a_04` | Atlantic | Cape Hatteras | DCLDE 2018 | 840 | 621 | `uniform_full` |
| 3 | `dclde_wat_nc_01` | Atlantic | Nantucket Canyon | DCLDE 2018 | 977 | 580 | `uniform_full` |
| 4 | `dclde_wat_hz_01` | Atlantic | Heezen Canyon | DCLDE 2018 | 845 | 506 | `uniform_full` |
| 5 | `dclde_jax_d_11` | Atlantic | Jacksonville | DCLDE 2018 | 800 | 582 | `uniform_full` |
| 6 | `phr_a_02` | Pacific | Pearl & Hermes A | PIPAN_200 | 742 | 4,176 | `uniform_full` |
| 7 | `hawaii_k_29` | Pacific | Kona, Hawaii | PIPAN_200 | 690 | 4,954 | `uniform_full` |
| 8 | `kauai_a_02` | Pacific | Kauai | PIPAN_200 | 710 | 3,926 | `uniform_full` |
| 9 | `hawaii_k_17` | Pacific | Kona, Hawaii | PIPAN_200 | 706 | 3,945 | `uniform_full` |
| 10 | `palmyra_ns_09` | Pacific | Palmyra Atoll | PIPAN_200 | 690 | 2,851 | `uniform_full` |
| 11 | `kingman_a_01` | Pacific | Kingman Reef | PIPAN_200 | 849 | 4,702 | `uniform_full` |
| 12 | `palmyra_ns_10` | Pacific | Palmyra Atoll | PIPAN_200 | 690 | 4,027 | `uniform_full` |
| 13 | `hawaii_k_28` | Pacific | Kona, Hawaii | PIPAN_200 | 720 | 7,866 | `uniform_full` |
| 14 | `equator_a_01` | Pacific | Equator | PIPAN_200 | 1,256 | 3,926 | `uniform_full` |

**Blind sample-size stopping rule:** Stage A (`scan.py`) processes deployments strictly in the order above and never computes surface departures or echo tables. It stops only after completing an entire deployment once cumulative readable candidate encounters across completed deployments reach **≥ 90** (targeting ≥ 60–75 eye-verified whole encounters, ensuring both oceans are represented if Atlantic alone finishes below 90 — and if Atlantic alone hits ≥ 90, we still complete at least Deployment 6 (`phr_a_02`) and Deployment 7 (`hawaii_k_29`) so both oceans are included in the pre-registered sample!), OR after completing Deployment 14 (`equator_a_01`). Stopping depends strictly on blind Stage-A encounter count, never on any departure outcome.

## 4. Complete method in prose (every constant fixed)

### Rule A · Click detection (`core.py`, 64-bit mended)
Decimate 200,000 Hz audio by 4 (`F4 = 50,000` Hz) using a 56-tap Kaiser FIR low-pass filter (`cutoff = 20,500` Hz, `beta = 6.0`), then apply a 4th-order forward Butterworth high-pass filter at `2,500` Hz. Compute 10-sample running mean squared energy using **64-bit `float64`** accumulation (`min = 1e-20`). Take the maximum over blocks of `BIN = 12` thinned samples (`0.24` ms/step; `FB = 4166.6667` Hz). Estimate local noise every `1,028` steps as the median of every 7th step within ±4,112 steps, linearly interpolated. Store `L = clip(round(40 * log10(max(b / noise, 1))), 0, 255)` (quarter-dB above noise). Detect clicks as local energy maxima within `±4` ms (`200` thinned samples) exceeding `18` dB over local noise, with waveform shapes of `444` thinned samples (`48` before to `396` after peak, normalized to ±127) and 6-band raw-audio FFT power (`512`-sample Hann window centered around `4*p - 128` to `+384`; bands `3–6`, `6–10`, `10–16`, `16–25`, `25–40`, `40–60` kHz).

### Rule B · Click grouping into standalone codas
For each click, find up to 2 secondary pulses ≥ 55% of main peak amplitude at least 30 samples away from peak (and from each other) within samples `10..400`. Two clicks are *alike* if normalized cross-correlation over samples `10..400` reaches `>= 0.65` at best lag within `±6` samples (or, if `< 0.72`, at a secondary-pulse alignment within `±3` samples that beats the `±6` correlation by `>= 0.08`). Chain each click to the first alike click `12..600` ms later within `±9` dB (allowing a click up to `40` ms later to override if correlation is higher by `>= 0.10`; if two clicks claim the same successor, keep the higher correlation). Adjust inter-click intervals by best lag. Retain chains of `4..20` clicks with median gap `40..300` ms, second-largest adjacent `|Δ ln(gap)| < 0.75`, click *colour* `median(max(band 25–40, 40–60) − max(band 6–10, 10–16)) <= -7.0` dB, and no alike click within `9` dB of chain median level in `[-0.60, -0.005]` s before the first click or `[+0.005, +0.60]` s after the last click. Reject any chain whose `[first, last]` crosses an embedded HARP rest (`> 0.5` s jump in `harp` sector UTC).

### Rule C · Hints, codas, and Stage-A scanning
- **Hint:** `4..20` clicks, median level `>= 21` dB, min gap `>= 30` ms, median gap `< 200` ms, sum of first 4 gaps `<= 850` ms (or first 3 gaps `<= 640` ms), and not regular (`median gap >= 140` ms with every gap within `e^0.13` of `1×`, `2×`, or `3×` median gap).
- **Coda:** `5..9` clicks, median level `>= 24` dB, all gaps `30..500` ms; **fast** if sum of first 4 gaps `< 500` ms; **slower** if `500..850` ms and not regular (`median gap >= 150` ms).
- **Stage-A scan:** Probe each target file at `0, 0.25, 0.50, 0.75` of its byte size (`1.25 MB ≈ 9 s` per probe). Open the `240 s` tile containing any hint and expand to adjacent tiles (including across file boundaries) until no hints remain. Cluster detected codas per deployment into **encounters** separated by `> 6` hours, then run Pass 2 reading every `240 s` tile within `±60` min of every encounter so all codas in every encounter are collected uniformly.

### Rule D · Coda readability and blinded Stage-A anchor selection
Compute Rule D clutter and readability identically to T-2994 (`echo_window_ms(H) = min(400, (sqrt(34000*H + 9*H^2) - sqrt(34000*H + H^2)) / 1.5)` ms; window `[21 ms, last_ms]`; `WIDE = 8` steps; mask other clicks `>= lev - 9` dB; 30th percentile across clicks requiring `>= max(3, ceil(0.6*n))` clicks; readable if pre-click clutter `<= -24` dB and `>= 50%` of forward window delays valid, or loud echo at `>= max(4, ceil(0.8*n))` clicks within `±0.75` ms).
For each encounter, rank readable codas by lowest clutter (tie-break earliest UTC) and take up to the top 5. Draw blinded randomized click-context cards (`cards.py call`, `seed = 20261226`, no date/site/kind/clutter shown). Inspect every card and commit `call_words.txt` (`call` vs `not`) BEFORE selecting anchors or streaming Stage-B audio. The first readable coda marked `call` becomes the encounter's sole anchor. Encounters with zero verified calls are excluded.

### Rule E · HARP-rest-aware 140-minute extraction, surface departures, and `since`
Stream `[-68, +72]` min (`BEFORE = 4080` s, `TOTAL = 8400` s) around each verified anchor's `clock_mid`, placing every continuous XWAV `harp` sector at its exact UTC offset and leaving any rest or file gap `> 0.5` s as zeros in `L`.
- **Echo table (`echo_table`, `sign = +1` forward and `sign = -1` time-reversed):** In `300 s` blocks (requiring `>= 8` clicks), compute for every click the 4-step (`0.96` ms) mean of `min(float(L), 16.0)` across delays up to `600` ms (`628` bins), masking bins `[k-2, k+8)` (forward; mirrored for `sign=-1`) around any other click `>= S[q] - 3` dB within `±1` s (`|d| >= 3.5` ms). Subtract local delay background (`[j-14, j-3)` and `[j+6, j+20)`, requiring `>= 8` bins), normalize by the block RMS over bins `>= 22`, and accumulate sum `A` and count `N` in `5 s` columns (`1,680` columns).
- **Surface-departure curves (`find_departures`):** Form 3-bin standardized grid `C[k, d] = clip((A[k,d-1]+A[k,d]+A[k,d+1]) / sqrt(N_3), -2.5, 2.5)` for `N_3 >= 3` and `d >= 20` (`19.2` ms). Across horizontal ranges `x ∈ [0..875:125, 1000..2800:200, 3000..6000:400]` m and descent speeds `v ∈ [0.70..1.80:0.025]` m/s whose 4-minute delay `delay_ms(x, 240*v, H) >= 75` ms (where `delay_ms(x, z, H) = (sqrt(x^2 + (H+z)^2) - sqrt(x^2 + (H-z)^2)) / 1.5`), evaluate 4-minute (`48`-column) curve score `sum(C) / sqrt(m)` and each 1-minute quarter score (requiring `m_3 + m_4 >= 12`). Keep best curve per start column; accept peaks with total score `>= 6.0` and both minute-3 and minute-4 scores `>= 5.0`, greedy non-maximum suppression separated by `> 18` columns (`90` s).
- **1-minute echo pieces & `s_since_up`:** Scan `12`-column (`60` s) straight segments starting at delay bin `>= 40` across slopes `-2.0..+2.0` ms/s (step `0.1`, requiring `>= 8` columns), greedy NMS (`score >= 7.0`, separation `±5` columns and `±12` delay bins). Pieces with slope `<= -0.3` ms/s are *rising* (whales ascending to surface). For each of the 30 shifted moments `m ∈ {-36, -33, ..., +51}` min, mark `whole = 1` iff zero `5 s` columns in `[m - 30.5 min, m + 19 min]` have `> 95%` zeros in `L`. Record `leave_6_12` (departures in `(m + 360, m + 720]` s), `leave_0_15` (`(m, m + 900]` s), `pieces` (`(m - 1830, m - 30]` s), `rising` fraction (`(m - 930, m - 30]` s, `+3` denominator), and `s_since_up` (seconds from `m` back to the latest rising piece at `<= m - 30` s, empty if none).

### Rule F · Blinded Stage-B surface-echogram review
For every whole encounter (`whole == 1` at `moment == 0`) with at least one whole control moment at `|moment| >= 15` min, draw two `20-min` (`-1..+19` min) Gaussian-smoothed (`sigma = 1, 1`) echograms (`A / max(N, 1)`): one at `moment = 0` and one at a randomly chosen whole control moment `|moment| >= 15` min (`seed = 20261226`). Mark `6` min and `12` min with orange vertical lines (`0` min light dotted grey). Shuffle all cards (`cards.py surface`) and hide `key.csv`.
**Working visual rule (adopted from T-2886 / T-2994 and adapted directly to 6–12 min):** Count each distinct downward-curving echo track first visible `< 120` ms that deepens smoothly for `>= 2` min and extrapolates back to `0` ms strictly between the `6` min and `12` min orange lines. Ignore level tracks, upward tracks, lines already descending before `6` min, U-turning lines that never surfaced, and constant-offset seabed twins (~14 ms beside a primary track). When in doubt, do not count. Commit `surface_words.txt` (`<card_number> <count>`) BEFORE opening `key.csv` or running `score.py`.

## 5. Frozen decision rule (`score.py` & independent `recount.py`)

Let `E` be all verified whole encounters (`N = |E|`), and `Y_i` the automated `6–12 min` departure count at `moment = 0` in encounter `i` (`obs = sum Y_i`). Using `100,000` Monte Carlo draws:

1. **`p_all`:** Draw 1 whole moment uniformly per encounter (call included); fraction of draws with sum `>= obs`. Expected value `exp_all = sum_i mean_m(Y_{i,m})`, ratio `obs / exp_all` with 95% encounter-clustered bootstrap CI.
2. **`p_pre`:** Same permutation restricted to `moment = 0` and whole pre-call moments `moment <= -720` s.
3. **`p_since`:** Same permutation restricted to `moment = 0` and whole moments whose `s_since_up` lies within `±180` s of the call's `s_since_up` (or both empty).
4. **`p_eye`:** Paired sign-flip permutation (`100,000` draws) on `(eye_call_i − eye_ctrl_i)` from committed `surface_words.txt`.

| Verdict | Pre-registered condition |
| --- | --- |
| **HELD** | `N >= 40`, `p_all <= 0.025`, `p_pre <= 0.05`, `p_since <= 0.05`, `p_eye <= 0.05`, `obs / exp_all >= 1.5`, AND independent `recount.py` reaches **HELD** |
| **NOT HELD** | `N >= 40`, upper 97.5% encounter-bootstrap limit of `obs / exp_all < 2.0` (excluding Gulf 2.55× and Pacific 3.19–3.40×), AND independent `recount.py` reaches **NOT HELD** |
| **UNDECIDED** | Anything else (including `N < 40`, conflicting gates, or program disagreement) |

All additional analyses (time-reversed `sign = -1`, `0–15 min` + scaled Gulf Poisson forecast, beyond-the-first, ocean/site/deployment/kind breakdowns, leave-one-out sensitivity, ±2/±5 min `since` tolerances, and secondary caller-vs-departing-whale voice likeness) carry **no vote** on the primary verdict.

## 6. Pre-freeze DEV validation (zero blind recordings touched)

### Synthetic planted-dive & null control (`planted.py`, DEV `phr_a_04` background)
On `600 s` of real 200 kHz background audio from DEV `phr_a_04` (`PHR_A_04_110412_011230.x.flac`, `H = 870` m):
- **Un-injected background noise:** `0` false departures (`300` ambient clicks).
- **8 planted dives** (`x = 500..2500` m, `v = 0.9..1.5` m/s, echo SNR `6..12` dB): **8/8 recovered**, median onset timing error **`+0.0` s** (`max |err| = 5` s), **0/8** time-reversed (`sign = -1`) false positives ([planted.txt](planted.txt)).

### Encounter-clustered Monte Carlo power & Type-I error (`power.py`, 5,000 trials)

| Baseline regime | `N` | Null FP (`1.0×`) | Power `2.0×` | Power `2.5×` | Power `3.0×` | Power `3.5×` | `NOT HELD` at `1.0×` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific T-2994 (`0.0505`/enc) | 60 | 0.010 | 21.8% | 42.4% | 62.0% | 75.1% | 36.8% |
| Pacific T-2994 (`0.0505`/enc) | 75 | 0.012 | 27.7% | 52.1% | 70.9% | 84.2% | 41.2% |
| Pacific T-2994 (`0.0505`/enc) | 90 | 0.014 | 33.4% | 58.5% | 78.8% | 89.7% | 47.1% |
| Gulf T-2886 (`0.0721`/enc) | 60 | 0.011 | 30.7% | 56.3% | 76.7% | 89.3% | 46.3% |
| Gulf T-2886 (`0.0721`/enc) | 75 | 0.012 | 38.9% | 66.8% | 85.8% | 94.9% | 52.8% |
| Gulf T-2886 (`0.0721`/enc) | 90 | 0.011 | 45.5% | 75.1% | 91.2% | 97.5% | 57.5% |
| Active (`0.100`/enc) | 75 | 0.015 | 51.9% | 79.5% | 94.5% | 98.6% | 62.1% |

Null false-positive rate stays strictly `<= 0.018` across all sample sizes and regimes, and at `N = 75–90` encounters the design achieves **71–91%** power at the observed `3.0×` cross-sea surplus ([power.txt](power.txt)).

## 7. Exact execution commands

```sh
# 1. Pre-freeze DEV validation
python3 planted.py > planted.txt
python3 power.py > power.txt

# 2. Stage A (blind coda scan; raw audio never stored)
python3 scan.py --out work/stageA --shapes work/shapes --s2854c-cache work/s2854c.csv --procs 10 --stop-readable-encounters 90
python3 cards.py call --calls work/stageA/calls.csv --shapes work/shapes --out work/call_cards
# -> Blind visual inspection of work/call_cards/call*.png -> commit call_words.txt

# 3. Stage B (140-min extraction & blind surface cards)
python3 extract.py --calls work/stageA/calls.csv --call-key work/call_cards/key.csv --call-words call_words.txt \
  --shapes work/shapes --cache work/cache --out work/stageB --procs 6
python3 cards.py surface --moments work/stageB/moments.csv --arrays work/cache --out work/surface_cards
# -> Blind visual inspection of work/surface_cards/surface*.png -> commit surface_words.txt

# 4. Single confirmatory score + independent recount
python3 score.py --moments work/stageB/moments.csv --surface-key work/surface_cards/key.csv \
  --surface-words surface_words.txt --voice-pairs work/stageB/voice_pairs.csv > score.txt
python3 recount.py --anchors work/stageB/anchors.csv --cache work/cache --departures work/stageB/departures.csv \
  --surface-key work/surface_cards/key.csv --surface-words surface_words.txt --procs 4 > recount.txt
```

---

## Dated technical notes (pre-scoring)

- **Note of 20:21 UTC, 26 December 2026 (Stage A in progress; zero surface-departure arrays computed, zero blind outcomes seen):**
  1. Fixed a wildcard path-splitting typo in `core.py:list_deployment_files` (`split("/audio/")[0]` -> `rsplit("/audio/", 1)[0]`) that returned `0` files for the four `DCLDE 2018` Atlantic deployments (`dclde/2018/audio/.../audio/` contains `/audio/` twice).
  2. In `scan.py` (`wat_bp_02` `s2854c_active` mode), added two `1.25 MB` probes directly inside every `S2854C` active 5-minute bin (`+60 s` and `+210 s`) in addition to the four uniform file-quarter probes, so brief active sperm-whale bouts do not fall between 9.4-minute quarter-file probes. No detection threshold, stopping rule, or scoring rule changed.
- **Note of 21:28 UTC, 26 December 2026 (Stage A recall audit; still zero surface-departure arrays computed, zero blind outcomes seen):**
  1. A Stage-A call-recall audit on the 15 known `T-3086` coda files of `hawaii_k_29` (call presence only, zero departure outcomes) showed that sparse `4 x 1.25 MB` (`1.6%` time coverage) 200 kHz probing caught only `2/15` (`13.3%`) coda files because brief Pacific coda bouts fall between 9.4-minute probe windows, whereas a `10 kHz` (`pipan_10`) 3-probe (`30 s` at `6, 18, 30 min`) -> full `37.5-min` block coda locator (ZERO echo, depth-line, or departure conditioning) caught **`15/15` (`100.0%`)** of those files.
  2. Upgraded Stage A (`scan.py` + `deployments.csv`): (a) for `wat_bp_02`, read `100%` of every `240 s` 200 kHz tile overlapping any `S2854C` active 5-min bin (`s2854c_full_bins`, ~1,030 tiles, zero blind probe gaps); (b) for all 17 continuous `PIPAN_200` deployments (`orders 6–22`, adding the remaining 8 continuous Kona deployments `hawaii_k_22, 23, 26, 27, 30, 01, 07, 09` as backup orders 15–22 with verified NCEI `z_inst` depths), locate candidate coda UTCs at 100% block coverage via `pipan_10` (`pipan10_to_200`, using exact `T-2639` `codas` + `tail > 0.12` with zero echo/depth-line/departure filtering) and verify every candidate coda at native `200 kHz` using our unchanged frozen Rules A–D (`core.py`). No scoring, blinding, or Stage-B departure rule changed.
- **Note of 22:34 UTC, 26 December 2026 (Stage A I/O optimization; still zero surface-departure arrays computed, zero blind outcomes seen):**
  1. Added native FLAC `SEEKTABLE` (`kind == 3`) direct byte-offset lookup to `core.py:head()` and `core.py:sound()` (verified bit-exact on DEV `phr_a_04`), eliminating binary-search HTTP round-trips on `PIPAN_200` FLACs.
  2. In `scan.py` (`pipan10_to_200` mode), verified each `10 kHz` candidate coda UTC on a tight `[-3, +6] s` native `200 kHz` window using the exact frozen Rules A–C (`C.clicks` + `C.groups` + `C.hint`) before opening full `240 s` tiles in Pass 1 / Pass 2, rejecting non-sperm-whale broadband/disk-write `10 kHz` false positives in seconds without altering detection rules or recall.
- **Note of 10:28 UTC, 27 December 2026 (after blind visual review, BEFORE unblinding `surface_cards/key.csv` or running `score.py`):**
  1. Completed all 22/22 deployments in `deployments.csv` (`0` errors; `220` calls, `30` encounters, `17` readable). Blinded visual review of all 47 call cards (`call01.png`–`call08.png`) kept `43` calls and struck out `4` continuous click-train / beam-sweep cards (`#4, #6, #20, #45`), leaving `16` verified encounters (`16/16` whole in Stage B; `call_words.txt` committed in `ebb674cd35` prior to Stage B).
  2. Blinded visual review of all 32 paired surface echograms (`surface01.png`–`surface06.png`, with zoomed upper crops of `#4`, `#11`, `#26` inspected strictly blind) scored `3` strictly `6–12 min` departures (`2` on `#4`, `1` on `#11`, `0` on the other 30 cards; `#26` showed a clear descent reaching `25 ms` by `7.2 min` at `~15.1 ms/min`, extrapolating to `~5.5–5.9 min`, scored `0` under Rule F's strict `6–12 min` and when-in-doubt rule). Committed `surface_words.txt` before opening `key.csv` or running `score.py`.
- **Note of 27 December 2026 (post-review clarification; zero code, data, or verdict changes):** In Section 6 above, `power.py` line 49 simulates the three-gate automated subset (`p_all <= 0.025`, `p_pre <= 0.05`, and `obs/exp_all >= 1.5`) without `p_since <= 0.05`, `p_eye <= 0.05`, or independent recount parity, so it is an upper bound on those three simulated automated gates rather than full-test power. The `71–91%` range at `3.0×` (`N = 75–90`) spans the two historical baselines (Pacific T-2994 `0.0505`/enc: `70.9–78.8%`, null FP `0.006–0.014`; Gulf T-2886 `0.0721`/enc: `85.8–91.2%`, null FP `0.011–0.018`), whereas the separate active-encounter regime (`0.100`/enc) gives `94.5–97.3%` (null FP `0.010–0.017`; [power.txt](power.txt)).


