# Partner Closing Deceleration (`rho_end_A`) vs. Onset-to-Onset Latency Beyond Duration, Coda Type, and Local Bout Tempo in `S19A`

- **Status:** `NOT_SUPPORTED` (failed pre-registered decision rule on reused exploratory `S19A` data; retires PR #4949's unadjusted `G2` onset-to-onset lead)
- **Branch:** `research/s19a-closing-decel-onset-lead`
- **Owner:** `@hstlx` (with Gemini)
- **Parent:** [PR #4949 (`s19a-closing-decel-latency`)](https://github.com/DenisSergeevitch/whales2human/pull/4949)
- **Plan commit:** `e04b05bd3c6aec36fd5e8ef418ccce366866c37a` ([`experiments/s19a-closing-decel-onset-lead/plan.md`](../../experiments/s19a-closing-decel-onset-lead/plan.md))
- **Primary source:** [S19A](../../SOURCES.md#s19a-retagged-deployment) — Assayag, Gero, Paradise & Diamant (2026), Dominica Sperm Whale Project, `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`; cross-tag duplicate check via [`tools/coda-pairs.csv`](../../tools/coda-pairs.md).
- **Independent check:** [`check.py`](../../experiments/s19a-closing-decel-onset-lead/check.py) (stdlib-only, independent Gram-Schmidt and closed-form partial correlations) — `CHECK_PASS`, `123/123` scalar checks, `max_abs_diff = 1.527e-16`, `0 / 461` cross-tag duplicate pairs remaining.

## Claim tested

In PR #4949, partner `A`'s closing deceleration (`rho_end_A = ln(ICI_last / median(ICI_1..k-1))`) failed to predict recipient `B`'s post-call latency `ln(gap_AB)`, but showed an unplanned secondary negative correlation with **onset-to-onset** interval `Y = ln(t_B_start - t_A_start)` (`G2 = -0.16967`, `p = 0.010254`, `11/2` neg/pos dates). Because `t_B_start - t_A_start = dur_A + gap_AB`, this pre-registered study tested whether `rho_end_A` still predicts `Y` after controlling for `A`'s duration `D = ln(dur_A)` (`P1`), coda type `guy_coda_type` (`G1`), and prior bout onset interval `T_prev = ln(t_A_start - t_prev_start)` (`G2`), across one-view-per-date `S19A` cross-caller non-overlapping turns (`Whale_A != Whale_B`, `0 < gap_AB <= 5.0 s`, `nClicks_A >= 4`), with exact `sw106a` tag-off exclusion (`TsTo >= 30625.0`, 59 rows) and ISO date normalization (`14` dates, `1,014` primary turns; zero plan-vs-code errata).

## Results (pre-registered run)

| Arm | Definition | `U` | Turns | `mean_r` | 95% Date Bootstrap CI | Exact Sign-Flip `p` | Neg / Pos | LODO Range |
| --- | --- | ---: | ---: | ---: | :---: | ---: | :---: | :---: |
| **`P0`** | Unadjusted `r(rho_end_A, Y)` (clean `G2` replication) | 14 | 1014 | `-0.18741` | `[-0.3244, -0.0730]` | `0.009399` | `11/3` | `[-0.2164, -0.1381]` |
| **`P1` (Primary)** | Partial `r(rho_end_A, Y \| D)` | 14 | 1014 | `-0.12623` | `[-0.2705, -0.0078]` | `0.083862` | `9/5` | `[-0.1524, -0.0800]` |
| **`G1`** | Within-`type_A` demeaned partial `r(rho_end_A, Y \| D, type_A)` | 14 | 983 | `-0.15769` | `[-0.3042, -0.0197]` | `0.053589` | `10/4` | `[-0.1941, -0.1139]` |
| **`G2`** | Partial `r(rho_end_A, Y \| D, T_prev)` (`0 < dt_prev <= 10 s`) | 14 | 976 | `-0.10072` | `[-0.2390, +0.0117]` | `0.167603` | `10/4` | `[-0.1282, -0.0544]` |
| **`G3`** | `P1` excluding `sw061b00*` | 13 | 557 | `-0.13112` | `[-0.2756, +0.0074]` | `0.098389` | `8/5` | `[-0.1599, -0.0815]` |
| **`G4`** | `P1` restricted to `Focal_B == 1` | 12 | 356 | `-0.20533` | `[-0.3672, -0.0609]` | `0.017578` | `9/3` | `[-0.2379, -0.1581]` |
| **`G5_past`** | Matched subset with `A_next`: `r(rho_end_A, Y \| D)` | 14 | 894 | `-0.12104` | `[-0.2780, +0.0211]` | `0.151367` | `10/4` | `[-0.1622, -0.0757]` |
| **`G5_future`** | Matched subset: future `r(rho_end_{A_next}, Y \| D)` placebo | 14 | 894 | `-0.02501` | `[-0.1306, +0.0841]` | `0.657227` | `9/5` | `[-0.0613, -0.0032]` |
| **`G6_overlap_incl`** | Overlap-inclusive `P1` (`0 < onset_gap <= 5.0`, `gap <= 5.0`) | 14 | 1731 | `-0.03650` | `[-0.1193, +0.0404]` | `0.399170` | `6/8` | `[-0.0534, -0.0108]` |
| `diag_overlap_only` | Overlap-only subset (`gap_AB <= 0`, `B` starts before `A` ends) | 13 | 756 | `-0.02203` | `[-0.1411, +0.0866]` | `0.722900` | `7/6` | `[-0.0517, +0.0178]` |
| `diag_rho_vs_D` | Predictor–duration coupling `r(rho_end_A, D)` | 14 | 1014 | `-0.24414` | `[-0.4741, -0.0199]` | `0.072876` | `12/2` | `[-0.3261, -0.1884]` |

- **200 within-date residual shuffles (`P1`, seed `20261229`):** `null_mean_r = -0.00322`, `excess = -0.12301`, `ge_neg = 3 / 200`, `p_shift_neg = 0.019900`.
- **Pre-registered decision checks:**
  - `P1_U_ge_6`: `True` (`U = 14`)
  - `P1_mean_r_lt_0`: `True` (`-0.12623`)
  - `P1_sign_flip_p_lt_0.025`: **`False`** (`0.083862`)
  - `P1_shuffle_p_neg_lt_0.025`: `True` (`0.019900`)
  - `same_neg_P1_G1_G2_G3_G4`: `True`
  - `G1_sign_flip_p_lt_0.05`: **`False`** (`0.053589`)
  - `G5_past_abs_gt_future_abs`: `True` (`0.12104 > 0.02501`)

## What defeated it

1. **Mechanical duration coupling explains roughly a third of the unadjusted `G2` lead:** In `S19A`, codas with stronger closing deceleration are systematically shorter (`diag_rho_vs_D = -0.24414`, `12/2` neg/pos dates). Controlling for `D = ln(dur_A)` reduces the mean correlation from `P0 = -0.18741` (`p = 0.0094`, `11/3`) to `P1 = -0.12623` (`p = 0.0839`, `9/5`), failing the pre-registered exact sign-flip gate (`p < 0.025`). Adding local bout onset tempo (`G2`) attenuates the estimate further to `-0.10072` (`p = 0.1676`, CI crossing zero `[-0.2390, +0.0117]`), and controlling for `guy_coda_type` + `D` (`G1 = -0.15769`, `p = 0.0536`) also misses its `p < 0.05` gate.
2. **Severe leverage from one small date and five positive counterexample dates:** A single 16-turn date (`2014-04-24`, `sw114b`) has `r_P1 = -0.7268`; dropping it shrinks `P1` from `-0.12623` to `-0.0800` and `G2` to `-0.0544`. Meanwhile, the largest date (`2015-03-02`, `sw061b`, `457` turns) shows only `r_P1 = -0.0627` (`r_G2 = -0.0484`), and 5 of 14 dates are positive (`2014-04-16` `sw106b` `+0.2139`, `2016-04-12` `sw103a` `+0.1899`, `2016-05-12` `sw133b` `+0.1223`, `2015-03-31` `sw090a` `+0.0349`, `2015-04-10` `sw100b` `+0.0267`).

## Claim limits & what to preserve

- **Limits:** Reused 2014–2016 Dominica `S19A` data (`U = 14` dates, retrospective `Whale` labels, no independent hearing verification). As pre-registered in `plan.md`, `14` dates only provide ~80% power for `|r| >= 0.15`, so a subtle (`|r| ~ 0.05–0.10`) effect cannot be excluded.
- **Nuance worth preserving:** Unlike `P1` overall, the tag-wearer recipient subset (`G4`, `Focal_B == 1`, `U = 12`, `356` turns) remained negative across `9/12` dates (`mean_r = -0.20533`, `p = 0.0176`, LODO `[-0.2379, -0.1581]`), while both causal-timing placebos (`G5_future = -0.02501`, `p = 0.6572`; `diag_overlap_only = -0.02203`, `p = 0.7229`) were cleanly null.
- **Next decisive test:** Pre-register `r(rho_end_A, Y | D, type_A, T_prev)` specifically on **tag-wearer recipients (`Focal_B == 1`)** using `>= 25` independent post-2016 Dominica or non-Dominica dual-tag encounters with verified caller attribution.

## Ready-to-append ledger rows (omitted from commit to keep Commit 2 <= 1 MB)

### `LOG.md`
```markdown
| 2026-12-29 | `research/s19a-closing-decel-onset-lead` | @hstlx with Gemini | PR TBD | Follow-up to [#4949](https://github.com/DenisSergeevitch/whales2human/pull/4949): in one-view-per-date `S19A` cross-caller non-overlapping turns (`sw106a` tag-off excluded), does partner closing deceleration (`rho_end_A`) predict onset-to-onset latency `Y = ln(t_B_start - t_A_start)` after controlling for `D = ln(dur_A)` (`P1`), `guy_coda_type` (`G1`), and prior bout onset tempo `T_prev` (`G2`)? [Plan](experiments/s19a-closing-decel-onset-lead/plan.md) frozen in `e04b05bd3`. | `P0` (`14` dates, `1014` turns): `-0.18741` (`p=0.0094`, `11/3`); `P1` (`| D`): `-0.12623` (`p=0.0839`, `9/5`, `p_shift_neg=0.0199`, LODO `[-0.1524, -0.0800]`); `G1` (`| D, type_A`): `-0.15769` (`p=0.0536`); `G2` (`| D, T_prev`): `-0.10072` (`p=0.1676`); `G4` (`Focal_B==1`): `-0.20533` (`p=0.0176`); `G5_future=-0.02501`; `diag_overlap_only=-0.02203`; `diag_rho_vs_D=-0.24414` (`12/2`). `check.py` `CHECK_PASS` (`123/123`, `max_abs_diff=1.527e-16`, `0/461` cross-tag dups). | `NOT_SUPPORTED` under frozen gate; retires PR #4949 unadjusted `G2` lead on reused `S19A`; no progress-bar change. Next: test `Focal_B == 1` (`G4`) with `D`, `type_A`, `T_prev` controls on `>= 25` independent post-2016 dual-tag encounters. | [S19A](SOURCES.md#s19a-retagged-deployment) |
```

### `experiments/README.md`
```markdown
| `s19a-closing-decel-onset-lead` | `S19A` | Does `rho_end_A` predict onset-to-onset `ln(t_B_start - t_A_start)` beyond `ln(dur_A)`, `guy_coda_type`, and prior bout onset tempo `T_prev` (follow-up to PR #4949 `G2`)? | `NOT_SUPPORTED` (`P0=-0.18741` `p=0.0094` -> `P1=-0.12623` `p=0.0839`, `G1=-0.15769` `p=0.0536`, `G2=-0.10072` `p=0.1676`; `diag_rho_vs_D=-0.24414`; `check.py` `1.527e-16`) | [plan](s19a-closing-decel-onset-lead/plan.md) · [results](s19a-closing-decel-onset-lead/README.md) |
```

### `SOURCES.md`
Reused `S19A` (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`; Assayag, Gero, Paradise & Diamant, 2026; Dominica Sperm Whale Project) and `tools/coda-pairs.csv` (`S3092L`) for cross-tag duplicate verification; no new external dataset added.

### `DISCOVERY_REVIEWS.md`
```markdown
- 2026-12-29 · `s19a-closing-decel-onset-lead` (PR TBD): No discovery changed. Pre-registered follow-up to PR #4949's `G2` onset-to-onset lead on reused `S19A` is `NOT_SUPPORTED` after conditioning on `ln(dur_A)` (`P1 = -0.12623`, `p = 0.0839`, LODO up to `-0.0800`), `guy_coda_type` (`G1 = -0.15769`, `p = 0.0536`), and prior bout onset tempo (`G2 = -0.10072`, `p = 0.1676`), with strong mechanical predictor–duration coupling (`r(rho_end_A, D) = -0.24414`, `12/2` dates). Independently verified (`check.py` `CHECK_PASS`, `max_abs_diff = 1.527e-16`).
```
