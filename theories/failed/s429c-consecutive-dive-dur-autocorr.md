# T-3630 · Consecutive deep-dive clicking duration in `S429C` shows a weak positive link hidden by short-series negative bias; frozen zero-centered test did not pass (`48` tags, `40` recording days)

- **Verdict:** `NOT_SUPPORTED` under the frozen zero-centered test (post-hoc within-tag dive-order permutation shows a weak positive link masked by short-series negative bias, with `G4` depth-residualized still missing `p < 0.01`; Stage 3; individual foraging bout persistence; zero listener or social-call claim; reused recordings)
- **PR:** [#3630](https://github.com/DenisSergeevitch/whales2human/pull/3630)
- **Frozen plan:** [`experiments/s429c-consecutive-dive-dur-autocorr/plan.md`](../../experiments/s429c-consecutive-dive-dur-autocorr/plan.md) (committed in `527967722` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-consecutive-dive-dur-autocorr/score.py) · [`check.py`](../../experiments/s429c-consecutive-dive-dur-autocorr/check.py) (pure Python stdlib, max diff `1.388e-17`) · post-hoc permutation bias check: [`posthoc_perm_bias.py`](../../experiments/s429c-consecutive-dive-dur-autocorr/posthoc_perm_bias.py)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Within an individual whale's foraging sequence (`>= 6` consecutive deep-dive pairs per tag, `max_dive_z >= 200 m`, active clicking duration `dive_dur >= 300 s` measured from first to last click, `>= 30` clicks, separated by `120 < gap <= 3600 s`), does clicking duration persist from one dive to the next? **The frozen zero-centered test did not pass (`NOT_SUPPORTED`), but a post-hoc random-order permutation check (suggested in review by `@crimeacs`) shows a weak positive link hidden by short-series negative bias.** Across `48` qualifying listed tags (`40` recording days, `470` dive pairs), raw lag-1 Spearman `rho(dive_dur_k, dive_dur_{k+1})` is `+0.0696` (`28/48` positive, sign-flip against `0`: `p = 0.1858`, 95% CI `[-0.0289, +0.1683]`), and every pre-registered guard failed `p < 0.01` against `0`. However, because short series (`~10` pairs/tag) have a finite-sample negative lag-1 bias of `~ -0.10`, permuting dive order within each tag (`5,000` permutations keeping the same pair indices) yields a random-order null of `-0.1009` rather than `0`, putting the observed `P1` at `+0.1705` above chance (`p_perm = 0.0004`, 95% tag-bootstrap CI `[+0.0711, +0.2680]`). Even against random order, depth-residualized `G4` weakens to `+0.1214` (`p_perm = 0.0152`, still missing `0.01`), and detrending or local 4-neighbor shuffling reduces the excess to `+0.097`/`+0.095`, consistent with neighboring-dive max-depth persistence (`+0.2652` raw, `+0.3661` over random order) and slow drift carrying much of the link.

## Observed results vs. pre-registered guards (frozen zero-centered test)

| Spec | Metric | Unit | Units | Pairs | `mean_stat` | `p_val` (vs. 0) | Pos units | 95% boot CI |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (`max_z >= 200 m`)** | Spearman `rho` | Tag | 48 | 470 | `+0.0696` | `0.1858` | `28/48` | `[-0.0289, +0.1683]` |
| **`G1` (Pearson `ln(dur)`)** | Pearson `r` | Tag | 48 | 470 | `+0.1188` | `0.0158` | `30/48` | `[+0.0270, +0.2101]` |
| **`G2` (recording-day cluster)** | Spearman `rho` | Day (`48` tags) | 40 | 470 | `+0.0811` | `0.1682` | `22/40` | `[-0.0307, +0.1908]` |
| **`G3` (`max_z >= 400 m`)** | Spearman `rho` | Tag | 45 | 433 | `+0.0422` | `0.4207` | `25/45` | `[-0.0572, +0.1430]` |
| **`G4` (depth-residualized)** | Spearman `rho` | Tag | 48 | 470 | `+0.0223` | `0.6600` | `27/48` | `[-0.0790, +0.1196]` |

## Post-hoc within-tag dive-order permutation check (`posthoc_perm_bias.py`, `5,000` permutations)

Chosen after seeing the frozen score (per `@crimeacs`'s review): shuffling the qualifying dives of each tag in random order while keeping the same pair indices measures the exact finite-sample lag-1 null on these short tags.

| Check | Units | Observed | Random-order null | Excess (`obs - null`) | 95% boot CI of excess | `p_perm` (vs. random order) |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: |
| **`P1`** | 48 tags | `+0.0696` | `-0.1009` | `+0.1705` | `[+0.0711, +0.2680]` | `0.0004` |
| **`G1` (Pearson `ln(dur)`)** | 48 tags | `+0.1188` | `-0.0996` | `+0.2185` | `[+0.1264, +0.3121]` | `0.0002` |
| **`G2` (day-clustered)** | 40 days | `+0.0811` | `-0.1011` | `+0.1822` | `[+0.0772, +0.2899]` | `0.0002` |
| **`G3` (`>= 400 m`)** | 45 tags | `+0.0422` | `-0.1032` | `+0.1454` | `[+0.0450, +0.2460]` | `0.0028` |
| **`G4` (depth-residualized)** | 48 tags | `+0.0223` | `-0.0992` | `+0.1214` | `[+0.0214, +0.2154]` | `0.0152` |
| **`P1` linearly detrended** | 48 tags | `-0.0859` | `-0.1828` | `+0.0968` | `[+0.0147, +0.1833]` | `0.0414` |
| **`P1` 4-neighbor block shuffle** | 48 tags | `+0.0696` | `-0.0258` | `+0.0954` | `[+0.0204, +0.1710]` | `0.0206` |
| **Neighboring-dive `max_dive_z`** | 48 tags | `+0.2652` | `-0.1009` | `+0.3661` | `[+0.2559, +0.4737]` | `0.0002` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Two caveats govern the post-hoc excess: (1) `dive_dur` here is active clicking duration (first to last click), not total submerged dive duration, and (2) much of the link tracks neighboring-dive depth persistence (`+0.3661` over random order) and slow within-tag drift (detrending or 4-neighbor block shuffling halves the excess to `+0.095`–`+0.097`, and depth-residualized `G4` misses `p < 0.01` at `p_perm = 0.0152`). The same short-series negative bias affects any neighbor-to-neighbor score on short tags (including `s429c-dive-depth-sequence-autocorr`).
- **Next decisive test:** Pre-register a within-tag permutation-referenced (and detrended + depth-residualized) test of total submerged dive duration on unseen multi-day archival tags (`>= 30` consecutive dives per whale) with continuous pressure-sensor surface crossings.

## Reproduction

```bash
python3 -I experiments/s429c-consecutive-dive-dur-autocorr/score.py --self-test
python3 -I experiments/s429c-consecutive-dive-dur-autocorr/score.py --data-dir "$D" --json-out "$D/t3630.json"
python3 -I experiments/s429c-consecutive-dive-dur-autocorr/check.py --data-dir "$D" --score-json "$D/t3630.json"
python3 -I experiments/s429c-consecutive-dive-dur-autocorr/posthoc_perm_bias.py --data-dir "$D"
```
