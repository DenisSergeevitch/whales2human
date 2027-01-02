# T-4140 · Within-whale RC pause duration vs. next RC opening click interval in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4140](https://github.com/DenisSergeevitch/whales2human/pull/4140)
- **Frozen plan:** [`experiments/s299r-rc-pause-vs-next-ici-first/plan.md`](../../experiments/s299r-rc-pause-vs-next-ici-first/plan.md) (committed in `5e6c7300c` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-pause-vs-next-ici-first/score.py) · [`check.py`](../../experiments/s299r-rc-pause-vs-next-ici-first/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`s299r_supplement.csv` / `Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) consecutive `RC -> RC` transitions with finite `pausedur > 0` in reused `S299R`, does `pausedur` predict the next `RC` train's opening interval (`ICI_first`) within each whale? Across `15` qualifying whales (`4531` items), `P1` is **`0.0740`** (`9/15` positive whales, `p = 0.1870`, 95% CI `[-0.0250, 0.1756]`). Guards: `G1` `0.0699` (`U=15`, `p=0.1831`), `G2` `0.1739` (`U=15`, `p=0.0066`), `G3` `0.4317` (`U=15`, `p=0.0001`), `G4` `0.1608` (`U=15`, `p=0.0071`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Items | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline consecutive `RC -> RC` pairs (`ExposureType == 'BP'` for both, `pausedur > 0`, `ICI_first > 0`; `>= 6` pairs/whale).) | 15 | 4531 | `0.0740` | `0.1870` | `9/15` | `[-0.0250, 0.1756]` |
| **`G1`** (Include all exposure types (`>= 6` pairs/whale).) | 15 | 5302 | `0.0699` | `0.1831` | `9/15` | `[-0.0258, 0.1679]` |
| **`G2`** (Restricted to baseline pairs with `state == '3'` on the next `RC` (`>= 6` pairs/whale).) | 15 | 2890 | `0.1739` | `0.0066` | `12/15` | `[0.0795, 0.2681]` |
| **`G3`** (Restricted to baseline pairs with `depth_first >= 200` m on the next `RC` (`>= 6` pairs/whale).) | 15 | 2359 | `0.4317` | `0.0001` | `15/15` | `[0.3455, 0.5126]` |
| **`G4`** (Restricted to short intra-dive pauses `0 < pausedur <= 60.0` s (`>= 6` pairs/whale).) | 15 | 4242 | `0.1608` | `0.0071` | `11/15` | `[0.0650, 0.2531]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Longer pauses spanning dive-phase transitions (e.g., surface intervals before a new descent opening with slower clicks).
- **Next decisive test:** Test pause duration vs. resumption click interval strictly within depth-matched bottom-phase foraging on independent DTAGs.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries. In addition, `66` next-row `ICI_first` values exceed the train duration (e.g., `sw16_126a` at `6700.87 s` has 1 click in `0.09 s` and `ICI_first = 2.724 s`); counting each start once, requiring `ICI_first <= duration`, and matching `pausedur` to elapsed gap within `0.1 s` leaves `4,362` pairs with mean `+0.1290`. The frozen analysis is therefore strictly a field-level comparison.

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `2789` distinct trains across `15` tags (`tag mean = 0.1027`) and `12` deployment dates: **`0.1081`** (`8/12` positive dates, exact two-sided sign-flip `p = 0.1060`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-pause-vs-next-ici-first/score.py --self-test
python3 -I experiments/s299r-rc-pause-vs-next-ici-first/score.py --data-dir "$D" --json-out "$D/t4140.json"
python3 -I experiments/s299r-rc-pause-vs-next-ici-first/check.py --data-dir "$D" --score-json "$D/t4140.json"
```
