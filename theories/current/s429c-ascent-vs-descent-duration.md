# T-3521 · Post-peak acoustic duration is shorter than pre-peak acoustic duration in deep `S429C` dives (`94` tags, `69` recording days)

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging dive timing; zero listener or social-call claim; reused recordings)
- **PR:** [#3521](https://github.com/DenisSergeevitch/whales2human/pull/3521)
- **Frozen plan:** [`experiments/s429c-ascent-vs-descent-duration/plan.md`](../../experiments/s429c-ascent-vs-descent-duration/plan.md) (committed in `757cff5b8` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-ascent-vs-descent-duration/score.py) · [`check.py`](../../experiments/s429c-ascent-vs-descent-duration/check.py) (pure Python stdlib, max diff `5.551e-17`)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags in `P1`, `G1`–`G3`; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

In deep foraging dives (`max_dive_z >= 200 m`, acoustic duration `>= 300 s`, `>= 30` usual clicks), is the acoustic time *after* reaching maximum dive depth (`t_post = t_last_usual - t_peak`) systematically shorter than the acoustic time *before* maximum depth (`t_pre = t_peak - t_first_usual`)? **Yes.** Across `94` qualifying listed tags (`851` dives, `69` recording-day clusters), the log-ratio `d_t = ln(t_post / t_pre)` averages **`-0.3008`** (`p = 0.0001`, `24/94` positive, `70/94` negative, 95% CI `[-0.3814, -0.2186]`, corresponding to geometric mean `t_post / t_pre = 0.740`, or ~26% shorter post-peak acoustic time). The asymmetry holds across every pre-registered guard — very deep dives `>= 400 m` (`-0.3207`, `p = 0.0001`), recording-day clustering (`69` days: `-0.3150`, `p = 0.0001`, `56/69` negative), dropping each tag's final dive (`-0.2609`, `p = 0.0001`, ruling out tag detachment), and all `150` `clall.txt` tags (`-0.2656`, `p = 0.0001`) — and is negative in all 7 regions (post-hoc descriptive breakdown).

## Observed results vs. pre-registered guards

| Spec | Unit | Units | Dives | `mean_dt` | `p_val` | Pos units | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (`max_z >= 200 m`)** | Tag | 94 | 851 | `-0.3008` | `0.0001` | `24/94` | `[-0.3814, -0.2186]` |
| **`G1` (`max_z >= 400 m`)** | Tag | 92 | 811 | `-0.3207` | `0.0001` | `24/92` | `[-0.4106, -0.2306]` |
| **`G2` (recording-day cluster)** | Day (`94` tags) | 69 | 851 | `-0.3150` | `0.0001` | `13/69` | `[-0.3976, -0.2334]` |
| **`G3` (drop final dive)** | Tag | 88 | 762 | `-0.2609` | `0.0001` | `25/88` | `[-0.3495, -0.1696]` |
| **`G4` (all `clall.txt` tags, incl. 32 unlisted sonar)** | Tag | 124 | 1,357 | `-0.2656` | `0.0001` | `33/124` | `[-0.3343, -0.2004]` |

### Post-hoc regional breakdown of `P1` (exploratory, not part of decision gate)

| Region | Tags | `mean_dt` | Pos tags |
| :--- | ---: | ---: | ---: |
| Delaware | 3 | `-0.7972` | `0/3` |
| Kaikoura | 4 | `-0.5589` | `0/4` |
| Mediterranean | 7 | `-0.5375` | `0/7` |
| Azores | 25 | `-0.3759` | `4/25` |
| GoM | 16 | `-0.3331` | `3/16` |
| Norway | 9 | `-0.3118` | `2/9` |
| Dominica | 30 | `-0.0783` | `15/30` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `clall.txt` records depth only at usual-click timestamps (no continuous pressure-sensor dive profile), so `t_post < t_pre` combines two mechanisms: (a) whales stopping usual clicking deeper on ascent than they start on descent (`T-2978`), and (b) true physical dive-profile skewness (reaching maximum depth in the second half of the dive).
- **Next decisive test:** Pair continuous pressure-sensor dive profiles (`t_surface_start`, `t_peak_true`, `t_surface_end`) with usual-click boundaries on multi-region DTAGs to partition the `-0.3008` log-ratio into physical dive skewness vs. early ascent vocal cessation.

## Reproduction

```bash
python3 -I experiments/s429c-ascent-vs-descent-duration/score.py --self-test
python3 -I experiments/s429c-ascent-vs-descent-duration/score.py --data-dir "$D" --json-out "$D/t3521.json"
python3 -I experiments/s429c-ascent-vs-descent-duration/check.py --data-dir "$D" --score-json "$D/t3521.json"
```
