# T-5692 · Do hunting sperm whales steer toward or away from a male slow-click bout onset across Atlantic sites?

**Verdict: `NOT_SUPPORTED`.** Across `165` `(slow-click bout onset, simultaneously tracked paced hunting whale)` pairs spanning `101` `(recorder, day)` clusters and `6` calibrated Atlantic seafloor sites (`experiments/whale-minutes/`, `T-2986`), hunting sperm whales (`15° <= sep(t) <= 165°` from the slow-click caller) show **no statistically significant steering acceleration toward or away from the caller** in the minute after bout onset relative to their own pre-onset angular drift (`cluster mean delta_steer = -0.1229 deg/min`, `95% CI [-0.3458, +0.0796]`, two-sided sign-flip `p = 0.2728`, `45/101` clusters positive), nor any change in unsigned turn rate (`delta_abs_turn = +0.0117 deg/min`, `p = 0.8677`).

Owner: @kviz781 · PR: [#5692](https://github.com/DenisSergeevitch/whales2human/pull/5692) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-slow-click-onset-steering/plan.md)

## Why this test matters

`T-2038` ([slow-click-listeners.md](../../discoveries/slow-click-listeners.md)) and `T-3626` ([steering-onset.md](../current/steering-onset.md)) tested whether hunting whales steer toward a slow-clicking male at the Northeast Channel (`AEON`) alone and left a **post-onset change in drift** explicitly open (`only 31 pairs` with complete earlier and later windows). Expanding to all 6 Atlantic sites in the calibrated `T-2986` tables (`165` pairs across `101` `(recorder, day)` clusters) with a handedness-invariant angular-separation acceleration metric (`delta_steer`, invariant to `#3158` bearing reversals and bounded away from `0°`/`180°`) tightly bounds any average post-onset steering shift to within `[-0.35, +0.08] deg/min`.

## Results

| Slice | Pairs | Clusters | Sites | Cluster `delta_steer` (`deg/min`) | 95% CI | `p_steer` | Pos clusters | `delta_abs_turn` (`deg/min`) | `p_turn` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| **P1 (all paced, `15°–165°`)** | 165 | 101 | 6 | -0.1229 | `[-0.3458, +0.0796]` | 0.2728 | 45/101 | +0.0117 | 0.8677 |
| **G1 (confirmed `sperm` days)** | 161 | 98 | 5 | -0.1313 | `[-0.3457, +0.0793]` | 0.2455 | 43/98 | +0.0004 | 0.9961 |
| **G2 (clear bouts `>=7` clicks, `scatter<=0.15`)** | 119 | 78 | 5 | -0.0957 | `[-0.3767, +0.1731]` | 0.5169 | 35/78 | -0.0541 | 0.5171 |
| **G3 (mid-angle `45°–135°`)** | 86 | 61 | 5 | -0.1776 | `[-0.4497, +0.0708]` | 0.2038 | 26/61 | -0.0169 | 0.8581 |
| **G4 (by Atlantic site)** | 165 | 6 | 6 | -0.2020 | `[-0.5819, +0.2000]` | 0.4058 | 2/6 | +0.4020 | 0.0601 |

- **Data integrity:** `days.csv` SHA-256 `9f1f97a08cf1c7fa…`, 128 `.csv.gz` tables manifest SHA-256 `2f97f9944ce455a0…`.
- **Independent verification:** `check.py` (independent reimplementation, zero shared imports) matched `CHECK_PASS max_diff=1.033e-14`.

## Strongest limitation and next decisive test

- **Limitation:** Single-lander bearings cannot measure true 3D caller–listener distance or detect silent/resting listeners, and one-minute bearing bins cannot resolve rapid (< 30 s) transient body turns.
- **Next decisive test:** Multi-animal biologging tags (simultaneous depth, magnetometer heading, and acoustic arrival time on both caller and listener) near slow-clicking males, or synchronized two-array deployments that localize both animals in 3D during discrete slow-click or coda events.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-slow-click-onset-steering/score.py --self-test
python3 experiments/sadeon-slow-click-onset-steering/score.py --json-out "$D/out.json"
python3 experiments/sadeon-slow-click-onset-steering/check.py --json-in "$D/out.json"
```
