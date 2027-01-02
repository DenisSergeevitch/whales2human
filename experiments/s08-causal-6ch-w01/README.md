# S08 strictly causal 6-channel W01 test

Reproduces [theories/current/s08-causal-6ch-w01.md](../../theories/current/s08-causal-6ch-w01.md) (plan frozen in commit `db6d563a80`).

## Quick offline replay (zero audio downloads)

```sh
python3 -I experiments/s08-causal-6ch-w01/score.py --csv experiments/s08-causal-6ch-w01/stratum_a_trains.csv --label STRATUM_A
python3 -I experiments/s08-causal-6ch-w01/score.py --csv experiments/s08-causal-6ch-w01/stratum_b_trains.csv --label STRATUM_B
python3 -I experiments/s08-causal-6ch-w01/score.py --csv experiments/s08-causal-6ch-w01/stratum_a_trains.csv experiments/s08-causal-6ch-w01/stratum_b_trains.csv --label POOLED_A_PLUS_B
python3 -I experiments/s08-causal-6ch-w01/recount.py
```

Expect `ALL CHECKS PASS` from `recount.py` and exact parity with [results.txt](results.txt):
- `STRATUM_A`: `5` eligible (`4` issued `r1_raw`/`r1_prb` across `3` encounters, `h10 = 2/4 = 0.5000`; `5` issued `r2` across `4` encounters, `h10 = 2/5 = 0.4000`; `0` matched peers).
- `STRATUM_B`: `0` eligible (`0` issued, `0` matched peers) across `310` files / `36,830` detected 6-ch clicks.
- `POOLED_A_PLUS_B`: identical to `STRATUM_A`.
- Verdict: Gate 0 `FAIL (UNDERPOWERED)`. Stage 1 and Stage 2 unchanged.

## Full audio extraction (optional; requires HTTPS access to NOAA DCLDE 2022 GCS bucket)

```sh
python3 -I experiments/s08-causal-6ch-w01/extract_causal_6ch.py \
  --manifest experiments/s08-causal-6ch-w01/test_stratum_a_manifest.csv \
  --split STRATUM_A \
  --out experiments/s08-causal-6ch-w01/stratum_a_trains.csv \
  --tmp-dir /tmp/w2h_s08_w01/a_tmp --workers 6

python3 -I experiments/s08-causal-6ch-w01/extract_causal_6ch.py \
  --manifest experiments/s08-causal-6ch-w01/test_stratum_b_manifest.csv \
  --split STRATUM_B \
  --out experiments/s08-causal-6ch-w01/stratum_b_trains.csv \
  --tmp-dir /tmp/w2h_s08_w01/b_tmp --workers 6
```

Requires `numpy`, `scipy`, `ffmpeg`, and `curl`. Each FLAC is MD5-verified before decoding and deleted immediately afterwards.
