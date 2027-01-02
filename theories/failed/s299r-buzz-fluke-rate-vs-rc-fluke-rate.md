# T-4062 · Buzz vs. preceding RC fluke-stroke rate in S299R (`12` day-clusters, `15` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4062](https://github.com/DenisSergeevitch/whales2human/pull/4062)
- **Frozen plan:** [`experiments/s299r-buzz-fluke-rate-vs-rc-fluke-rate/plan.md`](../../experiments/s299r-buzz-fluke-rate-vs-rc-fluke-rate/plan.md) (committed in `b7a21d44a` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-fluke-rate-vs-rc-fluke-rate/score.py) · [`check.py`](../../experiments/s299r-buzz-fluke-rate-vs-rc-fluke-rate/check.py) (pure Python stdlib, max diff `5.204e-18`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Does fluke-stroke rate (`fluken / duration`, Hz) increase or decrease during foraging buzzes (`label == 'BUZZ'`) compared to the immediately preceding reliable regular search-click train (`label == 'RC'`, `nextLabel == 'BUZZ'`, within `60 s`) before the first active sonar in `S299R`? **The planned test did not pass (`NOT_SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `917` observations), `P1` averages **`+0.0110`** (`10/12` positive days, exact two-sided `p_day = 0.02100`, 95% CI `[+0.0036, +0.0186]`), with guards `G1` `+0.0129` (`p = 0.11035`), `G2` `+0.0118` (`p = 0.01855`), `G3` `+0.0111` (`p = 0.02393`), `G4` `+0.0124` (`p = 0.00635`). Because the frozen `p_day < 0.01` gate across `P1` and `G1`–`G4` was not met, the verdict is `NOT_SUPPORTED` (note that a wide interval does not establish equivalence or zero effect).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (Hz) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), paired `RC -> BUZZ` within `60 s`) | 12 | 15 | 917 | `+0.0110` | `0.02100` | `10/12` | `[+0.0036, +0.0186]` |
| **`G1`** (Deep buzzes (`depth_first >= 200 m`)) | 12 | 14 | 676 | `+0.0129` | `0.11035` | `10/12` | `[-0.0013, +0.0271]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 682 | `+0.0118` | `0.01855` | `10/12` | `[+0.0039, +0.0198]` |
| **`G3`** (Non-zero fluking pairs only (`fluken_rc > 0` or `fluken_buzz > 0`)) | 12 | 15 | 888 | `+0.0111` | `0.02393` | `10/12` | `[+0.0031, +0.0194]` |
| **`G4`** (All `BP` rows (including post-exposure `BP`)) | 12 | 15 | 1,403 | `+0.0124` | `0.00635` | `10/12` | `[+0.0051, +0.0205]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** All `15` whales (`12` day-clusters) in `S299R` are high-latitude Norwegian males, and `fluken / duration` is a discrete train-averaged stroke count that can be zero on short gliding buzzes and does not resolve stroke amplitude.
- **Next decisive test:** Measure instantaneous fluke-stroke frequency and peak-to-peak stroke amplitude from continuous tri-axial accelerometry across buzzes vs. preceding search trains on pelagic multi-region DTAGs.

## Reproduction

```bash
python3 -I experiments/s299r-buzz-fluke-rate-vs-rc-fluke-rate/score.py --self-test
python3 -I experiments/s299r-buzz-fluke-rate-vs-rc-fluke-rate/score.py --data-dir "$D" --json-out "$D/t4062.json"
python3 -I experiments/s299r-buzz-fluke-rate-vs-rc-fluke-rate/check.py --data-dir "$D" --score-json "$D/t4062.json"
```
