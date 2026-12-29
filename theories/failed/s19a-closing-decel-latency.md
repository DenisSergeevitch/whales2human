# Partner Closing Deceleration (`rho_end_A`) vs. Recipient Response Latency (`gap_AB`) in S19A

- **Status:** `NOT_SUPPORTED` (failed pre-registered decision rule on reused exploratory `S19A` data)
- **Branch:** `research/s19a-closing-decel-latency`
- **Plan commit:** `667802fa7b57e222dc721e1820fed1018b9a555e` ([`experiments/s19a-closing-decel-latency/plan.md`](../../experiments/s19a-closing-decel-latency/plan.md))
- **Primary source:** `S19A` (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`)
- **Independent check:** [`check.py`](../../experiments/s19a-closing-decel-latency/check.py) — `CHECK_PASS`, `max_abs_diff = 0.00e+00`, `0 / 461` cross-tag duplicate pairs remaining in selected views.

## Claim tested

In one-view-per-date `S19A` non-overlapping cross-caller coda exchanges (`Whale_A != Whale_B`, same `REC` and `Bout`, `0 < gap_AB <= 5.0 s`), does partner `A`'s tempo-normalized closing deceleration (`rho_end_A = ln(ICI_last / median(ICI_1..k-1))`, `k >= 3` / `nClicks >= 4`) predict recipient `B`'s response latency (`ln(gap_AB)`) beyond `A`'s total duration, coda type, raw `ICI_last`, and bout-level shared rhythm?

## Results (pre-registered run)

| Arm | Definition | `U` | Turns | `mean_r` | 95% Date Bootstrap CI | Exact Sign-Flip `p` | Neg / Pos |
| --- | --- | ---: | ---: | ---: | :---: | ---: | :---: |
| **`P1`** | `rho_end_A` vs. `ln(gap_AB)` | 13 | 987 | `-0.07920` | `[-0.2243, +0.0361]` | `0.313477` | `7/6` |
| **`G1`** | `rho_end_A` vs. `ln(gap_AB) | ln(dur_A)` | 13 | 987 | `-0.04248` | `[-0.1424, +0.0445]` | `0.415771` | `6/7` |
| **`G2`** | `rho_end_A` vs. `ln(t_B_start - t_A_start)` | 13 | 987 | `-0.16967` | `[-0.2900, -0.0623]` | `0.010254` | `11/2` |
| **`G3`** | `P1` excluding `sw061b00*` | 12 | 526 | `-0.08047` | `[-0.2370, +0.0446]` | `0.356934` | `6/6` |
| **`G4`** | `P1` restricted to `Focal_B == 1` | 9 | 343 | `-0.12154` | `[-0.3186, +0.0864]` | `0.289062` | `6/3` |
| **`G5`** | Within-date `guy_coda_type`-demeaned `rho_end_A` vs. `ln(gap_AB)` | 13 | 987 | `-0.03654` | `[-0.2093, +0.1324]` | `0.699463` | `8/5` |
| **`G6_past`** | Matched subset with `A_next`: `rho_end_A` vs. `ln(gap_AB)` | 13 | 898 | `-0.06495` | `[-0.2114, +0.0490]` | `0.444336` | `6/7` |
| **`G6_future`** | Matched subset: future `rho_end_{A_next}` placebo vs. `ln(gap_AB)` | 13 | 898 | `+0.01407` | `[-0.1724, +0.1662]` | `0.891602` | `6/7` |
| **`G7`** | `rho_end_A | ln(ICI_last_A)` vs. `ln(gap_AB)` | 13 | 987 | `-0.04095` | `[-0.1415, +0.0554]` | `0.441162` | `8/5` |

- **200 within-date partner shuffles (`P1`):** `null_mean_r = -0.00584`, `excess = -0.07336`, `ge = 36 / 200`, `p_shift = 0.184080`.
- **Decision checks:**
  - `same_sign_P1_G1_G3_G4_G5`: `True` (all negative)
  - `P1_U_ge_6`: `True` (`U = 13`)
  - `P1_sign_flip_p_lt_0.025`: `False` (`0.313477`)
  - `P1_shuffle_p_lt_0.025`: `False` (`0.184080`)
  - `G6_past_abs_gt_future_abs`: `True` (`0.06495 > 0.01407`)

## What defeated it

Although all directional checks leaned weakly negative, the primary post-call latency correlation (`P1 = -0.07920`) failed both the exact date sign-flip threshold (`p = 0.313477`, only `7/13` negative dates) and the within-date partner shuffle threshold (`p_shift = 0.184080`). Residualizing out `ln(dur_A)` (`G1 = -0.04248`), demeaning by `guy_coda_type` (`G5 = -0.03654`), or residualizing out raw `ln(ICI_last_A)` (`G7 = -0.04095`) each cut the already weak point estimate roughly in half, consistent with [T-4112](s19a-turn-response-latency-vs-partner-dur.md), open PR `#4134`, and [T-2434](../current/coda-contour-contagion.md).

## Deviation / tag-off erratum

`plan.md` wrote `Tag == "sw14_106a"` for the `T-4389` tag-off filter (`TsTo >= 30625.0`), whereas the `Tag` column in `S19A.csv` uses `sw106a` (59 rows at `TsTo >= 30625.0`). Post-hoc sensitivity excluding those 59 `sw106a` rows (`978` qualifying turns, `973` across `U = 13` dates) leaves the verdict unchanged (`NOT_SUPPORTED`): `P1 = -0.08248` (`p = 0.278564`, `p_shift = 0.203980`, `7/6`), `G1 = -0.04758` (`p = 0.359375`), `G4 = -0.06931` (`U = 8`, `p = 0.531250`), `G5 = -0.10128` (`p = 0.202637`), `G2 = -0.17119` (`p = 0.009521`, `11/2`).

## What to preserve

- **Unplanned secondary lead (`G2` onset-to-onset latency):** `rho_end_A` correlated negatively with **onset-to-onset** latency `ln(t_B_start - t_A_start)` (`mean_r = -0.16967`, 95% CI `[-0.2900, -0.0623]`, exact sign-flip `p = 0.010254`, `11/2` neg/pos dates; unchanged after `sw106a` truncation). Because post-call latency `gap_AB` was null, this likely reflects **coda-type or duration coupling to onset rhythm** (e.g., shorter/decelerating types occurring in faster bouts) rather than post-call turn-yielding.
- **Next decisive test:** On unseen post-2016 Dominica deployments (or `S01` / independent clans), pre-register a test of **`rho_end_A` vs. onset-to-onset interval** conditioned on exact `(coda_type_A, dur_A)` and matched within-bout local tempo (e.g., `t_A_start - t_{prev}_start`).

## Ready-to-append ledger rows (omitted from commit to keep Commit 2 <= 1 MB)

### `LOG.md`
```markdown
| 2026-12-29 | `research/s19a-closing-decel-latency` | Exploratory / pre-registered | `S19A` closing deceleration (`rho_end_A`) vs. recipient response latency (`gap_AB`) | `NOT_SUPPORTED` (`P1 = -0.07920`, `U=13`, `n=987`, `p=0.313477`, `p_shift=0.184080`; `G1=-0.04248`, `G5=-0.03654`, `G2=-0.16967` `p=0.010254` `11/2`; `sw106a` post-hoc `P1=-0.08248` `p=0.278564`; `check.py` `CHECK_PASS` `0.00e+00`) | [theory](theories/failed/s19a-closing-decel-latency.md) |
```

### `experiments/README.md`
```markdown
| `s19a-closing-decel-latency` | `S19A` | Does `rho_end_A = ln(ICI_last / median(ICI_1..k-1))` predict recipient `ln(gap_AB)` beyond duration, coda type, raw `ICI_last`, and bout drift? | `NOT_SUPPORTED` (`P1=-0.07920`, `p=0.313477`, `p_shift=0.184080`; `G2` onset-gap secondary `-0.16967`, `p=0.010254`, `11/2`) | [plan](s19a-closing-decel-latency/plan.md) · [results](s19a-closing-decel-latency/README.md) |
```

### `SOURCES.md`
No new dataset added; reused `S19A` (pinned SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).

### `DISCOVERY_REVIEWS.md`
```markdown
- `s19a-closing-decel-latency` (`NOT_SUPPORTED`): Pre-registered `rho_end_A` vs `ln(gap_AB)` in `S19A` (`P1=-0.07920`, `p=0.313477`, `p_shift=0.184080`, `check.py` `0.00e+00`). Disclosed `sw14_106a`/`sw106a` tag-string erratum (59 rows; post-hoc `P1=-0.08248`, `p=0.278564`). Secondary `G2` onset-gap (`-0.16967`, `p=0.010254`, `11/2`) flagged as a fresh testable lead requiring duration/type conditioning on unseen deployments.
```
