# Experiment: `s19a-closing-decel-onset-lead`

Tests whether partner `A`'s closing deceleration (`rho_end_A = ln(ICI_last / median(ICI_1..k-1))`) predicts recipient `B`'s onset-to-onset latency (`Y = ln(t_B_start - t_A_start)`) in `S19A` beyond `A`'s duration (`D = ln(dur_A)`), coda type (`guy_coda_type`), and local bout onset tempo (`T_prev = ln(t_A_start - t_prev_start)`). Directly follows up the unplanned secondary `G2` lead from [PR #4949](https://github.com/DenisSergeevitch/whales2human/pull/4949).

- **Plan commit:** `e04b05bd3c6aec36fd5e8ef418ccce366866c37a` ([`plan.md`](plan.md))
- **Verdict:** **`NOT_SUPPORTED`**
- **Independent check:** [`check.py`](check.py) (`CHECK_PASS`, `123/123` scalar checks, `max_abs_diff = 1.527e-16`, `0 / 461` cross-tag duplicates remaining)
- **Theory page:** [`theories/failed/s19a-closing-decel-onset-lead.md`](../../theories/failed/s19a-closing-decel-onset-lead.md)

## Required Inputs

1. `S19A`: `dswp-2014-2016-retagged-maor-2025.csv` (Assayag, Gero, Paradise & Diamant, 2026; Dominica Sperm Whale Project), pinned SHA-256:
   `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
2. Cross-tag duplicate table in this repository: `tools/coda-pairs.csv` (`table == "S19A"`).

## Exact Commands

```sh
python3 -I experiments/s19a-closing-decel-onset-lead/score.py \
  --data /path/to/dswp-2014-2016-retagged-maor-2025.csv \
  --coda-pairs tools/coda-pairs.csv \
  --out-dir experiments/s19a-closing-decel-onset-lead

python3 -I experiments/s19a-closing-decel-onset-lead/check.py \
  --data /path/to/dswp-2014-2016-retagged-maor-2025.csv \
  --coda-pairs tools/coda-pairs.csv \
  --results experiments/s19a-closing-decel-onset-lead/results.json \
  --out experiments/s19a-closing-decel-onset-lead/recount.txt
```

## Expected Key Outputs

- `raw_rows = 3933`, `excluded_sw106a_tagoff = 59`, `excluded_invalid_fields = 13`, `kept_rows_one_view = 3136` (`14` normalized ISO dates), `0 / 461` `S19A` cross-tag duplicate pairs remaining, `primary_turns = 1014`.
- `P0` (unadjusted `G2` replication): `mean_r = -0.18741`, 95% CI `[-0.3244, -0.0730]`, exact sign-flip `p = 0.009399` (`11/3` neg/pos).
- `P1` (primary, `| D`): `mean_r = -0.12623`, 95% CI `[-0.2705, -0.0078]`, exact sign-flip `p = 0.083862` (`9/5` neg/pos), shuffle `p_shift_neg = 0.019900`, LODO `[-0.1524, -0.0800]`.
- `G1` (`| D, type_A`): `mean_r = -0.15769`, exact sign-flip `p = 0.053589` (`10/4`).
- `G2` (`| D, T_prev`): `mean_r = -0.10072`, exact sign-flip `p = 0.167603` (`10/4`).
- `G4` (`Focal_B == 1`): `mean_r = -0.20533`, exact sign-flip `p = 0.017578` (`9/3`).
- `G5_past` vs `G5_future`: `-0.12104` vs `-0.02501`.
- `diag_overlap_only` (`gap_AB <= 0`): `-0.02203`, `p = 0.722900` (`7/6`).
- `diag_rho_vs_D` (`r(rho_end_A, D)`): `-0.24414`, `12/2` neg/pos.
- `VERDICT: NOT_SUPPORTED`; `check.py` prints `CHECK_PASS` with `max_abs_diff = 1.527e-16`.
