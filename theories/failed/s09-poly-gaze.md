# S09 Cross-Cluster Broadband Acoustic Gaze · Hunting sperm whales do not swing their sonar beam toward a neighbour that pauses or restarts clicking

- **Track / PR:** `T-3143` · [#3143](https://github.com/DenisSergeevitch/whales2human/pull/3143) (Stage 4: Listener)
- **Owner:** `@kirill-developer`
- **Agent:** Antigravity (Gemini), under contributor direction; independent recount script verified all saved counts, statistics, nights, and gates.
- **Verdict:** **`FAILED (well-powered null)`** — **No discovery or progress-bar check changes.**
- **Frozen plan:** [`experiments/s09-poly-gaze/plan.md`](../../experiments/s09-poly-gaze/plan.md) (commit `b864ca336`, committed before downloading any of the `131` Test FLACs).
- **Artifacts:** [`s09_poly_gaze.py`](../../experiments/s09-poly-gaze/s09_poly_gaze.py) · [`recount.py`](../../experiments/s09-poly-gaze/recount.py) · [`test-files.sha256`](../../experiments/s09-poly-gaze/test-files.sha256) · [`events.csv`](../../experiments/s09-poly-gaze/results/events.csv) · [`placebo.csv`](../../experiments/s09-poly-gaze/results/placebo.csv) · [`nights.csv`](../../experiments/s09-poly-gaze/results/nights.csv) · [`summary.json`](../../experiments/s09-poly-gaze/results/summary.json) · [`recount.txt`](../../experiments/s09-poly-gaze/results/recount.txt) · [`gaze-result.png`](../../experiments/s09-poly-gaze/gaze-result.png)

## One-sentence result

Across **`131 / 131` SHA-256-verified Test recordings** (`2,290` pause/restart events, `617` unique listener tracks, `5` nights on [`S09 WhaleSonic`](../../SOURCES.md#s09-whalesonic) `BottomHydrophones`), hunting male sperm whales did **not** measurably swing their `12–36 kHz` forward sonar beam toward a neighbour within `25 s` of the neighbour pausing or restarting clicking: **`D_SLHF = +0.24 dB` (`95% CI [-0.41, +0.86]`, `p_shift = 0.347`)**, tightly excluding systematic turns larger than **`~3.0°`** (or **`~5.1°`** under the conservative `no-B3` dev slope; **`100.0%` planted power** at `10°`, `15°`, `20°`, and `30°`).

![Three-panel chart showing primary D_SLHF and controls near zero, per-night breakdown and leave-one-night-out values across 4 scorable nights, and 100% planted head-turn power from 10 to 30 degrees.](../../experiments/s09-poly-gaze/gaze-result.png)

## Pre-registered primary score, controls & gate status

*Post-freeze disclosure:* On the first scoring run, `s09_poly_gaze.py` wrote all CSV tables (`events.csv`, `placebo.csv`, `nights.csv`) and raised `TypeError: Object of type bool is not JSON serializable` on `support_ok` (`np.bool_`). A single-line `bool(...)` wrap was applied (zero numeric or logic change; `plan.md` and `test-files.sha256` remain byte-identical to `b864ca336`) and `--mode score` was re-run cleanly to write `summary.json`.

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

## What this null rules out (planted head-turn power)

Using the **actual scored `g_head`** (`mean|g_head| = 1.137`, `median = 1.138`, `p75 = 1.482`), **actual `sd(ΔD_SLHF) = 7.0875 dB`**, and the dev-calibrated slope **`+0.1261 dB/deg`** (`1,000` reps):

| Responder share | `0°` (FP rate) | `10°` | `15°` | `20°` | `30°` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `50%` of whales turn | `5.5%` | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** |
| `100%` of whales turn | `4.3%` | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** |

- Upper 95% bound **`+0.8564 dB`** excludes a mean head turn larger than **`2.99°`** (`5.97°` if only half of listeners turn) using the full dev slope `+0.1261 dB/deg`, or **`5.13°`** (`10.26°` if half turn) using the conservative `no-B3` dev slope `+0.0734 dB/deg`.

## Post-hoc diagnostic on secondary `D_HFLF`

Spreading-free `D_HFLF` was positive on `4/4` scorable nights (`+0.515 dB`, `z = +1.82`), and in the highest-leverage post-hoc bin (`|g_head| >= 1.0`, `n = 1,352`) reached `+0.904 dB` (`se = 0.371`, `z = +2.44`). **However, the `-30 s` future-cue placebo in that same `|g_head| >= 1.0` bin also reached `+0.470 dB` (`n = 1,146`, `se = 0.396`, `z = +1.19`)**, showing that roughly half of the bump precedes the neighbour's cue and could reflect slow shared geometry drift rather than an acoustic response. It is **not** a discovery claim.

## Independent verification & limits

- **Independent recount ([`recount.py`](../../experiments/s09-poly-gaze/recount.py) → [`recount.txt`](../../experiments/s09-poly-gaze/results/recount.txt)):** Zero shared code with `s09_poly_gaze.py`. Recomputes all counts, means, SDs, slope, subsets, night-by-night rows, `min_lono_D_slhf`, and gate/verdict logic from CSV/JSON (`PASS`), and independently runs a `4,000`-draw cluster bootstrap (seed `99991`: `D_SLHF [-0.3942, +0.8761]`, placebo `[-0.6157, +0.8730]`).
- **Limits & what remains open:**
  1. Only **3 nights** (`2023-11-25`, `2023-12-06`, `2023-12-08`) contribute `2,275 / 2,290` events (`99.3%`), and all 3 precede `B3`'s `2023-12-11` mooring survey (`B3` was excluded from TDOA localization there).
  2. Results apply to **foraging male sperm whales** off northern Norway after **pauses and restarts** (`d_NB >= 300 m`, median `1,482 m`), **not** to social codas or rare sub-second startles / feeding buzzes (`< 3` clicks or `> 30°` transient glances shorter than `25 s`).
  3. **What to preserve:** The **cross-cluster shifted-angle differential sensor** (`D_SLHF` / `D_HFLF` on synchronized `200 kHz` wide-baseline seafloor arrays) is empirically calibrated on `S09` dev (`p = 2.6e-7`, **`6.9×`** the angular SNR of single-cluster `2–6 kHz` audio) and achieves `100.0%` planted power at `10–30°` — ready for reuse on **social codas** or **brief feeding-buzz cues** once a simultaneous multi-cluster broadband array records them.

## Replay

```sh
# Instant offline verification & chart (no downloads)
python3 -I experiments/s09-poly-gaze/recount.py experiments/s09-poly-gaze/results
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
