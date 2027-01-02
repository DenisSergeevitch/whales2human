# T-3519 · Longer listed click bouts are followed by shorter mid-dive click-list gaps in `S429C` (`116` tags, `88` recording days)

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging click-list structure; zero listener or social-call claim; reused recordings; shown strongly in the `88` lists with `< 10%` rapid-click runs and weak/not shown in the `28` lists holding `>= 10%` rapid-click runs)
- **PR:** [#3519](https://github.com/DenisSergeevitch/whales2human/pull/3519)
- **Frozen plan:** [`experiments/s429c-dive-bout-pause-recovery/plan.md`](../../experiments/s429c-dive-bout-pause-recovery/plan.md) (committed in `7d7f16aa4` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-dive-bout-pause-recovery/score.py) · [`check.py`](../../experiments/s429c-dive-bout-pause-recovery/check.py) (pure Python stdlib, max diff `9.127e-14`) · exploratory sensitivity checks: [`posthoc_buzz_direction.py`](../../experiments/s429c-dive-bout-pause-recovery/posthoc_buzz_direction.py)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Across `116` qualifying listed tags (`88` recording days, `21,735` consecutive bout-gap pairs) in `S429C`, do longer uninterrupted bouts of **listed clicks** predict longer subsequent mid-dive **gaps in the click list** (`5 < gap <= 60 s`, controlling for bout depth `z_km`)? **No — the direction is strongly negative (`mean_beta = -0.1061`, `p = 0.0001`, `95/116` tags negative, 95% CI `[-0.1349, -0.0813]`)**, meaning longer listed click bouts precede **shorter** subsequent gaps. The negative slope passes every pre-registered guard (`G1` `10–60 s`: `-0.0429`, `p = 0.0001`; `G2` `3–60 s`: `-0.1415`, `p = 0.0001`; `G3` `88` recording-day clusters: `-0.1030`, `p = 0.0001`; `G4` deep `>= 200 m`: `-0.1112`, `p = 0.0001`), yielding **`SUPPORTED`** under the two-sided pre-registered rule. Note that click timestamps alone cannot establish acoustic silence during a gap or classify individual clicks as usual vs. buzz clicks without raw audio.

**Exploratory sensitivity checks (added after review by `@DenisSergeevitch` and `@sergey-nechaev`, via `posthoc_buzz_direction.py`):**
1. **Rapid-click timing screens:** Contrary to assuming `clall.txt` omits all rapid clicks, `45` listed tags contain `3,856` runs of `>= 10` successive intervals `< 0.1 s` (the `T-2061` timing screen, e.g., `sw03_253a` at `1209.469–1210.069 s`). Removing those runs before rebuilding bouts leaves the overall slope essentially unchanged (`22,222` pairs, **`-0.1080`**, `98/116` negative, `p = 0.0001`).
2. **Temporal direction (`after` vs. `before`):** On bouts with a counted `5–60 s` gap on both sides (`116` tags), the slope on the gap *after* the bout is **`-0.1031`** (`p = 0.0001`) while the slope on the gap *before* the same bout is **`+0.0621`** (`p = 0.0001`; after lower than before in **`106/116` tags**, `p = 0.0001`), ruling out symmetric patchy-detection artifacts.
3. **Rapid-click list split (`>= 10%` vs. `< 10%` clicks in `>= 5` consecutive `< 0.2 s` runs):** In `28` of the `116` lists (including `8/9` Norway, `6/7` Mediterranean, `5/6` Kaikoura, `4/29` Azores, `5/32` Dominica), rapid-click runs make up `>= 10%` of listed clicks. In those `28` lists, the slope is weak as listed (`-0.0214`, `p = 0.289`) and shifts by `-0.0324` (`18/28` lower, `p = 0.0195`) to `-0.0538` (`p = 0.0144`) when rapid clicks are removed, whereas the `88` lists with `< 10%` rapid clicks show **`-0.1331`** as listed (`-0.1285` removed, `p = 0.0001`). Thus omitted rapid-click runs contribute to the negative slope, but the `-0.0324` shift is small relative to `-0.1331` and the two groups also differ in region and sex, so any regional explanation remains tentative.

## Observed results vs. pre-registered guards

| Spec | Unit | Units | Pairs | `mean_beta` | `p_val` | Pos units | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (`5 < gap <= 60 s`)** | Tag | 116 | 21,735 | `-0.1061` | `0.0001` | `21/116` | `[-0.1349, -0.0813]` |
| **`G1` (`10 < gap <= 60 s`)** | Tag | 106 | 7,286 | `-0.0429` | `0.0001` | `27/106` | `[-0.0573, -0.0288]` |
| **`G2` (`3 < gap <= 60 s`)** | Tag | 117 | 25,986 | `-0.1415` | `0.0001` | `19/117` | `[-0.1750, -0.1115]` |
| **`G3` (recording-day cluster)** | Day (`116` tags) | 88 | 21,735 | `-0.1030` | `0.0001` | `16/88` | `[-0.1303, -0.0764]` |
| **`G4` (deep `z >= 200 m`)** | Tag | 116 | 20,369 | `-0.1112` | `0.0001` | `13/116` | `[-0.1398, -0.0857]` |

### Post-hoc regional & rapid-click-list breakdown (exploratory, not part of decision gate)

| Region | Tags | `mean_beta` | Pos tags |
| :--- | ---: | ---: | ---: |
| Azores | 29 | `-0.1645` | `0/29` |
| GoM | 26 | `-0.1725` | `3/26` |
| Kaikoura | 6 | `-0.1220` | `1/6` |
| Dominica | 32 | `-0.0755` | `3/32` |
| Mediterranean | 7 | `-0.0282` | `3/7` |
| Delaware | 7 | `-0.0072` | `4/7` |
| Norway | 9 | `+0.0380` | `7/9` |

| Exploratory check (`posthoc_buzz_direction.py`) | Tags | As listed | Rapid clicks removed | Notes |
| :--- | ---: | ---: | ---: | :--- |
| `T-2061` screen (`>= 10` intervals `< 0.1 s`, `3,856` runs in `45` tags) | 116 | `-0.1061` (`21,735` pairs) | `-0.1080` (`22,222` pairs, `p = 0.0001`) | `98/116` negative |
| Lists with `>= 10%` rapid clicks (`>= 5` intervals `< 0.2 s`) | 28 | `-0.0214` (`p = 0.289`) | `-0.0538` (`p = 0.0144`) | Shift `-0.0324` (`18/28` lower, `p = 0.0195`) |
| Lists with `< 10%` rapid clicks (`>= 5` intervals `< 0.2 s`) | 88 | `-0.1331` (`p = 0.0001`) | `-0.1285` (`p = 0.0001`) | `80/88` negative |
| Direction: gap after vs. gap before same bout | 116 | `-0.1031` after vs. `+0.0621` before | — | Lower after in `106/116` tags (`p = 0.0001`) |

## Strongest limitation & next decisive test

- **Strongest limitation:** `clall.txt` provides click timestamps only — it cannot establish acoustic silence during a gap, and while `28` of the `116` lists have `>= 10%` of listed clicks meeting the rapid-run screen, fewer than `10%` of listed clicks meet that screen in the other `88` lists, leaving completeness open (only `sw10_149a` of those `88` appears in `experiments/buzz-marks/recordings.csv`, so a low recorded share cannot be separated from missed clicks on the other `87`). Although removing rapid-click runs shifts the `28`-tag group by `-0.0324` and the before-vs-after asymmetry rules out symmetric missed-click artifacts, the list composition also covaries with region and sex, so the mechanism behind the regional difference remains open.
- **Next decisive test:** Repeat `ln(gap) ~ ln(bout_dur) + z_km` on multi-region DTAG records with **raw audio and independently verified buzz vs. silent-pause labels** to separate true silent pauses from buzz-occupied gaps across both sexes and regions.

## Reproduction

```bash
python3 -I experiments/s429c-dive-bout-pause-recovery/score.py --self-test
python3 -I experiments/s429c-dive-bout-pause-recovery/score.py --data-dir "$D" --json-out "$D/t3519.json"
python3 -I experiments/s429c-dive-bout-pause-recovery/check.py --data-dir "$D" --score-json "$D/t3519.json"
python3 -I experiments/s429c-dive-bout-pause-recovery/posthoc_buzz_direction.py --data-dir "$D"
```
