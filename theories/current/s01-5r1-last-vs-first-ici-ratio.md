# T-4183 · Final vs. opening interval ratio ln(ICI4 / ICI1) in Dominica 5R1 regular codas (S01) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S01` data** (Stage 2; fixed-coda-type rhythm pattern met `p < 0.01` across `P1` and `G1`–`G4` incl. social-unit clustering; zero listener or next-move claim)
- **PR:** [#4183](https://github.com/DenisSergeevitch/whales2human/pull/4183)
- **Frozen plan:** [`experiments/s01-5r1-last-vs-first-ici-ratio/plan.md`](../../experiments/s01-5r1-last-vs-first-ici-ratio/plan.md) (committed in `188359a6b` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s01-5r1-last-vs-first-ici-ratio/score.py) · [`check.py`](../../experiments/s01-5r1-last-vs-first-ici-ratio/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, 8,719 codas; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier looks: W01, W04, T-2631, T-3074, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Within regular `5R1` 5-click codas (`nClicks == 5`, 4 intervals) in reused `S01`, does `ln(ICI4 / ICI1)` differ systematically from zero across recording dates? Across `55` normalized calendar dates (`1459` `5R1` codas), `P1` is **`-0.3036`** (`1/55` positive dates, `p = 0.0001`, 95% CI `[-0.3359, -0.2722]`; `-0.3034` on `1358` rows after removing paired copies). Guards: `G1` `-0.2997` (`U=43`, `p=0.0001`, 95% CI `[-0.3273, -0.2701]`), `G2` `-0.3141` (`U=10`, `p=0.0019`, 95% CI `[-0.3573, -0.2703]`), `G3` `-0.3214` (`U=54`, `p=0.0001`, 95% CI `[-0.3487, -0.2933]`), `G4` `-0.3036` (`U=55`, `p=0.0001`, 95% CI `[-0.3345, -0.2717]`). Outcome: **`Exploratory`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** | 55 | 1459 | `-0.3036` | `0.0001` | `1/55` | `[-0.3359, -0.2722]` |
| **`G1`** | 43 | 1369 | `-0.2997` | `0.0001` | `0/43` | `[-0.3273, -0.2701]` |
| **`G2`** | 10 | 1510 | `-0.3141` | `0.0019` | `0/10` | `[-0.3573, -0.2703]` |
| **`G3`** | 54 | 1399 | `-0.3214` | `0.0001` | `0/54` | `[-0.3487, -0.2933]` |
| **`G4`** | 55 | 1459 | `-0.3036` | `0.0001` | `1/55` | `[-0.3345, -0.2717]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Social-unit dialects (`G2`) or borderline asymmetric codas included in `5R1`.
- **Next decisive test:** Compare `ln(ICI4 / ICI1)` in regular 5-click codas across independent populations.


**Date-normalization & one-copy sensitivity:** Normalized `/` and `-` separators in `Date` to `DD/MM/YYYY` before filtering and resampling (collapsing 2 March 2015, 31 March 2015, and 12 May 2016 from `58` raw labels to `55` calendar dates). Corrected `P1`: `-0.3036` (`55` calendar dates, `1459` rows, `p = 0.0001`, `CHECK_PASS max_diff=5.551e-17`). One-copy sensitivity (`experiments/s01-5r1-last-vs-first-ici-ratio/one_copy_check.py`, dropping later-listed `tools/coda-pairs.csv` views): `-0.3034` (`55` dates, `1358` rows, `p = 0.0001`). Original unnormalized run (preserved for transparency): `P1 = -0.3066` across `58` raw date strings.

## Reproduction

```bash
python3 -I experiments/s01-5r1-last-vs-first-ici-ratio/score.py --self-test
python3 -I experiments/s01-5r1-last-vs-first-ici-ratio/score.py --data-dir "$D" --json-out "$D/t4183.json"
python3 -I experiments/s01-5r1-last-vs-first-ici-ratio/check.py --data-dir "$D" --score-json "$D/t4183.json"
```
