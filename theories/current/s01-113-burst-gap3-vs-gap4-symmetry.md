# T-4181 · Closing burst ratio ln(ICI4 / ICI3) in Dominica 1+1+3 codas (S01) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S01` data** (Stage 2; fixed-coda-type rhythm pattern met `p < 0.01` across `P1` and `G1`–`G4` incl. social-unit clustering; zero listener or next-move claim)
- **PR:** [#4181](https://github.com/DenisSergeevitch/whales2human/pull/4181)
- **Frozen plan:** [`experiments/s01-113-burst-gap3-vs-gap4-symmetry/plan.md`](../../experiments/s01-113-burst-gap3-vs-gap4-symmetry/plan.md) (committed in `a75d2fcad` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s01-113-burst-gap3-vs-gap4-symmetry/score.py) · [`check.py`](../../experiments/s01-113-burst-gap3-vs-gap4-symmetry/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, 8,719 codas; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier looks: W01, W04, T-2631, T-3074, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Within `1+1+3` codas (`nClicks == 5`) in reused `S01`, does the closing 3-click burst accelerate or decelerate (`ln(ICI4 / ICI3)`) systematically across recording dates? Across `56` normalized calendar dates (`3553` `1+1+3` codas), `P1` is **`-0.0922`** (`8/56` positive dates, `p = 0.0001`, 95% CI `[-0.1111, -0.0727]`). Guards: `G1` `-0.0749` (`U=37`, `p=0.0001`, 95% CI `[-0.0944, -0.0556]`), `G2` `-0.0790` (`U=11`, `p=0.0005`, 95% CI `[-0.1051, -0.0544]`), `G3` `-0.0922` (`U=56`, `p=0.0001`, 95% CI `[-0.1112, -0.0731]`), `G4` `-0.0922` (`U=56`, `p=0.0001`, 95% CI `[-0.1113, -0.0736]`). Outcome: **`Exploratory`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** | 56 | 3553 | `-0.0922` | `0.0001` | `8/56` | `[-0.1111, -0.0727]` |
| **`G1`** | 37 | 3368 | `-0.0749` | `0.0001` | `6/37` | `[-0.0944, -0.0556]` |
| **`G2`** | 11 | 3589 | `-0.0790` | `0.0005` | `0/11` | `[-0.1051, -0.0544]` |
| **`G3`** | 56 | 3553 | `-0.0922` | `0.0001` | `8/56` | `[-0.1112, -0.0731]` |
| **`G4`** | 56 | 3553 | `-0.0922` | `0.0001` | `8/56` | `[-0.1113, -0.0736]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coda-type template boundaries or social-unit differences (`G2`).
- **Next decisive test:** Test closing-burst asymmetry on independent Caribbean recordings with verified single-caller attribution.


**Date-normalization correction:** Normalized `/` and `-` separators in `Date` to `DD/MM/YYYY` before grouping (collapsing the 4 dual-spelled dates on 2, 19, 31 March 2015 and 12 May 2016 so each calendar date gets one vote). Corrected `P1`: `-0.0922` (`8/56` positive days, `3553` codas, `p = 0.0001`, `CHECK_PASS max_diff=1.388e-17`); `G1`: `-0.0749` (`37` days). Original raw-string run (preserved for transparency): `P1 = -0.0902` across `60` raw date strings.

## Reproduction

```bash
python3 -I experiments/s01-113-burst-gap3-vs-gap4-symmetry/score.py --self-test
python3 -I experiments/s01-113-burst-gap3-vs-gap4-symmetry/score.py --data-dir "$D" --json-out "$D/t4181.json"
python3 -I experiments/s01-113-burst-gap3-vs-gap4-symmetry/check.py --data-dir "$D" --score-json "$D/t4181.json"
```
