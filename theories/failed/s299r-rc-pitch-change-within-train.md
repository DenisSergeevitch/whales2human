# T-4063 · Within-train pitch shift during reliable regular search-click trains in S299R (`12` day-clusters, `15` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4063](https://github.com/DenisSergeevitch/whales2human/pull/4063)
- **Frozen plan:** [`experiments/s299r-rc-pitch-change-within-train/plan.md`](../../experiments/s299r-rc-pitch-change-within-train/plan.md) (committed in `e3131d897` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-pitch-change-within-train/score.py) · [`check.py`](../../experiments/s299r-rc-pitch-change-within-train/check.py) (pure Python stdlib, max diff `1.388e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within reliable regular search-click trains (`label == 'RC'`, `ClickN >= 5`, `rate <= 5/s`) before the first active sonar in `S299R`, does mean body pitch shift upward or downward relative to train-start pitch (`pitch_mean - pitch_first`, rad)? **The planned test did not pass (`NOT_SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `3,172` observations), `P1` averages **`+0.0478`** (`11/12` positive days, exact two-sided `p_day = 0.00146`, 95% CI `[+0.0298, +0.0661]`), with guards `G1` `+0.0069` (`p = 0.54834`), `G2` `+0.0468` (`p = 0.00146`), `G3` `+0.0583` (`p = 0.00195`), `G4` `+0.0519` (`p = 0.00049`). Because the frozen `p_day < 0.01` gate across `P1` and `G1`–`G4` was not met, the verdict is `NOT_SUPPORTED` (note that a wide interval does not establish equivalence or zero effect).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (rad) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), reliable `RC` trains) | 12 | 15 | 3,172 | `+0.0478` | `0.00146` | `11/12` | `[+0.0298, +0.0661]` |
| **`G1`** (Deep trains (`depth_first >= 200 m`)) | 12 | 14 | 2,017 | `+0.0069` | `0.54834` | `5/12` | `[-0.0129, +0.0275]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2,328 | `+0.0468` | `0.00146` | `11/12` | `[+0.0283, +0.0651]` |
| **`G3`** (Subset with `nextLabel == 'RC'` only (excluding `BUZZ`-followed trains)) | 12 | 15 | 2,180 | `+0.0583` | `0.00195` | `10/12` | `[+0.0337, +0.0848]` |
| **`G4`** (All `BP` rows (including post-exposure `BP`)) | 12 | 15 | 5,141 | `+0.0519` | `0.00049` | `12/12` | `[+0.0361, +0.0668]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `pitch_mean - pitch_first` summarizes the mean pitch relative to the opening instant rather than a full intra-train pitch trajectory, and all `15` whales (`12` day-clusters) are Norwegian males.
- **Next decisive test:** Measure full click-by-click pitch trajectories during regular search trains on multi-region pelagic DTAGs separated by descent, bottom, and ascent dive phases.

## Reproduction

```bash
python3 -I experiments/s299r-rc-pitch-change-within-train/score.py --self-test
python3 -I experiments/s299r-rc-pitch-change-within-train/score.py --data-dir "$D" --json-out "$D/t4063.json"
python3 -I experiments/s299r-rc-pitch-change-within-train/check.py --data-dir "$D" --score-json "$D/t4063.json"
```
