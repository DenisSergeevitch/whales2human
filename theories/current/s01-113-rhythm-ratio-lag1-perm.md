# T-4204 · Fixed-type lag-1 rhythm-proportion persistence in Dominica 1+1+3 codas (S01) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S01` data** (Stage 2; fixed-type `1+1+3` excess lag-1 persistence met `p < 0.01` across `P1` and `G1`–`G4` incl. social-unit clustering; zero listener or causation claim)
- **PR:** [#4204](https://github.com/DenisSergeevitch/whales2human/pull/4204)
- **Frozen plan:** [`experiments/s01-113-rhythm-ratio-lag1-perm/plan.md`](../../experiments/s01-113-rhythm-ratio-lag1-perm/plan.md) (committed in `68822ed8e` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s01-113-rhythm-ratio-lag1-perm/score.py) · [`check.py`](../../experiments/s01-113-rhythm-ratio-lag1-perm/check.py) (`CHECK_PASS counts_exact=True`)
- **Dataset & earlier looks:** Reused `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, `1+1+3` subset; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier looks: W01, W04, T-2631, T-3074, T-4158–T-4162, T-4179–T-4183.

## Plain-language summary

Strictly within `1+1+3` codas in `S01`, does opening-to-closing rhythm ratio `ln((ICI1 + ICI2) / (ICI3 + ICI4))` show positive lag-1 Spearman persistence above 200 within-date permutations? Across `53` qualifying calendar dates (`3482` items), `P1` is **`0.4210`** (`49/53` positive, `p = 0.0001`, 95% CI `[0.3445, 0.4954]`). Guards: `G1` `0.4548` (`U=37`, `p=0.0001`), `G2` `0.4012` (`U=11`, `p=0.0004`), `G3` `0.4210` (`U=53`, `p=0.0001`), `G4` `0.4210` (`U=53`, `p=0.0001`). Outcome: **`EXPLORATORY_SIGNAL`**.

## Observed results vs. pre-registered guards

| Spec | Units | Lag-1 pairs | `mean_excess_rho` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `1+1+3` codas (`nClicks == 5`, 4 positive ICIs), ordered by `codaNUM2018` within `Date` (`>= 8` codas/date).) | 53 | 3482 | `0.4210` | `0.0001` | `49/53` | `[0.3445, 0.4954]` |
| **`G1`** (High-sample dates (`>= 15` codas/date).) | 37 | 3331 | `0.4548` | `0.0001` | `34/37` | `[0.3697, 0.5370]` |
| **`G2`** (Clustered by social `Unit` (mean of per-date excess lag-1 Spearman per `Unit`, excluding empty/`UNK`).) | 11 | 3474 | `0.4012` | `0.0004` | `11/11` | `[0.3067, 0.4927]` |
| **`G3`** (Trimmed duration `0.5 <= Duration <= 2.0` s (`>= 8` codas/date).) | 53 | 3482 | `0.4210` | `0.0001` | `49/53` | `[0.3421, 0.4951]` |
| **`G4`** (Known social units only (`Unit` non-empty and `!= 'UNK'`, by `Date`).) | 53 | 3482 | `0.4210` | `0.0001` | `49/53` | `[0.3448, 0.4942]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Individual caller rhythmic signature across catalogue-adjacent calls (`codaNUM2018` order) in a bout.
- **Next decisive test:** Test tempo-invariant rhythm-proportion persistence strictly across different callers on new dual-tag encounters.



**Date normalization, `G2` unit-date grouping, one-copy sensitivity, and catalogue-order scope:** Both `score.py` and `check.py` normalize `/` and `-` date separators (`53` calendar dates, `3482` pairs, `P1 = 0.4210`) and compute `G2` within each `(unit, calendar_date)` before averaging across dates within unit (`11` units, `3474` pairs, `G2 = 0.4012`, `p = 0.0004`). Keeping one copy per linked call in `tools/coda-pairs.csv` (`236` later-listed duplicate rows dropped) yields `P1 = 0.4224` across `3246` pairs (`53` calendar dates, `p = 0.0001`). Because `codaNUM2018` need not follow acoustic onset order, all lag-1 findings are strictly bounded to adjacency in the filtered catalogue.

**By the clock (added 29 December 2026, [#4716](https://github.com/DenisSergeevitch/whales2human/pull/4716)).** `S01` is not in time order. Its rows of 2005 to 2010 are sorted by number of clicks ([T-1459](../failed/session-trend.md)), those of 2014 to 2016 by whale inside a bout ([#4681](https://github.com/DenisSergeevitch/whales2human/pull/4681)). On 1,765 matched `1+1+3` calls of 2014 to 2016 (11 dates, one tag per date) the date-level score `P1` is **`0.491` by the clock of `S19A`** and `0.668` in list order. It stays above zero by the clock (exact sign flips, p = 0.0010). On 11 dates the difference between the two orders is less sure (p = 0.0156). We have no clock for the earlier years. `G2` was not repeated. [Check](../../experiments/s01-clock-neighbors/README.md)

## Reproduction

```bash
python3 -I experiments/s01-113-rhythm-ratio-lag1-perm/score.py --self-test
python3 -I experiments/s01-113-rhythm-ratio-lag1-perm/score.py --data-dir "$D" --json-out "$D/t4204.json"
python3 -I experiments/s01-113-rhythm-ratio-lag1-perm/check.py --data-dir "$D" --score-json "$D/t4204.json"
```
