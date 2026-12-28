# T-3521 · Post-peak acoustic duration is shorter than pre-peak acoustic duration in deep `S429C` dives (`94` tags, `69` recording days)

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging dive timing; zero listener or social-call claim; reused recordings)
- **PR:** [#3521](https://github.com/DenisSergeevitch/whales2human/pull/3521)
- **Frozen plan:** [`experiments/s429c-ascent-vs-descent-duration/plan.md`](../../experiments/s429c-ascent-vs-descent-duration/plan.md) (committed in `757cff5b8` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-ascent-vs-descent-duration/score.py) · [`check.py`](../../experiments/s429c-ascent-vs-descent-duration/check.py) (pure Python stdlib, max diff `5.551e-17`)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags in `P1`, `G1`–`G3`; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

In deep foraging dives (`max_dive_z >= 200 m`, acoustic duration `>= 300 s`, `>= 30` usual clicks), is the acoustic time *after* reaching maximum dive depth (`t_post = t_last_usual - t_peak`) systematically shorter than the acoustic time *before* maximum depth (`t_pre = t_peak - t_first_usual`)? **Yes.** Across `94` qualifying listed tags (`851` dives, `69` recording-day clusters), the log-ratio `d_t = ln(t_post / t_pre)` averages **`-0.3008`** (`p = 0.0001`, `24/94` positive, `70/94` negative, 95% CI `[-0.3814, -0.2186]`, corresponding to geometric mean `t_post / t_pre = 0.740`, or ~26% shorter post-peak acoustic time). The asymmetry holds across every pre-registered guard — very deep dives `>= 400 m` (`-0.3207`, `p = 0.0001`), recording-day clustering (`69` days: `-0.3150`, `p = 0.0001`, `56/69` negative), dropping each tag's final acoustic segment (`-0.2609`, `p = 0.0001`, showing the result persists without the final segments), and all `150` `clall.txt` tags (`-0.2656`, `p = 0.0001`) — and is negative in all 7 regions (post-hoc descriptive breakdown).

**Post-hoc threshold-depth check (added after review by `@crimeacs`, refined per `@DenisSergeevitch`):** Cutting each of the `851` frozen dives at the first and last marked click at or deeper than `d_cut = max(z_first, z_last)` (via `posthoc_equal_depth.py`) removes the shortfall: `ln(after / before)` moves from **`-0.3008`** (`24/94` pos) to **`+0.1142`** (`52/94` pos, 95% CI `[+0.0249, +0.2086]`; `G1` `+0.1089`, `G2` `69` days `+0.1244`, `G3` drop-last `+0.1041`, `G4` all `124` tags `+0.0961`). Because this discrete rule picks marked clicks at or deeper than `d_cut`, the two endpoints can differ in depth (`P1`: median `0.27 m`, 90th pct `1.06 m`, `6/851` dives `> 50 m`, max `154.06 m` on `sw03_253b`; `G4`: `23/1,355` dives `> 50 m`). Linearly interpolating crossing times at `d_cut` gives virtually identical values (`P1`: **`+0.1133`**, `G2`: `+0.1216`, `G4`: `+0.0931`). Thus, while the last click is deeper than the first in `93/94` tags (median `+288.8 m`), what this file supports is that **the post-peak shortfall disappears when both sides are cut at about the same depth threshold**; depth at marked clicks alone cannot establish the true dive peak or rule out physical asymmetry or tag detachment.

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

### Post-hoc threshold-depth comparison (added after review by `@crimeacs`, refined per `@DenisSergeevitch`)

*Chosen after seeing the frozen result; reproducible via `python3 -I experiments/s429c-ascent-vs-descent-duration/posthoc_equal_depth.py --data-dir "$D"` (separate from frozen `score.py`/`check.py`, which cover only the frozen result). Cuts each dive at the first and last marked click with `z >= d_cut = max(z_first, z_last)` and checks linear interpolation of crossing times at `d_cut`:*

| Cohort (same frozen dives) | Units | Dives (`eq`) | Threshold rule `ln(after/before)` | Linear interp at `d_cut` | Endpoint mismatch median / max (`>50 m`) | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | :--- |
| `P1` (`>= 200 m`, listed) | 94 tags | 851 | `+0.1142` | `+0.1133` | `0.27 m` / `154.06 m` (`6`) | `52/94` | `[+0.0249, +0.2086]` |
| `G1` (`>= 400 m`, listed) | 92 tags | 811 | `+0.1089` | `+0.1078` | `0.27 m` / `154.06 m` (`5`) | `53/92` | `[+0.0106, +0.2071]` |
| `G2` (recording-day cluster) | 69 days | 851 | `+0.1244` | `+0.1216` | `0.27 m` / `154.06 m` (`6`) | `38/69` | `[+0.0378, +0.2210]` |
| `G3` (drop final dive) | 88 tags | 762 | `+0.1041` | `+0.1042` | `0.27 m` / `154.06 m` (`6`) | `49/88` | `[+0.0038, +0.2006]` |
| `G4` (all `clall.txt` tags) | 124 tags | 1,355 | `+0.0961` | `+0.0931` | `0.34 m` / `154.06 m` (`23`) | `66/124` | `[+0.0234, +0.1726]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Under the post-hoc threshold-depth rule (`z >= max(z_first, z_last)` — and linearly interpolated at `d_cut`), the `-0.3008` post-peak acoustic shortfall disappears (`+0.1142` / `+0.1133`, `52/94` tags positive), consistent with whales stopping clicking deeper on ascent (`T-2978`, `93/94` tags stop deeper). However, `clall.txt` records depth only at marked click timestamps (no continuous pressure-sensor profile), so depth at marked clicks alone cannot establish the true dive peak or rule out physical dive-shape asymmetry or tag detachment.
- **Next decisive test:** Pair continuous pressure-sensor dive profiles (`t_surface_start`, `t_peak_true`, `t_surface_end`) with usual-click boundaries on multi-region DTAGs to test whether full surface-to-surface dive profiles are symmetric once the silent ascent leg is included.

## Reproduction

```bash
python3 -I experiments/s429c-ascent-vs-descent-duration/score.py --self-test
python3 -I experiments/s429c-ascent-vs-descent-duration/score.py --data-dir "$D" --json-out "$D/t3521.json"
python3 -I experiments/s429c-ascent-vs-descent-duration/check.py --data-dir "$D" --score-json "$D/t3521.json"
python3 -I experiments/s429c-ascent-vs-descent-duration/posthoc_equal_depth.py --data-dir "$D"
```
