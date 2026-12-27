# T-4183 · Final vs. opening interval ratio ln(ICI4 / ICI1) in Dominica 5R1 regular codas (S01) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S01` data** (Stage 2; fixed-coda-type rhythm pattern met `p < 0.01` across `P1` and `G1`–`G4` incl. social-unit clustering; zero listener or next-move claim)
- **PR:** [#4183](https://github.com/DenisSergeevitch/whales2human/pull/4183)
- **Frozen plan:** [`experiments/s01-5r1-last-vs-first-ici-ratio/plan.md`](../../experiments/s01-5r1-last-vs-first-ici-ratio/plan.md) (committed in `188359a6b` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s01-5r1-last-vs-first-ici-ratio/score.py) · [`check.py`](../../experiments/s01-5r1-last-vs-first-ici-ratio/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, 8,719 codas; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier looks: W01, W04, T-2631, T-3074, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Within regular `5R1` 5-click codas (`nClicks == 5`, 4 intervals) in reused `S01`, does `ln(ICI4 / ICI1)` differ systematically from zero across recording dates? Across `58` qualifying dates (`1459` `5R1` codas), `P1` is **`-0.3066`** (`1/58` positive dates, `p = 0.0001`, 95% CI `[-0.3363, -0.2762]`). Guards: `G1` `-0.3037` (`U=46`, `p=0.0001`), `G2` `-0.3141` (`U=10`, `p=0.0019`), `G3` `-0.3234` (`U=57`, `p=0.0001`), `G4` `-0.3066` (`U=58`, `p=0.0001`). Outcome: **`Exploratory`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `5R1` codas with 4 positive ICIs (`>= 6` codas/date).) | 58 | 1459 | `-0.3066` | `0.0001` | `1/58` | `[-0.3363, -0.2762]` |
| **`G1`** (High-sample dates only (`>= 10` codas/date).) | 46 | 1369 | `-0.3037` | `0.0001` | `0/46` | `[-0.3307, -0.2748]` |
| **`G2`** (Clustered by social `Unit` (excluding empty/`UNK`).) | 10 | 1510 | `-0.3141` | `0.0019` | `0/10` | `[-0.3573, -0.2703]` |
| **`G3`** (Trimmed duration `0.3 <= Duration <= 1.5` s (`>= 6` codas/date).) | 57 | 1399 | `-0.3234` | `0.0001` | `0/57` | `[-0.3495, -0.2977]` |
| **`G4`** (Known social units only (`Unit` non-empty and `!= 'UNK'`, by date).) | 58 | 1459 | `-0.3066` | `0.0001` | `1/58` | `[-0.3362, -0.2756]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Social-unit dialects (`G2`) or borderline asymmetric codas included in `5R1`.
- **Next decisive test:** Compare `ln(ICI4 / ICI1)` in regular 5-click codas across independent populations.

## Reproduction

```bash
python3 -I experiments/s01-5r1-last-vs-first-ici-ratio/score.py --self-test
python3 -I experiments/s01-5r1-last-vs-first-ici-ratio/score.py --data-dir "$D" --json-out "$D/t4183.json"
python3 -I experiments/s01-5r1-last-vs-first-ici-ratio/check.py --data-dir "$D" --score-json "$D/t4183.json"
```
