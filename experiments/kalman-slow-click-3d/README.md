# Disposable Causal 3D Micro-Kalman `LISTENER` Test on `S-AEONL` (`2022+2024`)

Pre-registered test (`T-5054`) asking whether hunting sperm whales change **vertical course** (`Δv_el_kf`, `Q1`) or make a **prompt 30-second horizontal turn** (`Z_pr30`, `Q2`) after another male begins slow clicks, using disposable strictly causal forward-only 3D micro-Kalman trackers (`TRIZ P26 + P27 + P34`) and core-disjoint within-recording bout-free controls (`CTRL`).

- **Frozen Commit 1 (before reading any `2022`/`2024` audio):** `4d378c0ab3` — [plan.md](plan.md), [build_manifest.py](build_manifest.py), [manifest.csv](manifest.csv) (`SHA-256 = b2f546e3...`, `895` rows: `493 BOUT + 402 CTRL`, `55` ISO weeks), [manifest_pin.txt](manifest_pin.txt) *(renamed from `manifest.sha256` to avoid a self-pin false positive in `tools/check_pr_hygiene.py`; exact same SHA-256 content)*, [score.py](score.py), [test_known.py](test_known.py) (`5/5 PASS`).
- **Report:** [kalman-slow-click-3d.md](../../theories/failed/kalman-slow-click-3d.md).
- **Derived outputs (zero raw audio or source rows):**
  - `tracks.csv`: `647` causal pre-onset listener streams (`265` active, `259` prompt) across `895/895` manifest slices (`0` failed).
  - `summary.json` & `results.txt`: full Bonferroni week-cluster bootstrap CIs, p-values, season splits, and `S1`/`S2`/`S3` metrics.
  - `recount.py` & `recount.txt`: independent pure-stdlib zero-shared-code verification (`ALL CHECKS PASS (122 independent checks verified)`).
  - `audit_limits.py` & `audit_limits.txt`: review-limit & sensitivity audit (`>= 90 s` onset & post-end silence recounts, `125 s` slice disjointness, retrospective `caller_az` counts/timing subset, and equal-weighted `51` paired-recording sensitivity).

## Review sensitivities (frozen outputs retained)

- `1b` (`>= 90 s` post-end silence, `nB/nC = 128/129` `Q1`, `125/126` `Q2`): `Q1 = -0.0055°/min` (`p = 0.9758`), `Q2 = +0.1546` (`p = 0.0540`).
- `1c` (`1b` + disjoint full `125 s` slices, `128/92` `Q1`, `125/90` `Q2`): `Q1 = +0.0849°/min` (`p = 0.7143`), `Q2 = +0.1903` (`p = 0.0510`).
- Equal-weighted `51` paired recordings: `Q1 = +0.4641°/min` (`97.5%` CI `[-0.3899, +1.2783]`, `p = 0.2249`), `Q2 = +0.2152` (`[-0.0083, +0.4803]`, `p = 0.0385`).
- Forward filtering is conditional on retrospective `caller_az` (`394/493` bouts extend past `+32 s`; `269/402` controls precede their reference bout) and post-onset track survival. See [theories/failed/kalman-slow-click-3d.md](../../theories/failed/kalman-slow-click-3d.md#review-sensitivities--limits).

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
