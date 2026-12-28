# T-3527 · Body acceleration (`odba_rms`) surges during foraging buzzes relative to preceding regular click trains in `S299R` (`12` day-clusters, `15` whales)

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging kinematics & biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#3527](https://github.com/DenisSergeevitch/whales2human/pull/3527)
- **Frozen plan:** [`experiments/s299r-buzz-odba-vs-rc-odba/plan.md`](../../experiments/s299r-buzz-odba-vs-rc-odba/plan.md) (committed in `277ab3142` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-odba-vs-rc-odba/score.py) · [`check.py`](../../experiments/s299r-buzz-odba-vs-rc-odba/check.py) (pure Python stdlib, max diff `1.110e-16`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on preceding `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

When a sperm whale switches from a reliable regular search-click train (`label == "RC"`, `nextLabel == "BUZZ"`) to a foraging buzz (`label == "BUZZ"`, within `60 s`) before the first active sonar in `S299R`, does its dynamic body acceleration (`odba_rms`) surge (active maneuvering/lunge) or drop (stealth gliding)? **It surges sharply (`SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `917` paired RC-to-buzz transitions), `ln(odba_buzz / odba_prev_rc)` averages **`+0.5306`** (geometric mean `1.70x`, exact two-sided `p_day = 0.00098`, `11/12` day-clusters positive, 95% CI `[+0.3805, +0.6607]`). The surge holds across every pre-registered guard: deep buzzes `>= 200 m` (`G1`: `+0.5043`, `p = 0.00098`, `11/12` pos), strictly before the first `NS` ship approach (`G2`: `+0.5182`, `p = 0.00049`, `12/12` pos), and all `BP` rows (`G4`: `+0.5277`, `p = 0.00049`, `12/12` pos). Meanwhile, the secondary fluke-stroke-rate check (`G3`) rises only modestly (`+0.0110 Hz`, `p = 0.0210`, `10/12` pos), suggesting that the `+70%` ODBA surge reflects **sharp body maneuvers/turns/rolls** rather than merely faster steady swimming.

## Observed results vs. pre-registered guards

| Spec | Metric | Day-clusters | Whales | Pairs | `mean_d` | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (before first sonar)** | `ln(odba_buzz / odba_rc)` | 12 | 15 | 917 | `+0.5306` | `0.00098` | `11/12` | `[+0.3805, +0.6607]` |
| **`G1` (deep `depth_first >= 200 m`)** | `ln(odba_buzz / odba_rc)` | 12 | 14 | 676 | `+0.5043` | `0.00098` | `11/12` | `[+0.3443, +0.6480]` |
| **`G2` (strictly before first `NS`)** | `ln(odba_buzz / odba_rc)` | 12 | 15 | 682 | `+0.5182` | `0.00049` | `12/12` | `[+0.3660, +0.6551]` |
| **`G3` (secondary: stroke rate)** | `Hz_buzz - Hz_rc` | 12 | 15 | 917 | `+0.0110` | `0.02100` | `10/12` | `[+0.0035, +0.0186]` |
| **`G4` (all `BP` rows)** | `ln(odba_buzz / odba_rc)` | 12 | 15 | 1,402 | `+0.5277` | `0.00049` | `12/12` | `[+0.4115, +0.6307]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `odba_rms` is a train-level summary on `15` Norwegian male sperm whales (`12` day-clusters), so it cannot pinpoint whether the acceleration spike occurs *before* buzz onset (prey chase), *during* the buzz, or *immediately at* capture, nor verify generalization to female/social-unit foraging in tropical waters.
- **Next decisive test:** Compute second-by-second high-rate accelerometer jerk and roll-rate profiles aligned to buzz onset across both high-latitude males and tropical social-unit females to test when the maneuver begins relative to the acoustic switch to buzz clicks.

## Reproduction

```bash
python3 -I experiments/s299r-buzz-odba-vs-rc-odba/score.py --self-test
python3 -I experiments/s299r-buzz-odba-vs-rc-odba/score.py --data-dir "$D" --json-out "$D/t3527.json"
python3 -I experiments/s299r-buzz-odba-vs-rc-odba/check.py --data-dir "$D" --score-json "$D/t3527.json"
```
