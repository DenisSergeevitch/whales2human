# Plan Addendum · T-5029 (links frozen `T-5020` `plan.md` to PR `#5029`)

The frozen Commit 1 pre-registration (`d8f76414af`) carries the working ID `T-5020` inside [plan.md](plan.md). When opened on GitHub as PR `#5029`, the public track ID became **`T-5029`**. All frozen Commit 1 files (`plan.md`, `score.py`, `test_known.py`, `manifest.csv`) and frozen Commit 2 outputs (`results.csv`, `shift_profiles.json.gz`, `summary.json`, `recount.txt`) are preserved completely unchanged for auditability.

This addendum records the four post-review corrections requested on PR `#5029` and maps every code-vs-spec discrepancy to its corrected artifact.

## 1. Circular-shift fixes (`score.py:581–647` → `corrected_rescore.py`)
1. **Denominator/opportunity mismatch:** Frozen `score.py` computed observed counts over silent bouts only, while shifts evaluated *all* calls in the window (e.g., `G6_025` had `1` silent bout yet its frozen `Q1` shift profile reached `2` hits; same issue affected `Q2`). **Fix:** evaluate shift `0` unwrapped to freeze the exact eligible subset separately in forward and reverse directions, and shift *only* those frozen eligible calls (`max_shift_exceeds_obs_silent == 0`; `G6_025` max shifted hit `== 1`).
2. **Float truncation (`int(win_len) == 359`):** `23` windows (including `G6_187`, `359.9999999999999 s`) used `359` shifts instead of `360`. **Fix:** `n_shifts = int(round(win_len))` (`360` on every `360.0 s` window).
3. **Future-neighbor leakage in shifted `Q1` steady flags:** Frozen `_precompute_q1_steady_cs` computed steady flags using future neighbors across `cutoff = cz + 3.0 s`, while observed shift `0` truncated at `cutoff`. **Fix:** call the exact same `eval_call_forward()` (strictly truncating the pre-check click stream at `cutoff`) for shift `0` and all `359` alternatives.

## 2. HARP block-boundary audit (`fetch_harp_bounds.py` → `harp_coverage.csv`)
- **Gulf (`SRHGOM`):** Spot-check of `3` Rockhopper headers confirmed `0/3` contain a `harp` chunk (continuous files).
- **Pacific (`SPIPAN200`):** All `51/51` `.x.flac` headers contain a `harp` chunk parsed identically to `experiments/deep-callers/rests.py`. **`12/51` windows (`P6_001`–`P6_012`, all `hawaii_k_33`)** contain **`13–288 s` recorder rests every `75.0 s`** inside `[ws, we]` — including `P6_003` (`20201011_045806`, one of the three frozen Pacific `Q1` hits, with `13–14 s` rests at local `17.717, 92.717, 167.717, 242.717, 317.717 s`).
- **Exclusion & split-at-rest sensitivity:** The remaining **`39/51` Pacific windows (`P6_013`–`P6_051`)** have **`0` rests** anywhere in the file and form the primary HARP-clean Pacific set. Because every continuous `hawaii_k_33` block is only `75.0 s` long, **`0` sub-segments** meet the `>= 93 s` continuous span required for `45 s` pre + `3–30 s` post + `15 s` steady (`split_at_rest_surviving_bouts = 0`).

## 3. Code-vs-spec differences & waveform sensitivities (`spec_sensitivity.py`)
| Item | Frozen `score.py` | Written spec / corrected sensitivity | Verification & impact |
| --- | --- | --- | --- |
| Colour FFT window (`score.py:249–255`) | `peaks_dec * 4 - 128` | Centered `peaks_dec * 4 - 256` | `P6_025`: `2,055` frozen vs **`2,044`** centered primary clicks. Full `220`-window sensitivity: Gulf `Q1` `3/93` vs `5.52` (`-2.71 pp`, `p_shift=0.9668`), Pacific `2/19` vs `1.57` (`+2.27 pp`, `p_shift=0.5244`). |
| `Q2` waveform causality (`score.py:336–355`) | `mode="same"` FIR + centered noise blocks + offline peak picking | Strictly causal prefix detector (causal `mode="full"[:N]` FIR, trailing energy, backward-only noise floor, left-to-right refractory picker, causal FFT ending at peak) | `P6_025` prefix invariance `< 120.0 s`: **`full=414, prefix=414, exact_equal=True`**. Gulf `Q2` `12/87` vs `11.71` (`+0.34 pp`, `p_shift=0.5271`), Pacific `3/19` vs `1.57` (`+7.54 pp`, `p_shift=0.1860`). |
| `Q3` coda IPI collapse (`score.py:889`) | `20 ms` collapse on coda clicks | Uncollapsed coda peaks | **`0` paired bouts** in Gulf and **`0`** in Pacific across all centered-FFT `Q1` hits. |
| Pacific eye gate (`score.py:961–977`) | Returned `"PASS"` when `n_silent < 10` | **`"NOT_POWERED"`** when `n_silent < 10` | Pacific `eye` (`0/2` silent) now explicitly reports **`NOT_POWERED`**. |
| Default output dir | Required `--out-dir` | Fresh `tempfile.mkdtemp()` default | Both `corrected_rescore.py` and `spec_sensitivity.py` default to fresh temp dirs to prevent mixing cached runs. |

## 4. Row-count reconciliation (`559/100` vs `579/101`)
Cross-checked across all `232` windows (`0` mismatches):
- **`manifest.csv` `n_rows_in_win` (`559` Gulf, `100` Pacific):** counts rows belonging to **whole merged bouts** (`bouts_in`) inside `[ws + 45, we - 45]` (`201` Gulf bouts, `58` Pacific bouts — matching `results.csv` `n_bouts_in` identically).
- **`results.csv` `n_rows_in` (`579` Gulf, `101` Pacific):** counts **all individual rows** (`rows_in` used for `Q2`) inside `[ws + 45, we - 45]`, adding `20` rows across `8` Gulf windows (`G6_017 +1`, `G6_075 +1`, `G6_098 +1`, `G6_100 +5`, `G6_108 +7`, `G6_125 +1`, `G6_152 +3`, `G6_173 +1`) and `1` row in Pacific (`P6_041`) that belong to bouts straddling the `45 s` window edge.
