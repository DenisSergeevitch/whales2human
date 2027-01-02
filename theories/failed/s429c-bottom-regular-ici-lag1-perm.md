# T-4209 · Within-whale lag-1 persistence of bottom-phase regular click pace (>0.50 s) in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` under the frozen implemented second-endpoint shuffle (`G4 = +0.1063`, `p = 0.0691` on `499` pairs); a later check using whole-sequence shuffling on the same `499` pairs gives `+0.1960` (`p = 0.0014`, meeting `p < 0.01`). Stage 3; zero listener claim; reused `S429C`.
- **PR:** [#4209](https://github.com/DenisSergeevitch/whales2human/pull/4209)
- **Frozen plan:** [`experiments/s429c-bottom-regular-ici-lag1-perm/plan.md`](../../experiments/s429c-bottom-regular-ici-lag1-perm/plan.md) (committed in `2269c3909` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-bottom-regular-ici-lag1-perm/score.py) · [`check.py`](../../experiments/s429c-bottom-regular-ici-lag1-perm/check.py) (`CHECK_PASS counts_only=True (counts verified; numerical estimates not recomputed by check.py)`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090, T-4121–T-4125, T-4163–T-4167.

## Plain-language summary

Across consecutive deep `> 120 s` segments per tag (`>= 8` segments/tag) in `S429C`, does bottom-phase median regular click interval (`z >= 0.80 * max_seg_z`, strictly `(0.50, 2.50] s` excluding buzz-approach clicks, `>= 20` intervals) show positive lag-1 Spearman persistence above 200 within-tag shuffles? Across `48` qualifying tags (`562` items), `P1` is **`0.2314`** (`35/48` positive tags, `p = 0.0002`, 95% CI `[0.1265, 0.3290]`). Guards: `G1` `0.2191` (`U=48`, `p=0.0002`), `G2` `0.2704` (`U=40`, `p=0.0001`), `G3` `0.2363` (`U=48`, `p=0.0001`), `G4` `0.1063` (`U=44`, `p=0.0691`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Bottom clicks `z >= 0.80 * max_seg_z`, `>= 20` intervals in `(0.50, 2.50] s`, `>= 8` segs/tag.) | 48 | 562 | `0.2314` | `0.0002` | `35/48` | `[0.1265, 0.3290]` |
| **`G1`** (Stricter bottom zone `z >= 0.85 * max_seg_z` (`>= 8` segs/tag).) | 48 | 561 | `0.2191` | `0.0002` | `34/48` | `[0.1220, 0.3133]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag stats.) | 40 | 562 | `0.2704` | `0.0001` | `31/40` | `[0.1705, 0.3681]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 8` segs/tag).) | 48 | 540 | `0.2363` | `0.0001` | `35/48` | `[0.1327, 0.3332]` |
| **`G4`** (Consecutive segment pairs separated by `<= 3600 s` (`>= 7` pairs/tag).) | 44 | 499 | `0.1063` | `0.0691` | `27/44` | `[-0.0021, 0.2143]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Consecutive dives targeting the same prey depth (`T-4087`) and regular ICI scaling with two-way acoustic travel time / depth.
- **Next decisive test:** Test lag-1 bottom-phase ICI persistence after regressing out bottom depth on independent deployments.


**Post-hoc `G4` null-choice comparison & relation to `T-2961`:** In `score.py:140–164`, `G4` changes both the inter-segment elapsed-time cutoff (`<= 3600 s`, `499` eligible pairs) and the permutation null: `G4` shuffles only the **second endpoint** of each pair (`+0.1063`, `p = 0.0691`), whereas `P1` shuffles the **whole segment sequence**. Shuffling whole sequences as in `P1` while keeping the same `499` eligible pair positions gives **`+0.1960` (`p = 0.0014`)** with the same seeds, which would pass the `p < 0.01` threshold. Both results are retained here; the plan's sequence-level null corresponds to the whole-sequence shuffle, while the original `NOT_SUPPORTED` decision from the implemented second-endpoint shuffle is preserved for transparency. Note also that while `T-2961` (`theories/current/s429c-dive-depth-sequence-autocorr.md`, lines 6 and 46) also compares consecutive dives within a tag (including within-hour bouts), `T-2961` models mean log interval with adjusted autocorrelation whereas this test uses bottom-phase median regular ICI and a within-tag rank (Spearman) persistence statistic.

## Reproduction

```bash
python3 -I experiments/s429c-bottom-regular-ici-lag1-perm/score.py --self-test
python3 -I experiments/s429c-bottom-regular-ici-lag1-perm/score.py --data-dir "$D" --json-out "$D/t4209.json"
python3 -I experiments/s429c-bottom-regular-ici-lag1-perm/check.py --data-dir "$D" --score-json "$D/t4209.json"
```
