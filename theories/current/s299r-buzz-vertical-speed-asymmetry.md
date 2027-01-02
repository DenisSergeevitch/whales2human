# T-3529 · Sperm whales shift toward ascent and pitch upward during foraging buzzes relative to preceding regular click trains (`S299R`, `12/12` day-clusters)

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging kinematics & biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#3529](https://github.com/DenisSergeevitch/whales2human/pull/3529)
- **Frozen plan:** [`experiments/s299r-buzz-vertical-speed-asymmetry/plan.md`](../../experiments/s299r-buzz-vertical-speed-asymmetry/plan.md) (committed in `4ceff4840` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-vertical-speed-asymmetry/score.py) · [`check.py`](../../experiments/s299r-buzz-vertical-speed-asymmetry/check.py) (pure Python stdlib, max diff `2.776e-17`) · exploratory follow-up: [`posthoc_turn.py`](../../experiments/s299r-buzz-vertical-speed-asymmetry/posthoc_turn.py)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on preceding `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

When a sperm whale transitions from a reliable regular search-click train (`label == "RC"`, `nextLabel == "BUZZ"`) into a foraging buzz (`label == "BUZZ"`, within `60 s`) before the first active sonar in `S299R`, does its signed vertical velocity (`vspeed_mean`, positive = descending) shift downward or upward? **It shifts sharply toward ascent in every single day-cluster (`SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `917` paired RC-to-buzz transitions), `vspeed_buzz - vspeed_prev_rc` averages **`-0.1957 m/s`** (`0/12` positive / `12/12` negative, exact two-sided `p_day = 0.00049`, 95% CI `[-0.2409, -0.1522]`, shifting mean signed vertical velocity from `+0.3139 m/s` during `RC` to `+0.1182 m/s` during `BUZZ`). Every pre-registered guard is `12/12` consistent at `p_day = 0.00049`: deep buzzes `>= 200 m` (`G1`: `-0.2243 m/s`), strictly before the first `NS` ship approach (`G2`: `-0.1897 m/s`), and all `BP` rows (`G4`: `-0.1885 m/s`). Confirming the orientation change, the secondary pitch check (`G3`: `pitch_buzz - pitch_prev_rc`) is **`+0.1573 rad` (`+9.0°` nose-up)** in **`12/12` day-clusters** (exact `p_day = 0.00049`).

