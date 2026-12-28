# `coda-stack-ipi-bridge` — T261227-c510 (v2): Coda-Stacked Log-Envelope + Coherent Cepstrum IPI Bridge to `T-2994`

Primary v2 follow-up to archived v1 ([`experiments/single-click-ipi-bridge/`](../single-click-ipi-bridge/README.md)), `T-2994` ([#2994](https://github.com/DenisSergeevitch/whales2human/pull/2994)), and `T04` ([#4172](https://github.com/DenisSergeevitch/whales2human/pull/4172)). Replaces single-click envelope AC with coda-level stacked zero-mean `log1p`-envelope autocorrelation + unit-RMS coherent complex cepstrum (`1.5–15 kHz` primary, `2–20 kHz` alt diagnostic), leave-one-click-out jackknife stability, widened `[-14, +24] ms` direct + self-echo collision guard, diagnostic `20.5 ms` stationary seabed probe, PR `#3794` dual-`{10.0, 14.5} m` bounds, and a call-level matched quiet-window D+E noise gate across `23` deep `PHR_B` calls (`8` files, `151` clicks: all `22` `eye == "call"` rows in these `8` files plus `1` carried-over diagnostic call `enc32@900.8727`, excluding `1` visually rejected `eye == "not"` row `enc34@38.9849`) in two strictly separated strata (`exploratory_reanalysis` and `unopened_in_task`), accompanied by an exploratory post-hoc audit ([`posthoc_audit.py`](posthoc_audit.py)) resolving the `1.80 ms` boundary detrend bias and measuring direct-anchored pure echo cepstra against the quiet-window null.

## Contents

- [plan.md](plan.md) — Pre-registered v2 protocol, exact constants, exchange classification (`T-2994` `aside.py` `level` rule extended with the same `<= 120 s` / `<= 12 ms` thresholds to same-direction `down` calls), `experiments/echo-tells-who` prior-measurement disclosure, safety/power gates, and noise-invalidation rules (originally frozen in local commits `521f2887..d8165da0` at 2026-12-28 15:07–15:27 +02:00 before v2 scoring `23731db5` at 15:32; the unpushed PR branch was later rebuilt cleanly onto `upstream/main` to purge raw/invertible `S19A` columns from branch history, so pre-cleanup v1 SHA `de6789c107` cited inside frozen `plan.md` is historical while frozen `stack_estimator.py`, `eval_t2994.py`, `results/t2994_*`, and `results/val_summary.json` aggregates remain unchanged).
- [stack_estimator.py](stack_estimator.py) — Frozen pre-registered coda-stacked `log1p`-envelope AC + unit-RMS coherent cepstrum, `m = 2` sub-multiple guard, LOO jackknife, widened `[-14, +24] ms` collision guard, `20.5 ms` stationary seabed probe, PR `#3794` dual-`{10.0, 14.5} m` exclusion, and `exchange_verdict` (preserved unmodified so frozen `t2994_*` tables stay reproducible).
- [validate.py](validate.py) — Pre-scoring validation on `S07` (`1204–1422.wav`, CC BY 4.0) + `S19A` (`SHA-256 17b37605...`, link only — writes estimator outputs and binary threshold flags `has_tab`/`gross_gt5pct` only; zero raw or invertible `S19A` `IPI{k}`, `REC`, or per-row `abs_err_ms` columns) and 12-condition synthetic `PHR_B` suite (`seed = 20261232`, `40` trials/condition, noisy nominal echo offset `±3.5 ms`, zero oracle echo times).
- [eval_t2994.py](eval_t2994.py) — Evaluation across all `8` `PHR_B` `.x.flac` files (`SPIPAN200`, verified against `experiments/deep-callers/recordings.csv` bytes, MD5, and SHA-256), cross-checked against `experiments/echo-tells-who/{known,test}-read.csv` and matched call-level quiet-window D+E controls.
- [posthoc_audit.py](posthoc_audit.py) — Exploratory post-hoc audit (run after blind review flagged the `median_filter(..., mode='reflect')` `1.80 ms` boundary artifact): re-runs `S07`, the exact same 480 synthetic waveforms as `validate.py` (`seed = 20261232`), and all `23` `PHR_B` calls with unbiased AC detrend (`mode='nearest'`, including on T-3794 halves) + strict interior local maxima (`(1.84, 9.96) ms`; omitting frozen `m = 2` check which fired `0/23` and `0/218`), measures direct-path-anchored pure interior echo cepstra (`e_at_dcep_val`, `e_at_etw_val`, global `e_cep_val`) directly against the `n = 17` quiet-window echo null, and audits effective both-paths-evaluated noise coverage (`13/23`).
- [check.py](check.py) — Independent Python 3 stdlib verifier (zero imports from experiment code; requires all `val_*`, `t2994_*`, and `posthoc_*` files by default — pass `--pre-scoring` for validation-only commits — verifies every `results/*` SHA-256 against this README; rejects raw or invertible `S19A` columns `tab_med_ms`/`tab_ipi_ms`/`rec`/`abs_err_ms`; 42-digit `Decimal` seabed intervals and PR `#3794` bounds; recomputes `d_conf`/`e_conf` decision rules, click-lag counts, `dt_drift_ms`, fail-closed `echo-tells-who` parity, noise controls, validation & `edge_fixed_validation` gates/status, exchange verdicts, and all `posthoc_t2994`/`noise` aggregates — `S07` median errors and `edge_fixed_validation` per-trial extraction require re-running `validate.py` / `posthoc_audit.py`).
- [test_offline.py](test_offline.py) — 7 offline synthetic unit tests including decaying-AC `1.80 ms` edge-bias regression test and 23-target parity/mutation checks (zero network access).
- [results/val_summary.json](results/val_summary.json) — Frozen pre-scoring validation summary (`LIMITED_POWER`: 7/7 safety gates passed, `two_whales_sep = 25/40 = 62.5%` unconditional PASS and `25/36 = 69.4% < 75%` pair-feasible conditional, `>= 18 dB` echo SNR `5/5 = 100%`, 95% CI `[47.8%, 100.0%]`; SHA-256 `d5894eeee627fee9e161f807f86bb62ba91334bc20f948bffd0c81008bee309a`).
- [results/val_s07_views.tsv](results/val_s07_views.tsv) (`8b3289d5d4667089b19d0e5053b5d19e6da894b7214e2c03343ce81c7ba6ef89`), [results/val_synth_trials.tsv](results/val_synth_trials.tsv) (`f24887f8cfb64bb9ed24c5093362d30ca9eb9ec9410f71820018dce665ac44dd`) — Validation tables (`val_s07_views.tsv` stores binary threshold-flag columns only; zero raw or invertible `S19A` values redistributed).
- [results/t2994_summary.json](results/t2994_summary.json) — Frozen `T-2994` summary across both strata (`0/23` `verified_dual`, `0/3` `level` + `0/1` `down` exchanges resolved, `0/23` quiet-window noise false positives; SHA-256 `2ffafb9ef6211349aceec2fdaa70d6b1ba744ceee4706542b70024b6cbc98c15`).
- [results/t2994_calls.tsv](results/t2994_calls.tsv) (`75ae112848f00be6ef3bccc580425dbc9e048dbea29830d6219230e308052bf8`), [results/t2994_click_lags.tsv](results/t2994_click_lags.tsv) (`41a29592dd8ece4783959ffdacbdb72ecc4e9d981c4913f2afbdbc58c11be371`), [results/t2994_noise_calls.tsv](results/t2994_noise_calls.tsv) (`be8b2460655437332250218d56c45e22e5fe9e710a4a684249cf9a19e0e5c2ae`) — Frozen per-call, per-click, and noise outputs.
- [results/posthoc_summary.json](results/posthoc_summary.json) (`05f270dc13a8d4b6147f1904917e5e00ac2b82ee28b10a645502f1bd38aa0655`), [results/posthoc_t2994_audit.tsv](results/posthoc_t2994_audit.tsv) (`cb77d575395dd5c6a28c6f635106178e284ae6ada7706b312eec787185751f0c`), [results/posthoc_noise_audit.tsv](results/posthoc_noise_audit.tsv) (`17cbe6323ee1639a8f48d3dcd7f74fabcd750c4428697d3a3b1cbae20102ffeb`) — Exploratory post-hoc edge-fixed & direct-anchored echo-cepstrum audit outputs (same 480 synthetic waveforms: `two_whales_sep = 25/40`, `25/36` feasible; `0/23` edge-fixed `verified_dual`; median `e_at_dcep_val = 2.03` vs `2.39` quiet null, `9/17` paired signal > quiet, `18/23` `<= 5.06` quiet max while `5/23` exceed `5.06` and agree within `0.15 ms` on `Dcep`/`Ecep` with `<= 1` per exchange; `13/23` effective both-paths-evaluated quiet controls).
- Combined report: [theories/current/single-click-ipi-bridge.md](../../theories/current/single-click-ipi-bridge.md).

## Instant Offline Verification (Pure Python 3 Stdlib, Zero Downloads)

```sh
python3 -I experiments/coda-stack-ipi-bridge/check.py
```

Expected output: `CHECK PASS (0 mismatches)`.

## Offline Synthetic Unit Tests (Requires `numpy`, `scipy`, `soundfile`)

```sh
python3 experiments/coda-stack-ipi-bridge/test_offline.py
```

Expected output: `ALL 7 OFFLINE TESTS PASSED`.

## Full Re-Extraction from Public Archives (Requires `numpy`, `scipy`, `soundfile`, Network)

```sh
python3 experiments/coda-stack-ipi-bridge/validate.py && \
python3 experiments/coda-stack-ipi-bridge/eval_t2994.py && \
python3 experiments/coda-stack-ipi-bridge/posthoc_audit.py && \
python3 -I experiments/coda-stack-ipi-bridge/check.py
```
