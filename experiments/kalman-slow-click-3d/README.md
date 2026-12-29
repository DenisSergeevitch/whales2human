# Disposable Causal 3D Micro-Kalman `LISTENER` Test on `S-AEONL` (`2022+2024`)

Pre-registered test (`T-5054`) asking whether hunting sperm whales change **vertical course** (`Δv_el_kf`, `Q1`) or make a **prompt 30-second horizontal turn** (`Z_pr30`, `Q2`) after another male begins slow clicks, using disposable strictly causal forward-only 3D micro-Kalman trackers (`TRIZ P26 + P27 + P34`) and strictly disjoint within-recording bout-free controls (`CTRL`).

- **Frozen Commit 1 (before reading any `2022`/`2024` audio):** `4d378c0ab3` — [plan.md](plan.md), [build_manifest.py](build_manifest.py), [manifest.csv](manifest.csv) (`SHA-256 = b2f546e3...`, `895` rows: `493 BOUT + 402 CTRL`, `55` ISO weeks), [manifest_pin.txt](manifest_pin.txt) *(renamed from `manifest.sha256` to avoid a self-pin false positive in `tools/check_pr_hygiene.py`; exact same SHA-256 content)*, [score.py](score.py), [test_known.py](test_known.py) (`5/5 PASS`).
- **Report:** [kalman-slow-click-3d.md](../../theories/failed/kalman-slow-click-3d.md).
- **Derived outputs (zero raw audio or source rows):**
  - `tracks.csv`: `647` causal pre-onset listener streams (`265` active, `259` prompt) across `895/895` manifest slices (`0` failed).
  - `summary.json` & `results.txt`: full Bonferroni week-cluster bootstrap CIs, p-values, season splits, and `S1`/`S2`/`S3` metrics.
  - `recount.py` & `recount.txt`: independent pure-stdlib zero-shared-code verification (`ALL CHECKS PASS (122 independent checks verified)`).

## Headline summary

| Gate | Metric | `BOUT` | `CTRL` | Contrast (`BOUT − CTRL`) | `97.5%` Bonf. CI | `p` | `2022` / `2024` | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **`Q1`** | `Δv_el_kf` (`°/min`) | `136` (`+0.2796`) | `129` (`+0.1683`) | **`+0.1114`** | `[-0.5365, +0.6563]` | `0.6588` | `-0.1272` / `+0.4150` | **`NOT_HELD`** |
| **`Q2`** | `Z_pr30` (signed) | `133` (`+0.1092`) | `126` (`-0.0541`) | **`+0.1632`** | `[-0.0119, +0.3745]` | `0.0410` | `+0.3091` / `-0.0341` | **`NOT_HELD`** |

## Replay

Python 3.11+ (`numpy`, `scipy`, `ffmpeg` required only for full streaming; pure stdlib for `recount.py`). Run from repository root.

```sh
# 1. Verify pins, 5 synthetic unit tests, and independent stdlib recount (offline)
python3 experiments/kalman-slow-click-3d/score.py --verify-pins
python3 experiments/kalman-slow-click-3d/test_known.py
python3 -I experiments/kalman-slow-click-3d/recount.py

# 2. Full streaming replay of all 895 frozen 2022+2024 slices (into RAM, zero audio saved)
d=$(mktemp -d)
python3 experiments/kalman-slow-click-3d/score.py --run --out "$d" --workers 4
```
