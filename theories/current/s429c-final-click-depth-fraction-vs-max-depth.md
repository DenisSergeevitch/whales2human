# T-4124 · Within-whale deepest listed click depth vs. final-click depth fraction (z_last / max_seg_z) in S429C (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S429C` data** (Stage 3; all 5 pre-registered specs met `p < 0.01` with consistent sign on reused recordings with no held-out split; zero listener or next-move claim)
- **PR:** [#4124](https://github.com/DenisSergeevitch/whales2human/pull/4124)
- **Frozen plan:** [`experiments/s429c-final-click-depth-fraction-vs-max-depth/plan.md`](../../experiments/s429c-final-click-depth-fraction-vs-max-depth/plan.md) (committed in `fed493ebc` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-final-click-depth-fraction-vs-max-depth/score.py) · [`check.py`](../../experiments/s429c-final-click-depth-fraction-vs-max-depth/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks on `S429C`: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090.

## Plain-language summary

Within deep `> 120 s` segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`) in `S429C`, does deepest listed click depth (`max_seg_z`) predict the fractional depth at which clicking stops (`z_last / max_seg_z`) within each whale? Across `70` qualifying tags (`759` items), `P1` is **`-0.3321`** (`12/70` positive tags, `p = 0.0001`, 95% CI `[-0.4249, -0.2367]`). Guards: `G1` `-0.3321` (`U=70`, `p=0.0001`), `G2` `-0.3261` (`U=55`, `p=0.0001`), `G3` `-0.3357` (`U=67`, `p=0.0001`), `G4` `-0.3065` (`U=67`, `p=0.0001`). Outcome: **`Exploratory`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Segments `>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m` (`>= 6` segs/tag).) | 70 | 759 | `-0.3321` | `0.0001` | `12/70` | `[-0.4249, -0.2367]` |
| **`G1`** (Restricted to `>= 50` clicks (`>= 6` segs/tag).) | 70 | 759 | `-0.3321` | `0.0001` | `12/70` | `[-0.4219, -0.2340]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag correlations.) | 55 | 759 | `-0.3261` | `0.0001` | `8/55` | `[-0.4222, -0.2221]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 6` segs/tag).) | 67 | 717 | `-0.3357` | `0.0001` | `11/67` | `[-0.4327, -0.2309]` |
| **`G4`** (Restricted to segments opening shallow (`z_first <= 0.50 * max_seg_z`, `>= 6` segs/tag).) | 67 | 702 | `-0.3065` | `0.0001` | `10/67` | `[-0.3965, -0.2120]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Mechanical `1 / max_seg_z` denominator coupling if whales stop clicking at a fixed absolute ascent depth (e.g. ~200–300 m) regardless of max depth.
- **Next decisive test:** Test absolute cessation depth `z_last` vs. `max_dive_z` on continuous-pressure DTAGs with independent surface-to-surface dive boundaries.



**Absolute-depth comparison (`z_last` vs. `max_seg_z`):** On the exact same `759` segments, the within-tag rank correlation between absolute final-listed-click depth (`z_last`) and `max_seg_z` is **`+0.3467`**, compared with **`-0.3321`** (`-0.3261` day-grouped) for the ratio `z_last / max_seg_z`. This sign flip shows that the shared denominator (`max_seg_z`) drives the negative fractional association; furthermore, click-list gaps do not establish when a whale actually stopped clicking, so the measurement strictly refers to the final listed click.

## Reproduction

```bash
python3 -I experiments/s429c-final-click-depth-fraction-vs-max-depth/score.py --self-test
python3 -I experiments/s429c-final-click-depth-fraction-vs-max-depth/score.py --data-dir "$D" --json-out "$D/t4124.json"
python3 -I experiments/s429c-final-click-depth-fraction-vs-max-depth/check.py --data-dir "$D" --score-json "$D/t4124.json"
```
