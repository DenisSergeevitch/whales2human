# T-3519 · Longer usual-click bouts are followed by shorter mid-dive gaps in `S429C` (`116` tags, `88` recording days)

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#3519](https://github.com/DenisSergeevitch/whales2human/pull/3519)
- **Frozen plan:** [`experiments/s429c-dive-bout-pause-recovery/plan.md`](../../experiments/s429c-dive-bout-pause-recovery/plan.md) (committed in `7d7f16aa4` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-dive-bout-pause-recovery/score.py) · [`check.py`](../../experiments/s429c-dive-bout-pause-recovery/check.py) (pure Python stdlib, max diff `9.127e-14`)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Across `116` qualifying tags (`88` recording days, `21,735` consecutive bout-gap pairs) in `S429C`, do longer uninterrupted usual-click bouts predict longer subsequent mid-dive silent gaps (`5 < pause <= 60 s`, controlling for bout depth `z_km`)? **No — the direction is strongly negative (`mean_beta = -0.1061`, `p = 0.0001`, `95/116` tags negative, 95% CI `[-0.1349, -0.0813]`)**, meaning longer usual-click bouts are followed by **shorter** gaps in `clall.txt`. The negative slope passes every pre-registered guard (`G1` `10–60 s`: `-0.0429`, `p = 0.0001`; `G2` `3–60 s`: `-0.1415`, `p = 0.0001`; `G3` `88` recording-day clusters: `-0.1030`, `p = 0.0001`; `G4` deep `>= 200 m`: `-0.1112`, `p = 0.0001`), yielding **`SUPPORTED`** under the two-sided pre-registered rule.

Crucially, however, `clall.txt` records only **usual clicks** and omits foraging buzzes (`creaks`). A `5–20 s` gap in `clall.txt` therefore mixes true silent pauses with foraging buzzes that frequently follow sustained search bouts, whereas fragmented short bouts often sit beside longer non-buzz pauses. Consistent with this caveat, a post-hoc regional breakdown shows that `Norway` (`9` tags, `+0.0380`, `7/9` positive) is the **only** region with a positive slope — matching the sign of `T-2982` (`S299R` Norway, where buzzes were explicitly separated from non-buzz pauses).

## Observed results vs. pre-registered guards

| Spec | Unit | Units | Pairs | `mean_beta` | `p_val` | Pos units | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (`5 < pause <= 60 s`)** | Tag | 116 | 21,735 | `-0.1061` | `0.0001` | `21/116` | `[-0.1349, -0.0813]` |
| **`G1` (`10 < pause <= 60 s`)** | Tag | 106 | 7,286 | `-0.0429` | `0.0001` | `27/106` | `[-0.0573, -0.0288]` |
| **`G2` (`3 < pause <= 60 s`)** | Tag | 117 | 25,986 | `-0.1415` | `0.0001` | `19/117` | `[-0.1750, -0.1115]` |
| **`G3` (recording-day cluster)** | Day (`116` tags) | 88 | 21,735 | `-0.1030` | `0.0001` | `16/88` | `[-0.1303, -0.0764]` |
| **`G4` (deep `z >= 200 m`)** | Tag | 116 | 20,369 | `-0.1112` | `0.0001` | `13/116` | `[-0.1398, -0.0857]` |

### Post-hoc regional breakdown of `P1` (exploratory, not part of decision gate)

| Region | Tags | `mean_beta` | Pos tags |
| :--- | ---: | ---: | ---: |
| Azores | 29 | `-0.1645` | `0/29` |
| GoM | 26 | `-0.1725` | `3/26` |
| Kaikoura | 6 | `-0.1220` | `1/6` |
| Dominica | 32 | `-0.0755` | `3/32` |
| Mediterranean | 7 | `-0.0282` | `3/7` |
| Delaware | 7 | `-0.0072` | `4/7` |
| Norway | 9 | `+0.0380` | `7/9` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `clall.txt` contains usual clicks only, so foraging buzzes (`~5–20 s`) appear as silent gaps between usual-click bouts. The negative slope in `P1` therefore conflates buzz-ending search runs with true silent-pause recovery, and cannot distinguish air-sac recovery from buzz/non-buzz mixture.
- **Next decisive test:** Repeat the exact `ln(pause) ~ ln(bout_dur) + z_km` test on multi-region DTAG records that include **explicit buzz timestamps** (excluding buzz-occupied gaps from true silent pauses) to test whether the negative slope disappears or reverses to positive (as in Norway `S299R` / `T-2982`) once buzzes are separated.

## Reproduction

```bash
python3 -I experiments/s429c-dive-bout-pause-recovery/score.py --self-test
python3 -I experiments/s429c-dive-bout-pause-recovery/score.py --data-dir "$D" --json-out "$D/t3519.json"
python3 -I experiments/s429c-dive-bout-pause-recovery/check.py --data-dir "$D" --score-json "$D/t3519.json"
```
