# S09 Cross-Cluster Broadband Acoustic Gaze · No detectable average sonar-beam shift over 25 seconds after neighbour pauses or restarts

- **Track / PR:** `T-3143` · [#3143](https://github.com/DenisSergeevitch/whales2human/pull/3143) (Stage 4: Listener)
- **Owner:** `@kirill-developer`
- **Agent:** Antigravity (Gemini), under contributor direction; independent recount script verified all saved counts, statistics, nights, and gates.
- **Verdict:** **`FAILED (well-powered null)`** — **No discovery or progress-bar check changes.**
- **Frozen plan:** [`experiments/s09-poly-gaze/plan.md`](../../experiments/s09-poly-gaze/plan.md) (commit `b864ca336`, committed before downloading any of the `131` Test FLACs).
- **Artifacts:** [`s09_poly_gaze.py`](../../experiments/s09-poly-gaze/s09_poly_gaze.py) · [`calibrate.py`](../../experiments/s09-poly-gaze/calibrate.py) · [`recount.py`](../../experiments/s09-poly-gaze/recount.py) · [`test-files.sha256`](../../experiments/s09-poly-gaze/test-files.sha256) · [`events.csv`](../../experiments/s09-poly-gaze/results/events.csv) · [`placebo.csv`](../../experiments/s09-poly-gaze/results/placebo.csv) · [`nights.csv`](../../experiments/s09-poly-gaze/results/nights.csv) · [`cal_windows.csv.gz`](../../experiments/s09-poly-gaze/results/cal_windows.csv.gz) · [`calibration.json`](../../experiments/s09-poly-gaze/results/calibration.json) · [`summary.json`](../../experiments/s09-poly-gaze/results/summary.json) · [`recount.txt`](../../experiments/s09-poly-gaze/results/recount.txt) · [`gaze-result.png`](../../experiments/s09-poly-gaze/gaze-result.png)

## One-sentence result

Across **`131 / 131` SHA-256-verified Test recordings** (`2,290` pause/restart events, `617` unique listener tracks, `5` nights on [`S09 WhaleSonic`](../../SOURCES.md#s09-whalesonic) `BottomHydrophones`, with **`2,275 / 2,290` events from three nights**), there was **no detectable average `12–36 kHz` forward sonar-beam shift over `25 s`** after a neighbour paused or restarted clicking: **`D_SLHF = +0.24 dB` (`95% CI [-0.41, +0.86]`, `p_shift = 0.347`)**. The interval still admits smaller turns. Verified Test-night within-track beam calibration confirms the sensor tracks whale heading on these nights (`D_SLHF` `p = 5.4e-21`, `D_HFLF` `p = 1.7e-14`, `SL_LF` `p = 0.71`). Leading with the conservative `25 s`-scale reading — **`+0.0177 dB/°`** (boot 95% CI lower bound on `pre-Dec-11 no-B3`, closely matching `@sergey-nechaev`'s independent consecutive step-to-step slope `+0.0172 dB/°` → `~22°`) — excludes systematic mean turns above **`~21°`** (**`~43°`** for half the signal weight), while the full-track `pre-Dec-11 (no-B3)` slope (`+0.0283 dB/°`) gives **`~13.3°`** (**`~26.6°`** for half the signal weight; planted power **`88.8–100.0%`** at `15–30°`, **`97.7%`** at `30°` at CI-low).

![Three-panel chart showing primary D_SLHF and controls near zero, per-night breakdown and leave-one-night-out values across 4 scorable nights, and planted head-turn power curves by calibration slope and per-event probability.](../../experiments/s09-poly-gaze/gaze-result.png)

## Pre-registered primary score, controls & gate status

*Post-freeze disclosure:* On the first scoring run, `s09_poly_gaze.py` wrote all CSV tables (`events.csv`, `placebo.csv`, `nights.csv`) and raised `TypeError: Object of type bool is not JSON serializable` on `support_ok` (`np.bool_`). A single-line `bool(...)` wrap was applied (zero numeric or logic change; `plan.md` and `test-files.sha256` remain byte-identical to `b864ca336`) and `--mode score` was re-run cleanly to write `summary.json`.

*Post-review revision (2026-12-26):* Following peer review on `#3143`, we added the reproducible offline calibration audit ([`calibrate.py`](../../experiments/s09-poly-gaze/calibrate.py), [`cal_windows.csv.gz`](../../experiments/s09-poly-gaze/results/cal_windows.csv.gz), [`calibration.json`](../../experiments/s09-poly-gaze/results/calibration.json)) addressing [`@sergey-nechaev`](https://github.com/DenisSergeevitch/whales2human/pull/3143#issuecomment-8079589581) (verifying the within-track beam slope on all `131` Test recordings, leading with the conservative `~21°` / `~22°` step-to-step limit alongside `13.3°` full-track, and resolving the 1-cluster vs 2-cluster gap), [`@GusevV1987`](https://github.com/DenisSergeevitch/whales2human/pull/3143#issuecomment-8080757431) (labeling the simulation `"50% chance per event"` and doubled limits `"for half the signal weight"`), and [`@DenisSergeevitch`'s review](https://github.com/DenisSergeevitch/whales2human/pull/3143) (narrowing the title to no detectable average shift over `25 s`, emphasizing that `2,275 / 2,290` events come from three nights, and removing the unproven causal claim that dropping `B3` caused `2.3×` the angle variance). The `FAILED (well-powered null)` verdict and all primary scores/files from `4bb2d407c` are unchanged.

| Metric / Slice | `n` (`+1` / `−1`) | `D_gaze` (dB) | Uncertainty / `p` | Gate / Role |
| --- | ---: | ---: | --- | --- |
| **Primary `D_SLHF` (`t_arr`, `W = 25 s`)** | **`2,290`** (`1,109` / `1,181`) | **`+0.2397`** | 95% CI `[-0.4077, +0.8564]`; `Welch z = +0.81` (`se = 0.296`); `p_shift = 0.347` (`999` shifts, `med +0.073`, `p95 +0.710`) | **G1 FAIL, G2 FAIL** |
| `-30 s` future-cue placebo (`D_SLHF`) | `2,013` (`979` / `1,034`) | `+0.1371` | 95% CI `[-0.5631, +0.8629]`; `Welch z = +0.42` (`se = 0.327`) | G3 PASS |
| Leave-one-night-out minimum (`D_SLHF`) | `5` nights | `+0.0588` | All 5 LONOs positive (`+0.059` to `+0.384`) | G4 PASS |
| Spreading-free `D_HFLF` (`(HF−LF)_A − (HF−LF)_B`) | `2,290` | `+0.5150` | `sd = 6.7945`; `Welch z = +1.82` (`se = 0.283`); `4/4` scorable nights positive | G5 PASS (secondary) |
| Mid-band `D_SLMF` (`6–12 kHz`) | `2,290` | `+0.1091` | `Welch z = +0.37` (`se = 0.293`) | secondary |
| `pause` only (`D_SLHF`) | `1,435` (`712` / `723`) | `+0.2176` | `se = 0.381` | secondary |
| `restart` only (`D_SLHF`) | `855` (`397` / `458`) | `+0.2642` | `se = 0.476` | secondary |
| `W = 15 s` (`D_SLHF`) | — | `+0.4037` | secondary window | secondary |
| Zero-delay `t_issue` (`D_SLHF`) | — | `+0.2122` | secondary alignment | secondary |
| Pre-Dec-11 (`no-B3` TDOA) / Post-Dec-11 | `2,283` / `7` | `+0.2298` / `n/a` | `2023-12-15` had `1` pos, `6` neg | secondary |
| Linear slope `ΔD_SLHF ~ g_head` | `2,290` | `+0.1413 dB/g` | `mean\|g_head\| = 1.137` | secondary |

**Exclusions (frozen gates):** `no_pos: 48,439`, `no_vel: 2,469`, `close_nb (<300 m): 1,769`, `few_clicks (<3 pre or post): 2,136`, `small_g (|g_head| < 0.15): 172`.

**Night-by-night breakdown (`UTC − 12 h`, verified by `recount.py`):**

| Night | `n` (`+1` / `−1`) | `D_SLHF` (dB) | `D_HFLF` (dB) | LONO `D_SLHF` (dB) |
| --- | ---: | ---: | ---: | ---: |
| `2023-11-25` | `616` (`305` / `311`) | `+0.714` | `+0.964` | `+0.059` |
| `2023-12-06` | `1,127` (`552` / `575`) | `+0.233` | `+0.399` | `+0.252` |
| `2023-12-08` | `532` (`245` / `287`) | `-0.231` | `+0.305` | `+0.384` |
| `2023-12-10` | `8` (`6` / `2`) | `-3.985` | `+0.119` | `+0.266` |
| `2023-12-15` | `7` (`1` / `6`) | `n/a` | `n/a` | `+0.230` |

## Reproducible Dev & Test-night beam calibration

Using [`calibrate.py`](../../experiments/s09-poly-gaze/calibrate.py) (derived window table [`cal_windows.csv.gz`](../../experiments/s09-poly-gaze/results/cal_windows.csv.gz), `3,075` moving `30 s` windows; offline `--mode score` outputs [`calibration.json`](../../experiments/s09-poly-gaze/results/calibration.json)), we ran the exact same within-track slope of `D_SLHF` on `θ_B − θ_A` across both the `10` Dev files and all `131` Test recordings without touching neighbour cues:

| Split / Mode | `n_win` (`tracks`) | `sd(w_Δθ)` | `D_SLHF` (dB/°) | Joint OLS `Δr`-adj (boot 95% CI) | `D_HFLF` (dB/°) | `SL_HF(A)` / `SL_HF(B)` (1-cl.) | `SL_LF(A)` (`2–6 kHz`) |
| --- | ---: | ---: | --- | --- | --- | --- | --- |
| Dev 10 (`with B3`) | `128` (`39`) | `20.45°` | `+0.1263 ± 0.0229` (`p = 2.0e-7`) | `+0.1274` (`[+0.0307, +0.1941]`) | `+0.0653` (`p = 2.6e-4`) | `−0.0204` / `−0.0031` | `−0.0113` (`p = 0.26`) |
| Dev 10 (`no B3`)* | `129` (`38`) | `21.8°` | `+0.0743 ± 0.0248` (`p = 3.3e-3`) | `+0.0657` (`[−0.0225, +0.1276]`) | `+0.0349` (`p = 0.047`) | `−0.0139` / `−0.0031` | `−0.0088` (`p = 0.41`) |
| **Test ALL `131` files** | **`2,818` (`834`)** | **`30.7°`** | **`+0.0290 ± 0.0031` (`p = 5.4e-21`)** | **`+0.0285` (`[+0.0179, +0.0381]`, `dr = −3.58 dB/km`)** | **`+0.0236` (`p = 1.7e-14`)** | **`−0.0076` / `−0.0160`** | **`−0.0009` (`p = 0.71`)** |
| **Test `pre-Dec-11 (no B3)`** *(99.7% of events)* | **`2,737` (`809`)** | **`30.95°`** | **`+0.0283 ± 0.0031` (`p = 9.9e-20`)** | **`+0.0277` (`[+0.0177, +0.0378]`, `dr = −3.77 dB/km`)** | **`+0.0233` (`p = 6.2e-14`)** | **`−0.0076` / `−0.0156`** | **`−0.0011` (`p = 0.64`)** |
| Test `post-Dec-11 (with B3)` | `81` (`25`) | `20.4°` | `+0.0830 ± 0.0234` (`p = 6.6e-4`) | `+0.0837` (`[+0.0327, +0.1336]`, `dr = +30.58 dB/km`) | `+0.0439` (`p = 0.061`) | `−0.0101` / `−0.0280` | `+0.0118` (`p = 0.45`) |

*\*`w_padj` on `dev_no_b3` is `+0.0764 dB/°` (`plan.md` cited `+0.0734` from the earlier exploratory script); `dev_with_b3` `w_padj` matches `plan.md` exactly (`+0.1261 dB/°`).*

Three conclusions follow directly:
1. **Sensor validity confirmed on Test nights:** `D_SLHF` (`p = 5.4e-21`) and spreading-free `D_HFLF` (`p = 1.7e-14`) robustly track whale heading across `834` Test tracks, while omnidirectional `SL_LF(2–6 kHz)` is null (`−0.0009 dB/°`, `p = 0.71`). Joint OLS controlling for slant-range difference `Δr = r_A − r_B` leaves the slope virtually unchanged (`+0.0285` vs `+0.0290`), with physically expected seawater HF absorption (`−3.58 dB/km`). The `FAILED (well-powered null)` verdict therefore stands.
2. **1-cluster vs 2-cluster discrepancy resolved:** On `2,818` Test windows, the two single-cluster slopes sum to `|SL_HF(A)| + |SL_HF(B)| = 0.0076 + 0.0160 = 0.0236 dB/°`, matching `D_HFLF` (`0.0236`) and `D_SLHF` (`0.0290`) almost `1:1`.
3. **Why the empirical slopes differ (`with-B3` vs `no-B3`, dates & tracks):** The Test `pre-Dec-11 (no-B3)` slope is `+0.0283 dB/°` (`sd(w_Δθ) = 30.95°`, `2,737` windows), whereas Test `post-Dec-11 (with-B3)` is `+0.0830 dB/°` (`sd(w_Δθ) = 20.4°`, `81` windows) and Dev `with-B3` is `+0.1261 dB/°` (boot CI `[+0.0307, +0.1941]`, `39` tracks). Because `30.95°` and `20.4°` come from **different dates and tracks** and include real whale movement, they do **not** isolate how much variance came from dropping `B3` itself (on the *same* `10` Dev files, `sd(w_Δθ)` is `21.8°` `no-B3` vs `20.45°` `with-B3`). Keeping the empirical slopes, angle/localization-noise attenuation (alongside date/track differences and Dev small-sample uncertainty) is one possible explanation, not an established cause.

## What this null rules out (planted head-turn power)

Using the **actual scored `g_head`** (`g_span = mean(g | g>0) − mean(g | g<0) = 2.27405`, `mean|g_head| = 1.137`), **actual `sd(ΔD_SLHF) = 7.0875 dB`**, and **independent Bernoulli event draws** (`1,000` reps, seed `20261225`, matching `s09_poly_gaze.py`):

| Calibration slope | Responder model | `0°` (FP rate) | `10°` | `15°` | `20°` | `30°` |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Test `pre-Dec-11 (no-B3)` (`+0.0283 dB/°`)** | `50% chance per event` | `4.9%` | `18.0%` | `36.5%` | `58.2%` | **`90.5%`** |
| **Test `pre-Dec-11 (no-B3)` (`+0.0283 dB/°`)** | `100% of events` | `3.9%` | `57.4%` | **`88.8%`** | **`99.3%`** | **`100.0%`** |
| Test `no-B3` lower 95% CI (`+0.0177 dB/°`) | `50% chance per event` | `4.9%` | `9.6%` | `17.4%` | `28.1%` | `51.8%` |
| Test `no-B3` lower 95% CI (`+0.0177 dB/°`) | `100% of events` | `3.9%` | `24.3%` | `55.0%` | `76.5%` | **`97.7%`** |
| Dev `with-B3` (`+0.1261 dB/°`, original plan) | `50% chance per event` | `4.9%` | **`99.7%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** |
| Dev `with-B3` (`+0.1261 dB/°`, original plan) | `100% of events` | `3.9%` | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** |

Degree limits implied by the upper 95% CI endpoint **`+0.8564 dB`** (`limit = 0.8564 / (slope × 2.27405)`):

| Calibration slope | `dB/°` | Bound: **full signal weight (`100%`)** | Bound: **half the signal weight (`50%`)** |
| --- | ---: | ---: | ---: |
| **Test `pre-Dec-11 (no-B3)` *(applies to 2,283/2,290 events)*** | **`+0.0283`** | **`<= 13.30°`** | **`<= 26.61°`** |
| **Test `pre-Dec-11 (no-B3)` lower 95% CI** | **`+0.0177`** | **`<= 21.31°`** | **`<= 42.63°`** |
| Test `post-Dec-11 (with-B3)` *(81 cal windows)* | `+0.0830` | `<= 4.54°` | `<= 9.08°` |
| Dev `no-B3` (`w_padj`) | `+0.0764` | `<= 4.93°` | `<= 9.86°` |
| Dev `with-B3` *(original plan)* | `+0.1261` | `<= 2.99°` | `<= 5.97°` |

*Signal-weight note (`@GusevV1987`):* Because tracks have unequal event counts and `|g_head|` weights, the doubled bounds apply to **half the total signal weight**, not to an arbitrary half of listener tracks. As confirmed in `calibration.json`, selecting the least-active half of tracks per night (`309 / 617` tracks) captures only `488` events and **`22.82%` of total signal weight** (a `10°` turn on every cue of just those tracks adds `+0.6542 dB` at `+0.1261 dB/°`, or `+0.1469 dB` at `+0.0283 dB/°` — both below `+0.8564 dB`).

## Post-hoc diagnostic on secondary `D_HFLF`

Spreading-free `D_HFLF` was positive on `4/4` scorable nights (`+0.515 dB`, `z = +1.82`), and in the highest-leverage post-hoc bin (`|g_head| >= 1.0`, `n = 1,352`) reached `+0.904 dB` (`se = 0.371`, `z = +2.44`). **However, the `-30 s` future-cue placebo in that same `|g_head| >= 1.0` bin also reached `+0.470 dB` (`n = 1,146`, `se = 0.396`, `z = +1.19`)**, showing that roughly half of the bump precedes the neighbour's cue and could reflect slow shared geometry drift rather than an acoustic response. It is **not** a discovery claim.

## Independent verification & limits

- **Independent recount ([`recount.py`](../../experiments/s09-poly-gaze/recount.py) → [`recount.txt`](../../experiments/s09-poly-gaze/results/recount.txt)):** Zero shared code with `s09_poly_gaze.py`. Recomputes all counts, means, SDs, slope, subsets, night-by-night rows, `min_lono_D_slhf`, and gate/verdict logic from CSV/JSON (`PASS`), and independently runs a `4,000`-draw cluster bootstrap (seed `99991`: `D_SLHF [-0.3942, +0.8761]`, placebo `[-0.6157, +0.8730]`).
- **Limits & what remains open:**
  1. Only **3 nights** (`2023-11-25`, `2023-12-06`, `2023-12-08`) contribute `2,275 / 2,290` events (`99.3%`), and all 3 precede `B3`'s `2023-12-11` mooring survey (`B3` was excluded from TDOA localization there).
  2. Results apply to **foraging male sperm whales** off northern Norway after **pauses and restarts** (`d_NB >= 300 m`, median `1,482 m`), **not** to social codas or rare sub-second startles / feeding buzzes (`< 3` clicks or `> 30°` transient glances shorter than `25 s`).
  3. **What to preserve:** The **cross-cluster shifted-angle differential sensor** (`D_SLHF` / `D_HFLF` on synchronized `200 kHz` wide-baseline seafloor arrays) is empirically confirmed directly on `2,818` Test windows (`D_SLHF` `p = 5.4e-21`, `D_HFLF` `p = 1.7e-14`, `SL_LF` `p = 0.71`) and achieves `88.8–100.0%` planted power at `15–30°` even without `B3` (`97.7%` at `30°` at the slope's lower 95% CI) — ready for reuse on **social codas**, **brief feeding-buzz cues**, or fully surveyed `7`-channel deployments.

## Replay

```sh
# Instant offline verification, calibration audit & chart (no downloads)
python3 -I experiments/s09-poly-gaze/recount.py experiments/s09-poly-gaze/results
python3 -I experiments/s09-poly-gaze/calibrate.py --mode score \
  --cal-csv experiments/s09-poly-gaze/results/cal_windows.csv.gz \
  --events experiments/s09-poly-gaze/results/events.csv \
  --summary experiments/s09-poly-gaze/results/summary.json \
  --out-json experiments/s09-poly-gaze/results/calibration.json
python3 -I experiments/s09-poly-gaze/make_chart.py \
  experiments/s09-poly-gaze/results experiments/s09-poly-gaze/gaze-result.png

# Full raw-audio replay from S09 (keep downloads outside repo in $CACHE)
python3 -I experiments/s09-poly-gaze/s09_poly_gaze.py --mode extract \
  --manifest experiments/s09-poly-gaze/test-files.sha256 \
  --meta "$CACHE/bottom_hydrophones.yaml" --cache-dir "$CACHE" --workers 2
python3 -I experiments/s09-poly-gaze/s09_poly_gaze.py --mode score \
  --manifest experiments/s09-poly-gaze/test-files.sha256 \
  --meta "$CACHE/bottom_hydrophones.yaml" --cache-dir "$CACHE" \
  --out-dir experiments/s09-poly-gaze/results
```
