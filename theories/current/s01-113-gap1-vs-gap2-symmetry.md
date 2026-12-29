# T-4180 · Second vs. first opening gap ratio ln(ICI2 / ICI1) in Dominica 1+1+3 codas (S01) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S01` data** (Stage 2; fixed-coda-type rhythm pattern met `p < 0.01` across `P1` and `G1`–`G4` incl. social-unit clustering; zero listener or next-move claim)
- **PR:** [#4180](https://github.com/DenisSergeevitch/whales2human/pull/4180)
- **Frozen plan:** [`experiments/s01-113-gap1-vs-gap2-symmetry/plan.md`](../../experiments/s01-113-gap1-vs-gap2-symmetry/plan.md) (committed in `0c349aa9a` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s01-113-gap1-vs-gap2-symmetry/score.py) · [`check.py`](../../experiments/s01-113-gap1-vs-gap2-symmetry/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Dataset & earlier looks:** Reused `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, 8,719 codas; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier looks: W01, W04, T-2631, T-3074, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Within `1+1+3` codas (`nClicks == 5`) in reused `S01`, does `ln(ICI2 / ICI1)` differ systematically from zero across recording dates? Across `56` qualifying calendar dates (`3553` items), `P1` is **`-0.0215`** (`15/56` positive, `p = 0.0003`, 95% CI `[-0.0321, -0.0107]`). Guards: `G1` `-0.0199` (`U=37`, `p=0.0018`), `G2` `-0.0225` (`U=11`, `p=0.0068`), `G3` `-0.0215` (`U=56`, `p=0.0002`), `G4` `-0.0215` (`U=56`, `p=0.0004`). Outcome: **`EXPLORATORY_SIGNAL`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `1+1+3` codas with 4 positive ICIs (`>= 6` codas/date).) | 56 | 3553 | `-0.0215` | `0.0003` | `15/56` | `[-0.0321, -0.0107]` |
| **`G1`** (High-sample dates only (`>= 15` codas/date).) | 37 | 3368 | `-0.0199` | `0.0018` | `8/37` | `[-0.0309, -0.0081]` |
| **`G2`** (Clustered by social `Unit` (excluding empty/`UNK`).) | 11 | 3589 | `-0.0225` | `0.0068` | `1/11` | `[-0.0331, -0.0106]` |
| **`G3`** (Trimmed duration `0.5 <= Duration <= 2.0` s (`>= 6` codas/date).) | 56 | 3553 | `-0.0215` | `0.0002` | `15/56` | `[-0.0323, -0.0109]` |
| **`G4`** (Known social units only (`Unit` non-empty and `!= 'UNK'`, by date).) | 56 | 3553 | `-0.0215` | `0.0004` | `15/56` | `[-0.0322, -0.0110]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Social-unit dialect differences (`Unit` clustering in `G2`) or automated coda-type classification boundaries.
- **Next decisive test:** Compare `ln(ICI2 / ICI1)` across independent eastern Caribbean deployments outside `S01`.



**Date normalization & duplicate-view check:** Normalizing `/` and `-` date separators consolidates `60` raw date strings into `56` calendar dates (`3553` codas, `P1 = -0.02149`, `p = 0.0003`). The negative exploratory direction also persists after dropping linked dual-tag views in `tools/coda-pairs.csv`.

## Reproduction

```bash
python3 -I experiments/s01-113-gap1-vs-gap2-symmetry/score.py --self-test
python3 -I experiments/s01-113-gap1-vs-gap2-symmetry/score.py --data-dir "$D" --json-out "$D/t4180.json"
python3 -I experiments/s01-113-gap1-vs-gap2-symmetry/check.py --data-dir "$D" --score-json "$D/t4180.json"
```
