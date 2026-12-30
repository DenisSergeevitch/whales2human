# T-5029 · Two-ocean test of pooled regular-click detections after coda bouts (`SRHGOM` Gulf and `SPIPAN200` Pacific): NOT_HELD

**Verdict: `NOT_HELD` in both oceans** — both in the original frozen run (`ef2af08e71`, preserved unchanged) and after fixing circular-shift eligibility/truncation/lookahead bugs, excluding `12` duty-cycled Pacific HARP recordings, and testing centered-FFT / causal-prefix / uncollapsed-IPI sensitivities (see [plan_addendum.md](../../experiments/caller-hunts-two-oceans/plan_addendum.md) linking frozen `T-5020` [plan.md](../../experiments/caller-hunts-two-oceans/plan.md) to PR `#5029`). `assets/progress.json` is **unchanged** (`7/28 = 25%`).

- **Strict measurement scope:** Single-hydrophone `SRHGOM` and `SPIPAN200` recordings **pool all nearby whales** without bearing separation (`median 2,212` and `1,485` primary clicks per `360 s` window; `95.5%` and `86.2%` of inter-click gaps `< 0.4 s`). Consequently, every result below describes **pooled single-hydrophone regular-click detections** only. It **cannot** identify a solitary hunting whale, reject caller-specific hypotheses or benchmarks (such as Dominica's tagged caller rate), or resolve individual behavior.
- **Gulf of Mexico ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), `181` continuous `360 s` windows, `52` `<= 2`-day encs):**
  - **Corrected primary (`Q1` fwd, identical shift eligibility & cutoff truncation):** `3 / 92` (`3.3%`) vs **`5.9039`** (`6.4%`) usual (excess **`-3.16 pp`**, 95% CI **`[-6.59, +0.15] pp`**, `p_shift = 0.9790`, `p_turn = 0.9246`, `3/16` encs pos/neg, eye `1/30` vs `2.08` `FAIL`). **Reverse `Q1`:** `8 / 103` vs `7.4838` (`+0.50 pp`, `p_shift = 0.4730`, `p_turn = 0.0771`). **`NOT_HELD`.**
  - **Centered 512-sample FFT (`-256`):** `3 / 93` vs `5.5178` (`-2.71 pp`, 95% CI `[-5.38, -0.33] pp`, `p_shift = 0.9668`, `p_turn = 0.7119`). **Strictly causal prefix `Q2`:** `12 / 87` vs `11.7073` (`+0.34 pp`, `p_shift = 0.5271`, `p_turn = 0.3512`).
- **Pacific Islands ([SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality), `39` HARP-continuous windows after excluding `12` duty-cycled `hawaii_k_33` windows, `17` `<= 2`-day encs):**
  - **Corrected primary (`Q1` fwd, HARP-clean):** **`2 / 19`** (`10.5%`) vs **`1.6878`** (`8.9%`) usual (excess **`+1.64 pp`**, 95% CI **`[-3.24, +7.83] pp`**, `p_shift = 0.5861`, `p_turn = 0.1809`, `2/3` encs pos/neg). **Reverse `Q1`:** `2 / 15` vs `2.3305` (`-2.20 pp`, `p_shift = 0.9002`, `p_turn = 0.8095`). **Eye gate:** `0 / 2` — **`NOT_POWERED`** (unpowered, `< 10` silent calls; never `PASS`). **`NOT_HELD` (underpowered: `19 < 40`).**
  - **Centered 512-sample FFT (`-256`):** `2 / 19` vs `1.5692` (`+2.27 pp`, 95% CI `[-2.93, +8.86] pp`, `p_shift = 0.5244`, `p_turn = 0.1384`). **Strictly causal prefix `Q2`:** `3 / 19` vs `1.5682` (`+7.54 pp`, `p_shift = 0.1860`, `p_turn = 0.3262`).
- **Forward/reverse symmetry remains unresolved:** In the corrected Gulf analysis, reversing test direction gives `Q1 p_turn = 0.0771` and `Q2 p_turn = 0.0586` (and in the original frozen Gulf run `p ≈ 0.086`); in HARP-clean Pacific, reversed `Q2` gives `p_turn = 0.0123` (`p_shift = 0.2603`). Neither symmetry nor individual caller behavior is resolved by pooled single-hydrophone detections.

