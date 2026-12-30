# T-4182 · Edge vs. interior interval ratio in Dominica 5R1 regular codas (S01) (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S01`)
- **PR:** [#4182](https://github.com/DenisSergeevitch/whales2human/pull/4182)
- **Frozen plan:** [`experiments/s01-5r1-edge-vs-interior-ratio/plan.md`](../../experiments/s01-5r1-edge-vs-interior-ratio/plan.md) (committed in `19214fe3e` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s01-5r1-edge-vs-interior-ratio/score.py) · [`check.py`](../../experiments/s01-5r1-edge-vs-interior-ratio/check.py) (`CHECK_PASS max_diff=3.469e-18`)
- **Dataset & earlier looks:** Reused `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, 8,719 codas; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier looks: W01, W04, T-2631, T-3074, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Following up `T-4130`, within strictly regular `5R1` 5-click codas (`nClicks == 5`, 4 intervals) in reused `S01`, does `ln(mean(ICI1, ICI4) / mean(ICI2, ICI3))` differ systematically from zero across recording dates? Across `55` qualifying calendar dates (`1459` items), `P1` is **`-0.0174`** (`19/55` positive, `p = 0.0815`, 95% CI `[-0.0364, 0.0015]`). Guards: `G1` `-0.0064` (`U=43`, `p=0.4850`), `G2` `-0.0098` (`U=10`, `p=0.4751`), `G3` `-0.0224` (`U=54`, `p=0.0253`), `G4` `-0.0174` (`U=55`, `p=0.0844`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `5R1` codas with 4 positive ICIs (`>= 6` codas/date).) | 55 | 1459 | `-0.0174` | `0.0815` | `19/55` | `[-0.0364, 0.0015]` |
| **`G1`** (High-sample dates only (`>= 10` codas/date).) | 43 | 1369 | `-0.0064` | `0.4850` | `17/43` | `[-0.0231, 0.0116]` |
| **`G2`** (Clustered by social `Unit` (excluding empty/`UNK`).) | 10 | 1510 | `-0.0098` | `0.4751` | `3/10` | `[-0.0342, 0.0162]` |
| **`G3`** (Trimmed duration `0.3 <= Duration <= 1.5` s (`>= 6` codas/date).) | 54 | 1399 | `-0.0224` | `0.0253` | `18/54` | `[-0.0417, -0.0040]` |
| **`G4`** (Known social units only (`Unit` non-empty and `!= 'UNK'`, by date).) | 55 | 1459 | `-0.0174` | `0.0844` | `19/55` | `[-0.0367, 0.0015]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coda-type classification edges (borderline `1+4` or `4+1` codas grouped into `5R1`) or social-unit variation (`G2`).
- **Next decisive test:** Test edge-vs-interior lengthening within regular 5-click codas across independent Pacific and Mediterranean clans.



**Date normalization & one-copy-per-call sensitivity (`tools/coda-pairs.csv`):** Normalizing `/` and `-` date separators consolidates `58` raw strings into `55` calendar dates (`P1 = -0.0174`, `1459` rows, `p = 0.0815`). Keeping one copy per linked call in `tools/coda-pairs.csv` (`100` later-listed duplicate rows dropped) gives `1359` codas across `55` calendar dates with `P1 = -0.0174` (`p = 0.0805`).

## Reproduction

```bash
python3 -I experiments/s01-5r1-edge-vs-interior-ratio/score.py --self-test
python3 -I experiments/s01-5r1-edge-vs-interior-ratio/score.py --data-dir "$D" --json-out "$D/t4182.json"
python3 -I experiments/s01-5r1-edge-vs-interior-ratio/check.py --data-dir "$D" --score-json "$D/t4182.json"
```
