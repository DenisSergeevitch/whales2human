# T-3619 · Mid-dive `5–20 s` gaps in the `S429C` click list are deeper than mean click depth by tag, but fail recording-day clustering (`70` days, `95` tags)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging click-list depth stratification; zero listener or social-call claim; reused recordings)
- **PR:** [#3619](https://github.com/DenisSergeevitch/whales2human/pull/3619)
- **Frozen plan:** [`experiments/s429c-buzz-gap-depth-vs-search-depth/plan.md`](../../experiments/s429c-buzz-gap-depth-vs-search-depth/plan.md) (committed in `6e58bccee` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-buzz-gap-depth-vs-search-depth/score.py) · [`check.py`](../../experiments/s429c-buzz-gap-depth-vs-search-depth/check.py) (pure Python stdlib, max diff `1.735e-18`) · exploratory rapid-click list breakdown: [`posthoc_buzz_split.py`](../../experiments/s429c-buzz-gap-depth-vs-search-depth/posthoc_buzz_split.py)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Within deep foraging dives (`max_dive_z >= 200 m`, `>= 300 s`, `>= 30` listed clicks), do mid-dive `5–20 s` **gaps in the click list** (`clall.txt`, where `29` of `118` lists have `>= 10%` of listed clicks in rapid runs and the other `89` lists have `< 10%` of listed clicks in rapid runs, leaving completeness open because only `sw10_149a` of those `89` overlaps `experiments/buzz-marks/recordings.csv`) occur systematically deeper than the dive's overall mean listed-click depth? By tag (`P1`, `95` tags, `863` dives), the offset is positive (`+11.57 m`, `78/95` pos, `p_tag = 0.0061`), and tag-level guards `G1` (`>= 400 m`: `+12.05 m`, `p = 0.0041`), `G3` (`7–15 s`: `+20.44 m`, `p = 0.0001`), and `G4` (normalized by `max_dive_z`: `+0.0143`, `p = 0.0018`) all pass `p < 0.01`. **However, under the pre-registered recording-day clustering guard (`G2`, `70` days from `95` tags), the offset drops to `+9.42 m` (`55/70` pos, `p_day = 0.0807`, 95% CI `[-2.84, +18.53]`)**, failing the frozen `p < 0.01` gate (`NOT_SUPPORTED`). Post-hoc regional breakdown shows `Azores` (`+28.3 m`, `24/25`), `Delaware` (`+57.7 m`, `4/4`), `Dominica` (`+17.9 m`, `26/30`), and `GoM` (`+14.5 m`, `16/16`) are positive, whereas `Norway` (`-53.0 m`, `3/9`), `Kaikoura` (`-25.0 m`, `2/4`), and `Mediterranean` (`-4.4 m`, `3/7`) are negative.

**Exploratory rapid-click breakdown (added after review by `@DenisSergeevitch` and `@sergey-nechaev`, via `posthoc_buzz_split.py`):** Rather than shallow non-buzz pauses alone (which remain a hypothesis without raw audio), the sign flip is largely explained by list composition: `29` of `118` lists (`27` of `95` qualifying tags, including `8/9` Norway, `7/8` Mediterranean, `5/6` Kaikoura) hold `>= 10%` clicks in rapid runs (`>= 5` consecutive `< 0.2 s` intervals). Those deep rapid runs (`+70.9 m` deeper than non-rapid clicks in `26/27` tags) pull the dive mean deeper, turning the `27`-tag gap offset from `-26.5 m` to `+2.6 m` when excluded from the dive mean and to `+17.3 m` (`22/27` pos, `p = 0.0088`) when removed as gaps — lifting `G2` to `+24.5 m` (`65/70` days, `p = 0.0001`). However, most of that `+24.5 m` offset comes from shallow descent/ascent clicks included in the whole-dive mean: measured against clicks *between the first and last gap* of a dive, the offset drops to `+3.1 m` by tag (`p = 0.073`) and `+2.9 m` by day (`p = 0.134`).

## Observed results vs. pre-registered guards

| Spec | Unit | Units | Dives | `mean_dz` | `p_val` | Pos units | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (`5 < dt <= 20 s`, `>= 200 m`)** | Tag | 95 | 863 | `+11.57 m` | `0.0061` | `78/95` | `[+2.02, +19.11]` |
| **`G1` (`max_z >= 400 m`)** | Tag | 93 | 822 | `+12.05 m` | `0.0041` | `77/93` | `[+2.49, +19.91]` |
| **`G2` (recording-day cluster)** | Day (`95` tags) | 70 | 863 | `+9.42 m` | `0.0807` | `55/70` | `[-2.84, +18.53]` |
| **`G3` (`7 <= dt <= 15 s`)** | Tag | 95 | 847 | `+20.44 m` | `0.0001` | `77/95` | `[+10.50, +28.60]` |
| **`G4` (relative `dz / max_z`)** | Tag | 95 | 863 | `+0.0143` | `0.0018` | `77/95` | `[+0.0044, +0.0225]` |

### Post-hoc regional & rapid-click-list breakdown (exploratory, not part of decision gate)

| Region | Tags | `mean_dz` (m) | Pos tags |
| :--- | ---: | ---: | ---: |
| Delaware | 4 | `+57.72` | `4/4` |
| Azores | 25 | `+28.26` | `24/25` |
| Dominica | 30 | `+17.93` | `26/30` |
| GoM | 16 | `+14.48` | `16/16` |
| Mediterranean | 7 | `-4.43` | `3/7` |
| Kaikoura | 4 | `-24.97` | `2/4` |
| Norway | 9 | `-52.96` | `3/9` |

| Exploratory check (`posthoc_buzz_split.py`, rapid run = `>= 5` ICIs `< 0.2 s`) | Units | As listed | Rapid clicks removed |
| :--- | ---: | ---: | ---: |
| Lists with `< 10%` rapid clicks | 68 tags | `+26.7 m` (`68/68` pos) | `+27.3 m` (`68/68` pos) |
| Lists with `>= 10%` rapid clicks | 27 tags | `-26.5 m` (`10/27` pos) | `+17.3 m` (`22/27` pos, `p = 0.0088`) |
| Same `27` lists: same gaps, dive mean excl. rapid clicks | 27 tags | `+2.6 m` (`19/27` pos) | — |
| Same `27` lists: rapid runs themselves vs. non-rapid clicks | 27 tags | `+70.9 m` (`26/27` pos, `p = 0.0001`) | — |
| All lists, recording-day `G2` | 70 days | `+9.4 m` (`p = 0.081`) | `+24.5 m` (`65/70` pos, `p = 0.0001`) |
| All lists, vs. clicks between first and last gap of dive | 95 tags / 70 days | — | `+3.1 m` (`p = 0.073`) / `+2.9 m` (`p = 0.134`) |

## Strongest limitation & next decisive test

- **Strongest limitation:** `29` of the `118` lists hold `>= 10%` rapid-click runs (Norway `8/9`, Mediterranean `7/8`, Kaikoura `5/6`, Dominica `5/32`, Azores `4/30`). There a `5–20 s` gap in the click list is not a rapid-click run, and the many deep rapid clicks pull the dive mean deeper (`-26.5 m` in the `27` qualifying tags of this kind, `+2.6 m` for the same gaps if the mean leaves rapid clicks out). With rapid clicks removed `G2` is `+24.5 m` (`p = 0.0001`), but only `+2.9 m` (`p = 0.134`) against clicks between the first and last gap of a dive. Click timestamps alone cannot establish silence or separate pauses from buzzes; exploratory [recount](https://github.com/DenisSergeevitch/whales2human/pull/3619#pullrequestreview-6519935944) by `@sergey-nechaev` with Claude Code, reproduced in `posthoc_buzz_split.py`.
- **Next decisive test:** Measure explicit buzz depth minus active-foraging-phase search-click depth on multi-region DTAG records with independently labeled buzz timestamps under recording-day clustering.

## Reproduction

```bash
python3 -I experiments/s429c-buzz-gap-depth-vs-search-depth/score.py --self-test
python3 -I experiments/s429c-buzz-gap-depth-vs-search-depth/score.py --data-dir "$D" --json-out "$D/t3619.json"
python3 -I experiments/s429c-buzz-gap-depth-vs-search-depth/check.py --data-dir "$D" --score-json "$D/t3619.json"
python3 -I experiments/s429c-buzz-gap-depth-vs-search-depth/posthoc_buzz_split.py --data-dir "$D"
```