**Exploratory checks (distinguishing shift toward ascent from leveling off, added after review by `@DenisSergeevitch` and `@sergey-nechaev`):** A signed shift toward ascent does not by itself establish leveling toward zero speed: `144` of `917` pairs already had negative (ascending) velocity and shifted further upward, while `472` pairs moved closer to zero, and applying the same day weights to `|vspeed_buzz| - |vspeed_prev_rc|` gives **`-0.0145 m/s`** (`3/12` days positive, exact `p_day = 0.3706`), leaving leveling unresolved. Following the `495` pairs that have a reliable search train within `60 s` *after* the buzz (`12` whales, `10` days, `posthoc_turn.py`), the **average trajectory** turns from descending into ascending — `+0.326 m/s` (`-13.3°`) before, `+0.070 m/s` (`-3.6°`) during the buzz, and `-0.139 m/s` (`+1.3°`) after (`165` of `495` triples went from descending to ascending and `43` did the reverse). Compared against consecutive `RC -> RC` transitions matched on the same whale by initial speed and depth (`|dv| < 0.2 m/s`, `|dz| < 100 m`), the measured difference is **`-0.181 m/s`** and **`+6.0°`** (`p_day = 0.00098` for both, `834` pairs; note that dive phase and time to the next mark remain uncontrolled). [Miller et al. (2004)](https://doi.org/10.1098/rspb.2004.2863) previously reported that 32% of bottom-phase creaks lie within 10 s of a depth turning point (13x chance); what is new here is the systematic **direction** of the average shift (predominantly from descending toward ascending).

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* The check that follows `495` buzzes to the next train drops a buzz if that train is a doubtful one (at most 5 clicks, or more than 5 a second; the table's authors leave these out). If such trains are left out *before* the next one is looked for, 831 buzzes count, and the mean vertical speed after the buzz is −0.016 m/s (p .69) in place of −0.139 m/s: on average the path levels out and does not turn upward. In 20 copies that lack as many trains drawn by lot it stays between −0.153 and −0.035, and in 20 more that keep the doubtful ones between −0.186 and −0.011. The planned test compares a buzz with the train before it and does not change ([T-5512](../../experiments/norway-trains/README.md)).

## Observed results vs. pre-registered guards

| Spec | Metric | Day-clusters | Whales | Pairs | `mean_d` | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (before first sonar)** | `vspeed_buzz - vspeed_rc` (m/s) | 12 | 15 | 917 | `-0.1957` | `0.00049` | `0/12` | `[-0.2409, -0.1522]` |
| **`G1` (deep `depth_first >= 200 m`)** | `vspeed_buzz - vspeed_rc` (m/s) | 12 | 14 | 676 | `-0.2243` | `0.00049` | `0/12` | `[-0.2734, -0.1743]` |
| **`G2` (strictly before first `NS`)** | `vspeed_buzz - vspeed_rc` (m/s) | 12 | 15 | 682 | `-0.1897` | `0.00049` | `0/12` | `[-0.2552, -0.1312]` |
| **`G3` (secondary: pitch shift)** | `pitch_buzz - pitch_rc` (rad) | 12 | 15 | 917 | `+0.1573` | `0.00049` | `12/12` | `[+0.1193, +0.1959]` |
| **`G4` (all `BP` rows)** | `vspeed_buzz - vspeed_rc` (m/s) | 12 | 15 | 1,402 | `-0.1885` | `0.00049` | `0/12` | `[-0.2250, -0.1550]` |

### Exploratory post-hoc checks (`posthoc_turn.py`, separate from frozen `score.py`/`check.py`)

| Check | Units | Pairs | Value | Exact `p_day` | Pos days |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Change in `\|vspeed\|` (leveling test) | 12 days / 15 whales | 917 | `-0.0145 m/s` | `0.3706` | `3/12` |
| 3-train `RC -> BUZZ -> RC`: `vspeed` before / buzz / after | 10 days / 12 whales | 495 | `+0.326` / `+0.070` / `-0.139 m/s` | — | — |
| 3-train `RC -> BUZZ -> RC`: `pitch` before / buzz / after | 10 days / 12 whales | 495 | `-13.3°` / `-3.6°` / `+1.3°` | — | — |
| Excess over matched `RC -> RC` (`vspeed`) | 12 days / 15 whales | 834 | `-0.1814 m/s` | `0.00098` | `1/12` |
| Excess over matched `RC -> RC` (`pitch`) | 12 days / 15 whales | 834 | `+5.96°` | `0.00098` | `11/12` |

## Strongest limitation & next decisive test

- **Strongest limitation:** All `15` whales (`12` day-clusters) in `S299R` are high-latitude Norwegian males foraging in a region with strong benthic/near-bottom prey layers, where turning upward above the seabed would produce the same down-to-up direction.
- **Next decisive test:** Repeat `vspeed_buzz - vspeed_prev_rc`, `pitch_buzz - pitch_prev_rc`, and the 3-train turn sequence on pelagic mid-water foraging dives far above the seafloor (e.g., Dominica or Azores DTAGs) to separate pelagic prey-capture maneuvering from seafloor-turning geometry.

## Reproduction

```bash
python3 -I experiments/s299r-buzz-vertical-speed-asymmetry/score.py --self-test
python3 -I experiments/s299r-buzz-vertical-speed-asymmetry/score.py --data-dir "$D" --json-out "$D/t3529.json"
python3 -I experiments/s299r-buzz-vertical-speed-asymmetry/check.py --data-dir "$D" --score-json "$D/t3529.json"
python3 -I experiments/s299r-buzz-vertical-speed-asymmetry/posthoc_turn.py --data-dir "$D"
```
