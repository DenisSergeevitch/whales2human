# T-4179 · Tempo elasticity of opening vs. closing gaps in Dominica 1+1+3 codas (S01) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S01` data** (Stage 2; fixed-coda-type rhythm pattern met `p < 0.01` across `P1` and `G1`–`G4` incl. social-unit clustering; zero listener or next-move claim)
- **PR:** [#4179](https://github.com/DenisSergeevitch/whales2human/pull/4179)
- **Frozen plan:** [`experiments/s01-113-opening-vs-closing-elasticity/plan.md`](../../experiments/s01-113-opening-vs-closing-elasticity/plan.md) (committed in `5ae410ba1` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s01-113-opening-vs-closing-elasticity/score.py) · [`check.py`](../../experiments/s01-113-opening-vs-closing-elasticity/check.py) (`CHECK_PASS max_diff=1.110e-16`)
- **Dataset & earlier looks:** Reused `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, 8,719 codas; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier looks: W01, W04, T-2631, T-3074, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Within `1+1+3` codas (`nClicks == 5`, 4 positive intervals `ICI1..ICI4`) in reused `S01`, does total coda duration (`Duration`) predict the opening-to-closing interval ratio `ln((ICI1 + ICI2) / (ICI3 + ICI4))` within each recording date (testing whether tempo rubato stretches opening pauses proportionally to the closing burst)? Across `56` qualifying calendar dates (`3553` items), `P1` is **`0.3328`** (`45/56` positive, `p = 0.0001`, 95% CI `[0.2198, 0.4442]`). Guards: `G1` `0.4767` (`U=37`, `p=0.0001`), `G2` `0.2816` (`U=11`, `p=0.0092`), `G3` `0.3328` (`U=56`, `p=0.0001`), `G4` `0.3002` (`U=56`, `p=0.0001`). Outcome: **`EXPLORATORY_SIGNAL`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `1+1+3` codas with 4 positive ICIs (`>= 6` codas/date).) | 56 | 3553 | `0.3328` | `0.0001` | `45/56` | `[0.2198, 0.4442]` |
| **`G1`** (High-sample dates only (`>= 15` codas/date).) | 37 | 3368 | `0.4767` | `0.0001` | `33/37` | `[0.3626, 0.5876]` |
| **`G2`** (Clustered by social `Unit` (mean of date correlations per `Unit`, excluding empty/`UNK`).) | 11 | 3548 | `0.2816` | `0.0092` | `10/11` | `[0.1013, 0.4368]` |
| **`G3`** (Trimmed duration `0.5 <= Duration <= 2.0` s (`>= 6` codas/date).) | 56 | 3553 | `0.3328` | `0.0001` | `45/56` | `[0.2132, 0.4433]` |
| **`G4`** (Outcome replaced by `ln(ICI1 / ICI4)` (`>= 6` codas/date).) | 56 | 3553 | `0.3002` | `0.0001` | `43/56` | `[0.1909, 0.4016]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Individual caller idiosyncrasies or social-unit dialects (`Unit` clustering tested in `G2`), or non-linear minimum-ICI floor in the fast closing burst.
- **Next decisive test:** Test opening-vs-closing elasticity within single known callers (`IDN`) on independent Caribbean encounters.



**Date normalization & `G2` unit-date grouping:** Both `score.py` and `check.py` normalize `/` and `-` date separators and compute `G2` as within-`(unit, date)` correlations (`>= 6` calls per group) averaged within each social unit (`11` units, `3548` calls, `G2 = 0.2816`, `p = 0.0092`), retaining the earlier pooled-across-dates check (`0.5384`) as a separate reference.



**Exact `G2` sign-flip & one-copy sensitivity (`tools/coda-pairs.csv`):** For `G2` (`+0.2816`, `11` social units), the planned `10,000` random-sign draws give `p = 0.0092`, whereas exact enumeration of all `2,048` unit sign assignments gives `22/2048 = 0.01074` (above `0.01`). Keeping one copy per linked call in `tools/coda-pairs.csv` gives `+0.3356` (`3,312` calls) for `P1` and `+0.2893` (`3,308` calls) for `G2` (same exact `p = 0.01074`).

## Reproduction

```bash
python3 -I experiments/s01-113-opening-vs-closing-elasticity/score.py --self-test
python3 -I experiments/s01-113-opening-vs-closing-elasticity/score.py --data-dir "$D" --json-out "$D/t4179.json"
python3 -I experiments/s01-113-opening-vs-closing-elasticity/check.py --data-dir "$D" --score-json "$D/t4179.json"
```
