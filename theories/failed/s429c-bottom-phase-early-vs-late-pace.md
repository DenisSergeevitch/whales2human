# T-4121 · Depth-matched early vs. late bottom-phase click pace in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4121](https://github.com/DenisSergeevitch/whales2human/pull/4121)
- **Frozen plan:** [`experiments/s429c-bottom-phase-early-vs-late-pace/plan.md`](../../experiments/s429c-bottom-phase-early-vs-late-pace/plan.md) (committed in `ae1285538` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-bottom-phase-early-vs-late-pace/score.py) · [`check.py`](../../experiments/s429c-bottom-phase-early-vs-late-pace/check.py) (`CHECK_PASS max_diff=3.469e-18`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks on `S429C`: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090.

## Plain-language summary

Within deep `> 120 s` click segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`) restricted strictly to bottom-phase clicks (`z >= 0.80 * max_seg_z`) and depth-matched halves (`abs(mean_z_late - mean_z_early) < 50 m`), does `ln(med_ICI_late / med_ICI_early)` over intervals in `(0.20, 2.50] s` (`>= 10` per half) differ systematically from zero across `S429C` tags? Across `90` qualifying tags (`717` items), `P1` is **`0.0089`** (`45/90` positive tags, `p = 0.2254`, 95% CI `[-0.0044, 0.0238]`). Guards: `G1` `0.0031` (`U=72`, `p=0.7255`), `G2` `0.0122` (`U=66`, `p=0.2062`), `G3` `0.0100` (`U=87`, `p=0.1806`), `G4` `-0.0031` (`U=90`, `p=0.4197`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Bottom-phase clicks `z >= 0.80 * max_seg_z`, `max_seg_z >= 200 m`, `abs(dz) < 50 m`, `>= 10` intervals in `(0.20, 2.50] s` per half (`>= 3` segs/tag).) | 90 | 717 | `0.0089` | `0.2254` | `45/90` | `[-0.0044, 0.0238]` |
| **`G1`** (Tighter depth match `abs(dz) < 25 m` (`>= 3` segs/tag).) | 72 | 442 | `0.0031` | `0.7255` | `33/72` | `[-0.0129, 0.0194]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag means.) | 66 | 717 | `0.0122` | `0.2062` | `35/66` | `[-0.0052, 0.0313]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 3` segs/tag).) | 87 | 678 | `0.0100` | `0.1806` | `45/87` | `[-0.0031, 0.0257]` |
| **`G4`** (Exclude buzz-approach intervals (`<= 0.50 s`), keeping only `(0.50, 2.50] s` (`>= 10` per half, `>= 3` segs/tag).) | 90 | 701 | `-0.0031` | `0.4197` | `42/90` | `[-0.0101, 0.0042]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Residual short buzz-approach intervals (`<= 0.50 s`, explicitly removed in `G4`) or residual micro-depth differences (`abs(dz) < 25 m` in `G1`).
- **Next decisive test:** Test early vs. late bottom-phase pace on continuous-pressure DTAGs with prey-buzz events explicitly annotated and removed.

## Reproduction

```bash
python3 -I experiments/s429c-bottom-phase-early-vs-late-pace/score.py --self-test
python3 -I experiments/s429c-bottom-phase-early-vs-late-pace/score.py --data-dir "$D" --json-out "$D/t4121.json"
python3 -I experiments/s429c-bottom-phase-early-vs-late-pace/check.py --data-dir "$D" --score-json "$D/t4121.json"
```
