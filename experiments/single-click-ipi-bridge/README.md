# `single-click-ipi-bridge` — T261227-c510 (v1, Archived Baseline): Single-Click Waveform/Envelope IPI Bridge to `T-2994`

Archived v1 baseline for `T261227-c510` (follow-up to `T-2994` / [#2994](https://github.com/DenisSergeevitch/whales2human/pull/2994) and `T04` / [#4172](https://github.com/DenisSergeevitch/whales2human/pull/4172)), preserved beside the v2 coda-stacked successor ([`experiments/coda-stack-ipi-bridge/`](../coda-stack-ipi-bridge/README.md)). Evaluates per-click Hilbert-envelope autocorrelation (`2–20 kHz`, `IPI/2` & `IPI/3` comb guards, cepstrum/pulse-spacing cross-check) on `S07` + `S19A` stereo tag audio (`sw061b`), a 9-condition synthetic `PHR_B` seabed-bounce suite (`seed = 20261229`), and the 3 exploratory `T-2994` level-exchange files (`11` exchange calls + `1` diagnostic call, `76` clicks).

## Contents

- [plan.md](plan.md) — Pre-registered v1 protocol, constants, safety/power gates, and exploratory `T-2994` evaluation rules (originally frozen in local commits `e5b80c3d..2c46c9f5` at 2026-12-28 14:21–14:30 +02:00, rebased in `104dede8`, before v1 scoring `de6789c107` at 14:36; the unpushed PR branch was later rebuilt cleanly onto `upstream/main` as an intentional `S19A` redaction exception to purge raw/invertible `S19A` columns from every commit in branch history while leaving frozen `estimator.py`, `eval_t2994.py`, `results/t2994_*`, and `results/val_summary.json` aggregates unchanged; note PR `#4172`, open at freeze time, is now merged on `main`).
- [estimator.py](estimator.py) — Per-click Hilbert-envelope AC + comb-guard + cepstrum/spacing estimator, exact stationary seabed-shift check (`h in [10.0, 14.5] m`), PR `#3794` dual-`{10.0, 14.5} m` exclusion, and shared `[-10, +20] ms` direct + self-echo collision guard.
- [validate.py](validate.py) — Pre-scoring validation on `S07` (`1204–1422.wav`, CC BY 4.0) + `S19A` (`SHA-256 17b37605...`, link only — outputs store only estimator outputs and binary threshold flags `has_tab`/`gross_gt5pct`/`within_010_ms`, never raw `S19A` `IPI{k}`, `REC`, or invertible per-row `abs_err_ms` values) and 9-condition synthetic `PHR_B` suite (`seed = 20261229`, `40` trials/condition).
- [eval_t2994.py](eval_t2994.py) — Exploratory evaluation on the 3 `T-2994` `PHR_B` level-exchange `.x.flac` recordings (`SPIPAN200`, verified against `experiments/deep-callers/recordings.csv` bytes, MD5, and SHA-256; audio discarded after extraction).
- [check.py](check.py) — Independent Python 3 stdlib verifier (zero imports from experiment scripts; requires all `val_*` and `t2994_*` files by default — pass `--pre-scoring` for validation-only commits — verifies every `results/*` SHA-256 against this README; 42-digit `Decimal` seabed intervals and PR `#3794` bounds; rejects raw or invertible `S19A` columns `tab_ipi_ms`/`tab_med_ms`/`rec`/`abs_err_ms`; recomputes call medians, exchange verdicts, and validation flags/gates from TSV rows — `S07` median errors and `real_pair_diff_ipi_ge030` pair counts are range-checked here and recomputed from local `S19A` inside `validate.py`).
- [test_offline.py](test_offline.py) — 6 offline synthetic unit tests (zero network access).
- [results/val_summary.json](results/val_summary.json) — Pre-scoring validation summary (`LIMITED_POWER`: 6/6 safety gates passed, `two_whales_sep = 6/40 = 15.0% < 70%`; SHA-256 `1ae3b009cd9d903e9a0c46963f3ff1c1061da560abdb6c2a836bcffbc9b9e849`).
- [results/val_s07_views.tsv](results/val_s07_views.tsv) (`3110157112ebed322c9240a52e588d2915974473b92331ea4fbd4099849ad648`), [results/val_s07_clicks.tsv](results/val_s07_clicks.tsv) (`477e0524f31c94dd6400348748c9249c3d6b0f16924b3ab20c8411e007bd9e9f`), [results/val_synth_trials.tsv](results/val_synth_trials.tsv) (`04162e358327c4c5074492df1c465f8fb21cd268d72a8f53621a1f24f94cf19b`) — Validation tables (binary threshold-flag columns only; zero raw or invertible `S19A` values redistributed).
- [results/t2994_summary.json](results/t2994_summary.json) — Exploratory `T-2994` summary (`0/11` `verified_dual`, `7/11` `direct_only_conf`, `4/11` `unclear`, `3/3` exchanges `unresolved`, `8/75` confident quiet-window noise clicks; SHA-256 `3dcb62171f9e593c1d15fede09617e38a33f236f63b872710155a9fcf09774db`).
- [results/t2994_calls.tsv](results/t2994_calls.tsv) (`0b6d7f926d5ae803767b156ba6e7a936266e078ffd5f0f2c955adae0d333ac82`), [results/t2994_clicks.tsv](results/t2994_clicks.tsv) (`55425378d1f13eb210d4c8efe23f43e5807027aa5a158902fb9827117a616dd9`), [results/t2994_noise_clicks.tsv](results/t2994_noise_clicks.tsv) (`9272dfdf6aae1e31dc2cecbeab0c1a52ea7d2da41f45768907a15d8ec238e414`) — Call, click, and quiet-window outputs.
- Combined report: [theories/current/single-click-ipi-bridge.md](../../theories/current/single-click-ipi-bridge.md).

## Instant Offline Verification (Pure Python 3 Stdlib, Zero Downloads)

```sh
python3 -I experiments/single-click-ipi-bridge/check.py
```

Expected output: `CHECK PASS (0 mismatches)`.

## Offline Synthetic Unit Tests (Requires `numpy`, `scipy`, `soundfile`)

```sh
python3 experiments/single-click-ipi-bridge/test_offline.py
```

Expected output: `ALL 6 OFFLINE TESTS PASSED`.

## Full Re-Extraction from Public Archives (Requires `numpy`, `scipy`, `soundfile`, Network)

```sh
python3 experiments/single-click-ipi-bridge/validate.py && \
python3 experiments/single-click-ipi-bridge/eval_t2994.py && \
python3 -I experiments/single-click-ipi-bridge/check.py
```
