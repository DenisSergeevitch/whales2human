# T-4205 · Fixed-type lag-1 duration persistence in Dominica 5R1 regular codas (S01) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S01` data** (Stage 2; fixed-type `5R1` excess lag-1 persistence met `p < 0.01` across `P1` and `G1`–`G4` incl. social-unit clustering; zero listener or causation claim)
- **PR:** [#4205](https://github.com/DenisSergeevitch/whales2human/pull/4205)
- **Frozen plan:** [`experiments/s01-5r1-duration-lag1-perm/plan.md`](../../experiments/s01-5r1-duration-lag1-perm/plan.md) (committed in `2bab07797` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s01-5r1-duration-lag1-perm/score.py) · [`check.py`](../../experiments/s01-5r1-duration-lag1-perm/check.py) (`CHECK_PASS counts_exact=True`)
- **Dataset & earlier looks:** Reused `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, `5R1` subset; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier looks: W01, W04, T-2631, T-3074, T-4158–T-4162, T-4179–T-4183.

## Plain-language summary

Strictly within `5R1` codas in `S01`, does total duration (`Duration`) show positive lag-1 Spearman persistence above 200 within-date permutations? Across `48` qualifying calendar dates (`1364` items), `P1` is **`0.2779`** (`44/48` positive, `p = 0.0001`, 95% CI `[0.2086, 0.3474]`). Guards: `G1` `0.2939` (`U=43`, `p=0.0001`), `G2` `0.2869` (`U=10`, `p=0.0017`), `G3` `0.2455` (`U=46`, `p=0.0001`), `G4` `0.2779` (`U=48`, `p=0.0001`). Outcome: **`EXPLORATORY_SIGNAL`**.

## Observed results vs. pre-registered guards

| Spec | Units | Lag-1 pairs | `mean_excess_rho` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `5R1` codas (`nClicks == 5`, 4 positive ICIs), ordered by `codaNUM2018` within `Date` (`>= 8` codas/date).) | 48 | 1364 | `0.2779` | `0.0001` | `44/48` | `[0.2086, 0.3474]` |
| **`G1`** (High-sample dates (`>= 10` codas/date).) | 43 | 1326 | `0.2939` | `0.0001` | `40/43` | `[0.2246, 0.3652]` |
| **`G2`** (Clustered by social `Unit` (mean of per-date excess lag-1 Spearman per `Unit`, excluding empty/`UNK`).) | 10 | 1360 | `0.2869` | `0.0017` | `10/10` | `[0.2215, 0.3591]` |
| **`G3`** (Trimmed duration `0.3 <= Duration <= 1.5` s (`>= 8` codas/date).) | 46 | 1298 | `0.2455` | `0.0001` | `38/46` | `[0.1701, 0.3198]` |
| **`G4`** (Known social units only (`Unit` non-empty and `!= 'UNK'`, by `Date`).) | 48 | 1364 | `0.2779` | `0.0001` | `44/48` | `[0.2088, 0.3473]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Single-caller tempo persistence across consecutive `5R1` calls.
- **Next decisive test:** Separate same-caller vs. cross-caller `5R1` duration persistence on independent multi-tag encounters.



**Date normalization, `G2` unit-date grouping, one-copy sensitivity, and catalogue-order scope:** Both `score.py` and `check.py` normalize `/` and `-` date separators (`48` calendar dates, `1364` pairs, `P1 = 0.2779`) and compute `G2` within each `(unit, calendar_date)` before averaging across dates within unit (`10` units, `1360` pairs, `G2 = 0.2869`, `p = 0.0017`). Keeping one copy per linked call in `tools/coda-pairs.csv` (`100` later-listed duplicate rows dropped) yields `P1 = 0.2809` across `1264` pairs (`48` calendar dates, `p = 0.0001`). Because `codaNUM2018` need not follow acoustic onset order, all lag-1 findings are strictly bounded to adjacency in the filtered catalogue.

**By the clock (added 29 December 2026, [#4716](https://github.com/DenisSergeevitch/whales2human/pull/4716)).** `S01` is not in time order. Its rows of 2005 to 2010 are sorted by number of clicks ([T-1459](../failed/session-trend.md)), those of 2014 to 2016 by whale inside a bout ([#4681](https://github.com/DenisSergeevitch/whales2human/pull/4681)). On 353 matched `5R1` calls of 2014 to 2016 (10 dates, one tag per date) the date-level score `P1` is **`0.267` by the clock of `S19A`** and `0.380` in list order. It stays above zero by the clock (exact sign flips, p = 0.0059). On 10 dates the difference between the two orders is less sure (p = 0.1816). We have no clock for the earlier years. `G2` was not repeated. [Check](../../experiments/s01-clock-neighbors/README.md)

## Reproduction

```bash
python3 -I experiments/s01-5r1-duration-lag1-perm/score.py --self-test
python3 -I experiments/s01-5r1-duration-lag1-perm/score.py --data-dir "$D" --json-out "$D/t4205.json"
python3 -I experiments/s01-5r1-duration-lag1-perm/check.py --data-dir "$D" --score-json "$D/t4205.json"
```
