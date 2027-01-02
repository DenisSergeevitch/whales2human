# T-4167 · Within-whale permutation-referenced lag-1 acoustic-segment duration persistence in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4167](https://github.com/DenisSergeevitch/whales2human/pull/4167)
- **Frozen plan:** [`experiments/s429c-segment-duration-lag1-perm/plan.md`](../../experiments/s429c-segment-duration-lag1-perm/plan.md) (committed in `3dbbb0308` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-segment-duration-lag1-perm/score.py) · [`check.py`](../../experiments/s429c-segment-duration-lag1-perm/check.py) (`CHECK_PASS counts_only=True (counts verified; numerical estimates not recomputed by check.py)`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090, T-4121–T-4125.

## Plain-language summary

Across consecutive deep `> 120 s` segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`) per tag (`>= 8` segments/tag) in `S429C`, does segment duration (`t[-1] - t[0]`) show positive lag-1 Spearman persistence above 200 within-tag permutations? Across `49` qualifying tags (`570` items), `P1` is **`0.1535`** (`35/49` positive tags, `p = 0.0024`, 95% CI `[0.0588, 0.2470]`). Guards: `G1` `0.1535` (`U=49`, `p=0.0041`), `G2` `0.1602` (`U=41`, `p=0.0047`), `G3` `0.1672` (`U=49`, `p=0.0020`), `G4` `0.0752` (`U=44`, `p=0.1432`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Segments `>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m` (`>= 8` segs/tag).) | 49 | 570 | `0.1535` | `0.0024` | `35/49` | `[0.0588, 0.2470]` |
| **`G1`** (Restricted to `>= 50` clicks (`>= 8` segs/tag).) | 49 | 570 | `0.1535` | `0.0041` | `35/49` | `[0.0583, 0.2514]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag stats.) | 41 | 570 | `0.1602` | `0.0047` | `30/41` | `[0.0532, 0.2652]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 8` segs/tag).) | 49 | 548 | `0.1672` | `0.0020` | `34/49` | `[0.0692, 0.2686]` |
| **`G4`** (Only consecutive segment pairs separated by `<= 3600 s` (`>= 7` pairs/tag; paired lag-1 excess).) | 44 | 501 | `0.0752` | `0.1432` | `24/44` | `[-0.0225, 0.1757]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Slowly varying bathymetry, prey-layer depth (`T-4087`), or diel foraging cycles over multi-hour deployments.
- **Next decisive test:** Test dive-duration persistence after controlling for local bathymetry and consecutive-dive depth (`T-4087`).


**Post-hoc `G4` null-choice comparison:** In `score.py:132–152`, `G4` changes both the inter-segment elapsed-time cutoff (`<= 3600 s`, `501` eligible pairs) and the permutation null: `G4` shuffles only the **second endpoint** of each pair (null mean `-0.0028`, observed `+0.0724`, excess `+0.0752`, `p = 0.1432`), whereas `P1` shuffles the **whole segment sequence**. Re-running `G4` with whole-sequence shuffling while holding the same `501` eligible pair positions fixed gives null mean `-0.0930` and excess **`+0.1654` (`p = 0.0025`)**. The planned `NOT_SUPPORTED` verdict is retained, qualified as **null-dependent**: the only failing guard (`G4`) depends on which permutation null is used, not on the 1-hour restriction alone.

## Reproduction

```bash
python3 -I experiments/s429c-segment-duration-lag1-perm/score.py --self-test
python3 -I experiments/s429c-segment-duration-lag1-perm/score.py --data-dir "$D" --json-out "$D/t4167.json"
python3 -I experiments/s429c-segment-duration-lag1-perm/check.py --data-dir "$D" --score-json "$D/t4167.json"
```
