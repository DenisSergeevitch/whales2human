# Experiment: `cross-whale-click-level-following`

Tests whether one foraging sperm whale's minute-to-minute received click-level change ($\Delta L_A(m) = \text{loud}_A(m) - \text{loud}_A(m-1)$) predicts a simultaneously hunting neighbor's next-minute click-level change ($\Delta L_B(m+1) = \text{loud}_B(m+1) - \text{loud}_B(m)$) beyond $B$'s own prior level $L_B(m)$ and prior change $\Delta L_B(m)$.

## Verdict

**`INCONCLUSIVE`** — Equal-date leave-one-day-out (LODO) out-of-sample MSE gain is positive and clears both null controls (`+0.011135 dB^2`, `+0.1296%`, 95% date-bootstrap CI `[+0.0054%, +0.2552%]`; within-date shuffle `p = 0.0120`; circular minute-shift `p = 0.0040`; heard past beats unheard future `+0.1856%` vs `+0.0619%`), but it sits well below the pre-registered `+0.50%` minimum useful effect, vanishes at wider angular separations (`>= 45°`: `-0.0599%`) and on the 3D-distance-resolved subset (`-0.0151%`), and planted-signal calibration has `59%` power at $\beta = 0.10$ (below the `80%` threshold required for a formal `NOT_SUPPORTED` ruling) while decisively ruling out $\beta \ge 0.15$ (`93%` power).

## Frozen Pre-Registration

- [`plan.md`](plan.md) — committed before running `score.py` or `check.py` (Commit 1 SHA: `3df1d100b056ce8d1fa52361c71a23cb4f66ab86`).

## Inputs

All inputs are committed locally under `experiments/whale-minutes/` (`SADEON` + `S-AEON`, 32 deployments across 9 sites, 2017–2025; derived tables by `@lemonleks`, `#2986`, using tracking methods by `@abarsegov`, from ADEON/AEON bottom-lander archives by UNH, JASCO Applied Sciences, and NOAA NCEI, `doi:10.25921/0ysj-0c90`). No external downloads are required. `check.py` verifies all `98` input file SHA-256 digests against `results.json`.

## Replay & Independent Verification

Run from the repository root with isolated Python (`-I`, standard library only):

```bash
python3 -I experiments/cross-whale-click-level-following/score.py
python3 -I experiments/cross-whale-click-level-following/check.py
```

### Expected Summary Outputs

| Metric | Expected value |
| --- | --- |
| Scored pair-minutes ($N$) | `30,997` across `385` UTC dates, `26` recorders, `8` sites |
| Primary equal-date LODO MSE gain | `+0.011135 dB^2` (`+0.1296%`) |
| 95% date-bootstrap CI (`B = 2,000`) | `[+0.000450, +0.022855] dB^2` (`[+0.0054%, +0.2552%]`) |
| Pooled LODO MSE gain | `+0.001543 dB^2` (`+0.0196%`) |
| Full-sample slope $\beta_{\Delta L_A}$ | `+0.014484` |
| Within-date shuffle (`N = 500`) | `p_upper = 0.0120` (`check.py` independent seed `N = 200`: `p_upper = 0.0249`) |
| Circular minute-shift (`N = 500`) | `p_upper = 0.0040` |
| Unheard future mirror (`N = 18,169`, `D = 315`) | Past `+0.1856%` vs. future `+0.0619%` (`past_beats_future = True`) |
| `S5a` (`15°–45°`) vs. `S5b` (`>= 45°`) | `+0.2317%` vs. `-0.0599%` |
| Planted-signal power (`beta = 0.10` / `0.15`) | `59.0%` / `93.0%` (`0` failed draws) |
| Independent verification (`check.py`) | `160/160` PASS (`max_abs_diff = 2.542e-13`, tol `1.0e-10`) |

## Files

- `plan.md` — pre-registered hypothesis, eligibility funnel, model, controls, sensitivities, and decision rule.
- `score.py` — primary stdlib-only analysis script.
- `check.py` — standalone stdlib-only independent verification script (recomputes all counts, LODO folds, null controls, sensitivities, and SHA-256 digests from raw CSVs).
- `results.json` — full machine-readable results and input SHA-256 manifest.
- `output.txt` — human-readable run output from `score.py`.
- `recount.txt` — independent verification log from `check.py`.
