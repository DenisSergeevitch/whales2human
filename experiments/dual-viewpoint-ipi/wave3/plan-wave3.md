# Wave 3 Coverage-Completion Plan: Closing the per-ocean support gates (10→12+ Atlantic weeks, 36→40+ Pacific tracks) with identical frozen rules

Owner: `@rskvazh` · Agent: Antigravity (Gemini) · Frozen: `2026-12-26` (committed before downloading, screening, or processing any byte of any Wave 3 Stage-B recording).

## Exact Wave 1 + Wave 2 status before Wave 3 (preserved verbatim)

Under the unchanged frozen rules from commit `1728be289` and Wave 2 schedule commit `f098f6032`, **Combined Wave 2 standalone (`80/94 = 85.1%`, `22` weeks, `9` deployments, `p = 0.00020`, `LOWO = 84.0%`, `LODO = 83.3%`, `0/272` noise)** and **Combined Wave 1 + Wave 2 (`99/117 = 84.6%`, `24` weeks, `11` deployments, `p = 0.00020`, `LOWO = 82.2%`, `LODO = 83.8%`, `0/343` noise)** both passed every Rule 23 GO criterion (independently verified by `python3 -I check.py`, `max_diff = 0.00e+00`).

Individually, both oceans passed every accuracy, excess-over-decoy, permutation, LOWO, LODO, noise, and seabed-control requirement, missing Rule 23 **only** on sample-size support by a narrow margin:

| Panel (Wave 1 + Wave 2 combined) | Clear tracks | Active weeks | Deps | Primary match | Equal-week | Decoy (strat) | Excess | `p_perm` | LOWO / LODO | Support gap vs Rule 23 |
| --- | ---: | ---: | ---: | --- | ---: | --- | ---: | ---: | --- | --- |
| **Atlantic (`mbarc_onslowbay`)** | **81** (`>= 40` ✅) | **10** | 2 | **69/81 (85.2%)** | 87.8% | 11.6% (11.1%) | +73.6 pp | 0.0002 | 81.5% / 84.1% | **−2 weeks** (`10` vs `12`) |
| **Pacific (`mbarc_socal` + `mbarc_ps`)** | **36** | **14** (`>= 12` ✅) | 9 | **30/36 (83.3%)** | 92.7% | 14.1% (11.4%) | +69.3 pp | 0.0002 | 81.8% / 81.2% | **−4 tracks** (`36` vs `40`) |
| **Combined (Wave 1 + Wave 2)** | **117** ✅ | **24** ✅ | 11 | **99/117 (84.6%)** | 90.6% | 6.4% (6.7%) | +78.2 pp | 0.0002 | 82.2% / 83.8% | **PASS (GO)** |

## Outcome-blind Wave 3 schedule (`wave3/schedule.tsv`, `1,370` files)

Wave 3 adds **zero** rule or threshold changes and selects **zero** weeks based on prior outcomes:

1. **Atlantic Wave 3 (`101` files across `12` weeks — complete uncapped census of blind `MBARC Onslow Bay`):**
   - Every single remaining Stage-A passing file in `wave2/screen.tsv` that was excluded only by Wave 2's `cap = 8/week` (all `12` weeks with `> 8` hits included in full; none of these `101` files were downloaded or processed in Stage B). Completing these `101` files yields a `100%` uncapped census of all `3,368` blind `MBARC Onslow Bay` files (`27` blind ISO weeks), eliminating cap-truncation bias.
   - Stage-B cap: `--cap-atlantic 99` (process all `101` Stage-A passes).
2. **Pacific Wave 3 (`1,269` unseen blind files across `212` weeks and `11` deployments of `MBARC Point Sur`):**
   - Fresh deterministic stride of `6` evenly spaced unopened files per unique blind ISO week across all `212` blind ISO weeks of `mbarc_ps` (`0` overlap with Wave 1 or Wave 2 schedules; DEV weeks `2011-W25`, `2011-W26`, `2011-W48` strictly excluded).
   - Stage-B cap: `--cap-pacific 3` (identical to Wave 2).

## Pre-registered scoring and transparency rule

- **Exact command:**
  ```sh
  python3 experiments/dual-viewpoint-ipi/pipeline.py \
    --schedule experiments/dual-viewpoint-ipi/wave3/schedule.tsv \
    --out-dir experiments/dual-viewpoint-ipi/wave3 \
    --screen-workers 24 --proc-workers 8 \
    --cap-atlantic 99 --cap-pacific 3
  ```
- **Scoring & transparency:**
  - Wave 1 (`1728be289`), Wave 2 (`f098f6032`), Wave 3 standalone, and Full Blind Corpus (`Wave 1 + Wave 2 + Wave 3`, `0` duplicated Stage-B files) are all scored and reported side-by-side under exact unchanged Rule 23 (`score.py`) and verified independently with `python3 -I check.py`.
  - **Stop rule:** Wave 3 is the **final** blind wave regardless of outcome. If either ocean still misses Rule 23 support or any gate after Wave 3, report that ocean honestly as `INCONCLUSIVE` or `FAIL` without adding a Wave 4.
