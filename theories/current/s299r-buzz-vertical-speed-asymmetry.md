# T-3529 · Sperm whales systematically level off and pitch upward during foraging buzzes relative to preceding regular click trains (`S299R`, `12/12` day-clusters)

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging kinematics & biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#3529](https://github.com/DenisSergeevitch/whales2human/pull/3529)
- **Frozen plan:** [`experiments/s299r-buzz-vertical-speed-asymmetry/plan.md`](../../experiments/s299r-buzz-vertical-speed-asymmetry/plan.md) (committed in `4ceff4840` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-vertical-speed-asymmetry/score.py) · [`check.py`](../../experiments/s299r-buzz-vertical-speed-asymmetry/check.py) (pure Python stdlib, max diff `2.776e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on preceding `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

When a sperm whale transitions from a reliable regular search-click train (`label == "RC"`, `nextLabel == "BUZZ"`) into a foraging buzz (`label == "BUZZ"`, within `60 s`) before the first active sonar in `S299R`, does its vertical velocity (`vspeed_mean`, positive = descending) shift downward or upward? **It shifts sharply upward (leveling off) in every single day-cluster (`SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `917` paired RC-to-buzz transitions), `vspeed_buzz - vspeed_prev_rc` averages **`-0.1957 m/s`** (`0/12` positive / `12/12` negative, exact two-sided `p_day = 0.00049`, 95% CI `[-0.2409, -0.1522]`, reducing mean descent speed from `+0.3139 m/s` during `RC` to `+0.1182 m/s` during `BUZZ`). Every pre-registered guard is `12/12` consistent at `p_day = 0.00049`: deep buzzes `>= 200 m` (`G1`: `-0.2243 m/s`), strictly before the first `NS` ship approach (`G2`: `-0.1897 m/s`), and all `BP` rows (`G4`: `-0.1885 m/s`). Confirming the orientation change, the secondary pitch check (`G3`: `pitch_buzz - pitch_prev_rc`) is **`+0.1573 rad` (`+9.0°` nose-up)** in **`12/12` day-clusters** (exact `p_day = 0.00049`).

## Observed results vs. pre-registered guards

| Spec | Metric | Day-clusters | Whales | Pairs | `mean_d` | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (before first sonar)** | `vspeed_buzz - vspeed_rc` (m/s) | 12 | 15 | 917 | `-0.1957` | `0.00049` | `0/12` | `[-0.2409, -0.1522]` |
| **`G1` (deep `depth_first >= 200 m`)** | `vspeed_buzz - vspeed_rc` (m/s) | 12 | 14 | 676 | `-0.2243` | `0.00049` | `0/12` | `[-0.2734, -0.1743]` |
| **`G2` (strictly before first `NS`)** | `vspeed_buzz - vspeed_rc` (m/s) | 12 | 15 | 682 | `-0.1897` | `0.00049` | `0/12` | `[-0.2552, -0.1312]` |
| **`G3` (secondary: pitch shift)** | `pitch_buzz - pitch_rc` (rad) | 12 | 15 | 917 | `+0.1573` | `0.00049` | `12/12` | `[+0.1193, +0.1959]` |
| **`G4` (all `BP` rows)** | `vspeed_buzz - vspeed_rc` (m/s) | 12 | 15 | 1,402 | `-0.1885` | `0.00049` | `0/12` | `[-0.2250, -0.1550]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** All `15` whales (`12` day-clusters) in `S299R` are high-latitude Norwegian males foraging in a region with strong benthic/near-bottom prey layers, where whales descend during search and naturally level off near the seabed or prey layer during buzzes.
- **Next decisive test:** Repeat `vspeed_buzz - vspeed_prev_rc` and `pitch_buzz - pitch_prev_rc` on pelagic mid-water foraging dives (e.g., deep bathypelagic dives far above the seafloor in Dominica or Azores DTAGs) to separate pelagic prey-capture maneuvering from seafloor-leveling geometry.

## Reproduction

```bash
python3 -I experiments/s299r-buzz-vertical-speed-asymmetry/score.py --self-test
python3 -I experiments/s299r-buzz-vertical-speed-asymmetry/score.py --data-dir "$D" --json-out "$D/t3529.json"
python3 -I experiments/s299r-buzz-vertical-speed-asymmetry/check.py --data-dir "$D" --score-json "$D/t3529.json"
```
