# T-4087 · Permutation-referenced lag-1 autocorrelation of deepest listed click depth per segment in S429C (`48` tags)

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging click-segment dynamics; zero listener or social-call claim; reused recordings)
- **PR:** [#4087](https://github.com/DenisSergeevitch/whales2human/pull/4087)
- **Frozen plan:** [`experiments/s429c-segment-max-depth-lag1-perm/plan.md`](../../experiments/s429c-segment-max-depth-lag1-perm/plan.md) (committed in `7526ee809` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-segment-max-depth-lag1-perm/score.py) · [`check.py`](../../experiments/s429c-segment-max-depth-lag1-perm/check.py) (pure Python stdlib, max diff `5.551e-17`)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Across consecutive deep `> 120 s`-delimited click segments (`>= 6` pairs/tag, `120 < gap <= 3600 s`) in `S429C`, does deepest listed click depth (`max_seg_z`) exhibit positive lag-1 autocorrelation above the exact within-tag random-order permutation null (`2,000` permutations keeping pair indices, correcting short-series negative bias)? Across `48` qualifying listed tags (`470` observations), `P1` is **`+0.3650`** (`38/48` positive tags, `p = 0.0005`, 95% CI `[+0.2563, +0.4701]`), with guards `G1` `+0.3682` (`p = 0.0005`), `G2` `+0.3276` (`p = 0.0005`), `G3` `+0.3503` (`p = 0.0005`), `G4` `+0.2337` (`p = 0.0005`), yielding **`SUPPORTED`** under the frozen `p < 0.01` rule across `P1` and `G1`–`G4`.

## Observed results vs. pre-registered guards

| Spec | Units | Observations | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All listed clicks (`max_seg_z >= 200 m`), excess over within-tag permutation null, by tag) | 48 | 470 | `+0.3650` | `0.0005` | `38/48` | `[+0.2563, +0.4701]` |
| **`G1`** (Rapid-click runs removed (`>= 5` consecutive ICIs `< 0.2 s` stripped before segmenting)) | 48 | 472 | `+0.3682` | `0.0005` | `37/48` | `[+0.2597, +0.4746]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`)) | 40 | 470 | `+0.3276` | `0.0005` | `30/40` | `[+0.2063, +0.4380]` |
| **`G3`** (Deeper segments (`max_seg_z >= 400 m`)) | 45 | 433 | `+0.3503` | `0.0005` | `35/45` | `[+0.2355, +0.4631]` |
| **`G4`** (Linearly detrended within each tag (removing linear drift from both observed and permuted series)) | 48 | 470 | `+0.2337` | `0.0005` | `35/48` | `[+0.1340, +0.3313]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Segmenting `clall.txt` by `> 120 s` gaps can split a single dive (`T-3524`), and nonlinear bathymetric or water-mass drift along a whale's track can still induce positive lag-1 depth similarity beyond linear detrending (`G4`).
- **Next decisive test:** Test lag-1 maximum dive depth persistence on multi-day pressure-sensor tags while controlling for local seafloor bathymetry.



**Implementation thresholds and exploratory `> 420 s` pause sensitivity (@sergey-nechaev):** Note that `score.py` additionally requires each segment to contain `>= 30` clicks and span `>= 300 s` (without those two code-level thresholds, the plan text alone gives `55` tags, `564` pairs, `+0.321`, same verdict). As an exploratory check against within-dive splitting at `120 s`, raising the inter-segment pause threshold to `> 420 s` preserves the positive autocorrelation (`P1 = +0.388`, `55` tags, `546` pairs; `G2 = +0.346`, `43` days; `G4 = +0.242`, CI `[0.15, 0.33]`).

## Reproduction

```bash
python3 -I experiments/s429c-segment-max-depth-lag1-perm/score.py --self-test
python3 -I experiments/s429c-segment-max-depth-lag1-perm/score.py --data-dir "$D" --json-out "$D/t4087.json"
python3 -I experiments/s429c-segment-max-depth-lag1-perm/check.py --data-dir "$D" --score-json "$D/t4087.json"
```
