# T-4141 · Within-whale post-buzz pause duration vs. next RC opening interval in S299R (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S299R` data** (Stage 3; all 5 pre-registered specs met `p < 0.01` with consistent sign on reused Norway DTAG recordings with no held-out split; zero listener or next-move claim)
- **PR:** [#4141](https://github.com/DenisSergeevitch/whales2human/pull/4141)
- **Frozen plan:** [`experiments/s299r-buzz-pause-vs-next-rc-ici-first/plan.md`](../../experiments/s299r-buzz-pause-vs-next-rc-ici-first/plan.md) (committed in `0290262eb` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-buzz-pause-vs-next-rc-ici-first/score.py) · [`check.py`](../../experiments/s299r-buzz-pause-vs-next-rc-ici-first/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Dataset & earlier looks:** Reused `S299R` (`s299r_supplement.csv` / `Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) consecutive `BUZZ -> RC` transitions with finite `pausedur > 0` in reused `S299R`, does the post-buzz pause duration (`pausedur`) predict the next `RC` train's opening click interval (`ICI_first`) within each whale? Across `10` qualifying whales (`603` items), `P1` is **`0.3262`** (`9/10` positive whales, `p = 0.0038`, 95% CI `[0.2046, 0.4203]`). Guards: `G1` `0.3162` (`U=10`, `p=0.0060`), `G2` `0.3712` (`U=10`, `p=0.0016`), `G3` `0.4500` (`U=9`, `p=0.0044`), `G4` `0.3728` (`U=10`, `p=0.0049`). Outcome: **`Exploratory`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Items | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline consecutive `BUZZ -> RC` pairs (`ExposureType == 'BP'` for both, `pausedur > 0`, `ICI_first > 0`; `>= 6` pairs/whale).) | 10 | 603 | `0.3262` | `0.0038` | `9/10` | `[0.2046, 0.4203]` |
| **`G1`** (Include all exposure types (`>= 6` pairs/whale).) | 10 | 705 | `0.3162` | `0.0060` | `9/10` | `[0.1623, 0.4319]` |
| **`G2`** (Restricted to baseline pairs with `state == '3'` on the next `RC` (`>= 6` pairs/whale).) | 10 | 393 | `0.3712` | `0.0016` | `10/10` | `[0.2793, 0.4368]` |
| **`G3`** (Restricted to baseline pairs with `depth_first >= 200` m on the next `RC` (`>= 6` pairs/whale).) | 9 | 447 | `0.4500` | `0.0044` | `9/9` | `[0.3889, 0.4895]` |
| **`G4`** (Restricted to short post-buzz pauses `0 < pausedur <= 60.0` s (`>= 6` pairs/whale).) | 10 | 587 | `0.3728` | `0.0049` | `9/10` | `[0.2657, 0.4496]` |

## Strongest competing explanation & next decisive test

The [dive-context follow-up](../../experiments/recheck-s299r-post-buzz-gap-onset-pace-over-dive-phase/README.md) in [#5173](https://github.com/DenisSergeevitch/whales2human/pull/5173) required six deployment dates with at least ten eligible openings each. Only three qualified. The test did not fit either model, and the alternative explanation remains unresolved.

- **Strongest competing explanation:** Prey-handling time vs. depth change during post-buzz recovery.
- **Next decisive test:** Test post-buzz recovery pause vs. resumption pace on independent DTAG deployments with prey-capture acceleration markers.



## Date-Grouped & Deduplicated Pre-Sonar Sensitivities (Tag-Level Scope)

The `10` qualifying tags span only **`8` deployment dates (`ind[:-1]`)**, so the all-guards `p < 0.01` result holds at the **tag level only**:
- **Date-grouped all-`BP` (`603` verified pairs across `8` dates):** mean **`0.3141`** (`7/8` positive dates, exact two-sided sign-flip `p = 0.0156`, above `0.01`).
- **Deduplicated pre-sonar `BP` only (before first `CAS`/`HPS`/`MPS`, `406` verified pairs across `10` tags / `8` dates):** tag mean `0.3125`, date-grouped mean **`0.3087`** (`8/8` positive dates, exact two-sided sign-flip `p = 0.0078`).

## Reproduction

```bash
python3 -I experiments/s299r-buzz-pause-vs-next-rc-ici-first/score.py --self-test
python3 -I experiments/s299r-buzz-pause-vs-next-rc-ici-first/score.py --data-dir "$D" --json-out "$D/t4141.json"
python3 -I experiments/s299r-buzz-pause-vs-next-rc-ici-first/check.py --data-dir "$D" --score-json "$D/t4141.json"
```
