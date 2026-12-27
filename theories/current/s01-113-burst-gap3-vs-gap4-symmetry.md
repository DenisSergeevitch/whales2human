# T-4181 · Closing burst ratio ln(ICI4 / ICI3) in Dominica 1+1+3 codas (S01) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S01` data** (Stage 2; fixed-coda-type rhythm pattern met `p < 0.01` across `P1` and `G1`–`G4` incl. social-unit clustering; zero listener or next-move claim)
- **PR:** [#4181](https://github.com/DenisSergeevitch/whales2human/pull/4181)
- **Frozen plan:** [`experiments/s01-113-burst-gap3-vs-gap4-symmetry/plan.md`](../../experiments/s01-113-burst-gap3-vs-gap4-symmetry/plan.md) (committed in `a75d2fcad` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s01-113-burst-gap3-vs-gap4-symmetry/score.py) · [`check.py`](../../experiments/s01-113-burst-gap3-vs-gap4-symmetry/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, 8,719 codas; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier looks: W01, W04, T-2631, T-3074, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Within `1+1+3` codas (`nClicks == 5`) in reused `S01`, does the closing 3-click burst accelerate or decelerate (`ln(ICI4 / ICI3)`) systematically across recording dates? Across `60` qualifying dates (`3553` `1+1+3` codas), `P1` is **`-0.0902`** (`9/60` positive dates, `p = 0.0001`, 95% CI `[-0.1080, -0.0717]`). Guards: `G1` `-0.0736` (`U=41`, `p=0.0001`), `G2` `-0.0790` (`U=11`, `p=0.0005`), `G3` `-0.0902` (`U=60`, `p=0.0001`), `G4` `-0.0902` (`U=60`, `p=0.0001`). Outcome: **`Exploratory`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `1+1+3` codas with 4 positive ICIs (`>= 6` codas/date).) | 60 | 3553 | `-0.0902` | `0.0001` | `9/60` | `[-0.1080, -0.0717]` |
| **`G1`** (High-sample dates only (`>= 15` codas/date).) | 41 | 3368 | `-0.0736` | `0.0001` | `7/41` | `[-0.0910, -0.0545]` |
| **`G2`** (Clustered by social `Unit` (excluding empty/`UNK`).) | 11 | 3589 | `-0.0790` | `0.0005` | `0/11` | `[-0.1051, -0.0544]` |
| **`G3`** (Trimmed duration `0.5 <= Duration <= 2.0` s (`>= 6` codas/date).) | 60 | 3553 | `-0.0902` | `0.0001` | `9/60` | `[-0.1084, -0.0719]` |
| **`G4`** (Known social units only (`Unit` non-empty and `!= 'UNK'`, by date).) | 60 | 3553 | `-0.0902` | `0.0001` | `9/60` | `[-0.1088, -0.0721]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coda-type template boundaries or social-unit differences (`G2`).
- **Next decisive test:** Test closing-burst asymmetry on independent Caribbean recordings with verified single-caller attribution.

## Reproduction

```bash
python3 -I experiments/s01-113-burst-gap3-vs-gap4-symmetry/score.py --self-test
python3 -I experiments/s01-113-burst-gap3-vs-gap4-symmetry/score.py --data-dir "$D" --json-out "$D/t4181.json"
python3 -I experiments/s01-113-burst-gap3-vs-gap4-symmetry/check.py --data-dir "$D" --score-json "$D/t4181.json"
```