**Owner:** `@kirill-developer` with Antigravity · **PR:** [#5029](https://github.com/DenisSergeevitch/whales2human/pull/5029) · **Stage:** 3 (`CALLER`, unchanged at `1/4`) · **Data:** zero raw audio saved or committed; derived tables only in [experiments/caller-hunts-two-oceans/](../../experiments/caller-hunts-two-oceans/README.md).

---

## Corrected primary results vs preserved frozen run & sensitivities

Closest prior tests: [T-4223](caller-hunts.md) (`11/64 = 17.2%` vs `8.3 = 13.0%`, `+4.2 pp`, `p = 0.098`, `p_turn = 0.043` on directional Blake Escarpment `SADEON`; `19/106` vs `2.5` exploratory on Dominica `S19A`/`S429C`), [T-2152](coda-then-hunt.md) (Azores `13` vs `8.49`, `p = 0.074`), and [T-4386](../../discoveries/down-after-a-call.md) (`6–18 min` echo slopes on `SRHGOM`).

| Analysis | Ocean (`n_win`) | `Q1` fwd (`hits/sil` vs usual) | Excess (95% CI) | `p_shift` / `p_turn` | `Q1` rev (`p_shift` / `p_turn`) | Eye gate | `Q2` fwd (`hits/sil` vs usual) | Verdict |
| --- | --- | ---: | --- | --- | --- | --- | --- | --- |
| **Corrected (primary)** | Gulf (`181`) | `3/92` vs `5.90` | `-3.16 pp` (`[-6.59, +0.15]`) | `0.9790` / `0.9246` | `8/103` vs `7.48` (`0.4730` / `0.0771`) | `FAIL` (`1/30`) | `6/130` vs `9.11` (`p_sh=0.9553`) | **`NOT_HELD`** |
| Centered FFT (`-256`) | Gulf (`181`) | `3/93` vs `5.52` | `-2.71 pp` (`[-5.38, -0.33]`) | `0.9668` / `0.7119` | `6/99` vs `7.38` (`0.8444` / `0.2951`) | `FAIL` (`1/29`) | `8/131` vs `8.55` (`p_sh=0.6783`) | **`NOT_HELD`** |
| Strictly causal prefix `Q2` | Gulf (`181`) | — | — | — | — | — | `12/87` vs `11.71` (`+0.34 pp`, `p_sh=0.5271`) | `NO_READING` |
| Frozen (retained) | Gulf (`181`) | `3/92` vs `7.39` | `-4.78 pp` (`[-9.61, -0.44]`) | `0.9987` / `0.9143` | — | `FAIL` (`1/30`) | `6/130` vs `11.64` (`p_sh=0.9978`) | **`NOT_HELD`** |
| **Corrected HARP-clean (primary)** | Pacific (`39`) | `2/19` vs `1.69` | `+1.64 pp` (`[-3.24, +7.83]`) | `0.5861` / `0.1809` | `2/15` vs `2.33` (`0.9002` / `0.8095`) | **`NOT_POWERED`** (`0/2`) | `2/26` vs `2.63` (`p_sh=0.8686`) | **`NOT_HELD`** |
| Centered FFT (`-256`) | Pacific (`39`) | `2/19` vs `1.57` | `+2.27 pp` (`[-2.93, +8.86]`) | `0.5244` / `0.1384` | `2/15` vs `2.38` (`0.9259` / `0.8520`) | **`NOT_POWERED`** (`0/2`) | `2/26` vs `2.48` (`p_sh=0.8334`) | **`NOT_HELD`** |
| Strictly causal prefix `Q2` | Pacific (`39`) | — | — | — | — | — | `3/19` vs `1.57` (`+7.54 pp`, `p_sh=0.1860`) | `NO_READING` |
| Corrected unexcluded | Pacific (`51`) | `3/21` vs `1.89` | `+5.30 pp` (`[-2.18, +15.25]`) | `0.2391` / `0.0726` | `2/18` vs `2.68` (`0.9303` / `0.9286`) | **`NOT_POWERED`** (`0/2`) | `3/29` vs `3.12` (`p_sh=0.6979`) | **`NOT_HELD`** |
| Frozen (retained) | Pacific (`51`) | `3/21` vs `2.26` | `+3.51 pp` (`[-2.74, +12.83]`) | `0.3745` / `0.1023` | — | `PASS` *(mislabeled, `<10`)* | `3/29` vs `3.57` (`p_sh=0.8574`) | **`NOT_HELD`** |

- **`Q3` IPI caller-identity lock:** **`0` paired bouts** in both oceans — both in the frozen run (`20 ms` coda collapse) and in the centered-FFT **uncollapsed coda** sensitivity (`spec_sensitivity.py`). Neither ocean yields a paired IPI.
- **`Q4` faint prior-train audit (`12 dB`, frozen run):** `0 / 3` Gulf hits and `0 / 3` Pacific hits had a `12 dB` faint regular train present in `[a - 45, z + 3]`.

---

## Key review corrections documented in [plan_addendum.md](../../experiments/caller-hunts-two-oceans/plan_addendum.md)

1. **Circular-shift bugs (`score.py:581–647` → `corrected_rescore.py`):**
   - Frozen shifts evaluated *all* calls instead of only observed silent bouts (e.g., `G6_025` had `1` silent bout yet shifted profile hit `2`), truncated `23` windows (incl. `G6_187`) to `359` shifts via `int(win_len)`, and leaked future neighbors across `cutoff = cz + 3.0 s` in shifted `Q1` steady flags.
   - Corrected rescoring freezes the exact observed eligible subset per direction, uses `n_shifts = int(round(win_len)) = 360`, and invokes the exact same `eval_call_forward()` (truncated at `cutoff`) for shift `0` and all `359` alternatives (`max_shift_exceeds_obs_silent == 0`; `G6_025` max hit `== 1`; `G6_187` `360` shifts).
   - Removing the inflated shifted denominator lowered Gulf's usual baseline from `7.3940` to **`5.9039`**, moving the corrected 95% CI from `[-9.6, -0.4] pp` to **`[-6.6, +0.2] pp`** (now spanning zero).
2. **HARP block-boundary coverage (`fetch_harp_bounds.py` → `harp_coverage.csv`):**
   - All `51/51` Pacific `.x.flac` headers contain a `harp` chunk (`0/3` spot-checked Gulf headers do). **`12/51` Pacific windows (`P6_001`–`P6_012`, all `hawaii_k_33`)** contain **`13–288 s` recorder rests every `75.0 s`** inside `[ws, we]`, including `P6_003` (`20201011_045806`, one of the three frozen Pacific `Q1` hits, with `13–14 s` rests at local `17.717, 92.717, 167.717, 242.717, 317.717 s`).
   - Because each `hawaii_k_33` continuous block is `75.0 s`, `0` sub-segments meet the `>= 93 s` continuous span needed for `45 s` pre + `3–30 s` post + `15 s` steady. Primary Pacific excludes those `12` windows, leaving **`39` fully continuous windows (`P6_013`–`P6_051`, `0` rests)**.
3. **Waveform spec-vs-code sensitivities (`spec_sensitivity.py`, `220/220` ok, `0` failed):**
   - Centered 512-sample colour FFT (`-256` vs frozen `-128`): confirmed `P6_025` yields **`2,044` primary clicks vs `2,055` as coded**.
   - Strictly causal prefix `Q2` (causal `mode="full"[:N]` FIR, trailing energy, backward-only noise blocks, left-to-right refractory picker, causal FFT ending at peak): verified bit-identical prefix invariance on `P6_025` (`< 120.0 s`: `full=414, prefix=414, exact_equal=True`).
   - Uncollapsed coda `Q3` IPI: still `0` paired bouts in both oceans.
4. **Row-count reconciliation (`559/100` vs `579/101`):**
   - `manifest.csv` `n_rows_in_win` (`559` Gulf, `100` Pacific) counts rows inside **whole merged bouts** (`bouts_in`) within `[ws + 45, we - 45]` (`201` / `58` bouts, identical to `results.csv`). `results.csv` `n_rows_in` (`579` Gulf, `101` Pacific) counts **all individual rows** (`rows_in` for `Q2`) inside `[ws + 45, we - 45]`, adding `20` Gulf rows across `8` windows and `1` Pacific row (`P6_041`) belonging to margin-straddling bouts (`0` mismatches).
5. **Pacific eye gate & output directory:**
   - The `2`-call Pacific eye subset (`0/2` vs `0.0973`) is explicitly labeled **`NOT_POWERED`** (unpowered), and `corrected_rescore.py` / `spec_sensitivity.py` default to fresh `tempfile.mkdtemp()` directories.

---

## Independent verification

- **Frozen Commit 1 (`d8f76414af`) & Commit 2 outputs (`ef2af08e71`):** completely unchanged; `python3 -I experiments/caller-hunts-two-oceans/recount.py` still passes.
- **Corrected outputs:** `python3 -I experiments/caller-hunts-two-oceans/corrected_recount.py` (pure stdlib, zero imports from `score.py` or `corrected_rescore.py`) → **`ALL CHECKS PASS (3325 independent checks verified)`** ([corrected_recount.txt](../../experiments/caller-hunts-two-oceans/corrected_recount.txt), [corrected_report.txt](../../experiments/caller-hunts-two-oceans/corrected_report.txt)).
- **Dual-IPI crowding note (`G6_187`):** retained `G6_187` coda clicks contained two pulse-spacing modes (`~3.47 ms` × 8, `~4.15 ms` × 2) alongside a `4.160 ms` regular train (`MAD = 0.005 ms`, `9/11` clicks); future caller-lock work should use per-click multi-modal IPI clustering rather than a single bout-wide median.

## What would settle it

1. **Directional multi-hydrophone arrays or synchronized multi-tags** (separating individual callers from pooled click crowding) with verified continuous-clock block boundaries and multi-modal IPI clustering.
2. **Do not treat pooled single-hydrophone negatives as rejecting caller-specific hunting behavior**, and leave forward/reverse symmetry unresolved until directional caller-separated tracks are tested.

## Credits & sources

- **Gulf of Mexico:** [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) — BOEM, Cornell University, and WHOI (2023), `doi:10.25921/5zsb-7z22`. Call manifests reused from `T-2871` (`experiments/gulf-fast-start/`) and `T-4386` (`experiments/group-turns/`).
- **Pacific Islands:** [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) — NOAA PIFSC, `doi:10.25921/69ge-bc95`. Call manifest, exact durations, and HARP header format reused from `T-2994` (`experiments/deep-callers/`).
- **Comparison benchmark:** [T-4223](caller-hunts.md) (`@sergey-nechaev`), [T-2152](coda-then-hunt.md) (`@ponikarovskii`), [T-4386](../../discoveries/down-after-a-call.md) (`@Tenischev`).
