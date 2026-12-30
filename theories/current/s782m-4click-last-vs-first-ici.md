# T-4468 · Closing vs. opening interval ratio ln(ICI3 / ICI1) in 4-click Mediterranean codas (S782M)

- **Verdict:** `SUPPORTED` (Stage 3; coda interval structure; zero listener or next-move claim; reused catalogue)
- **PR:** [#4468](https://github.com/DenisSergeevitch/whales2human/pull/4468)
- **Frozen plan:** [`experiments/s782m-4click-last-vs-first-ici/plan.md`](../../experiments/s782m-4click-last-vs-first-ici/plan.md) (committed in `eca724fd4d` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s782m-4click-last-vs-first-ici/score.py) · [`check.py`](../../experiments/s782m-4click-last-vs-first-ici/check.py) (pure Python stdlib, `CHECK_PASS max_diff=2.220e-16`)

## Plain-language summary

In clean 4-click Mediterranean codas (`nclicks == 4`, `len(icis) == 3`) in `S782M`, is `ln(ICI3 / ICI1)` systematically nonzero across dates and basins (`BAL` vs. `HEL`)? Across `78` qualifying dates (`3181` items), `P1` averages **`0.9521`** (`78/78` positive, `p = 0.0001`, 95% CI `[0.8383, 1.0740]`). Guards: `G1` `1.0353` (`U=60`, `p=0.0001`), `G2` `0.8585` (`U=15`, `p=0.0002`), `G3` `0.6079` (`U=40`, `p=0.0001`), `G4` `1.3057` (`U=40`, `p=0.0001`). Outcome: **`SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (P1 (All clean codas)) | 78 | 3181 | `0.9521` | `0.0001` | `78/78` | `[0.8383, 1.0740]` |
| **`G1`** (G1 (Dense dates >= 15 codas)) | 60 | 2998 | `1.0353` | `0.0001` | `60/60` | `[0.9006, 1.1732]` |
| **`G2`** (G2 (Year-grouped)) | 15 | 3181 | `0.8585` | `0.0002` | `15/15` | `[0.7109, 1.0187]` |
| **`G3`** (G3 (`BAL` basin only)) | 40 | 1971 | `0.6079` | `0.0001` | `40/40` | `[0.5714, 0.6464]` |
| **`G4`** (G4 (`HEL` basin only)) | 40 | 1210 | `1.3057` | `0.0001` | `40/40` | `[1.1280, 1.4714]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused coda catalogue (`S782M`) without individual caller IDs or synchronized movement.
- **Next decisive test:** Replicate on an independent acoustic-tag coda dataset with verified caller identity.

## Reproduction

```bash
python3 -I experiments/s782m-4click-last-vs-first-ici/score.py --self-test
python3 -I experiments/s782m-4click-last-vs-first-ici/score.py --data-dir "$D" --json-out "$D/t4468.json"
python3 -I experiments/s782m-4click-last-vs-first-ici/check.py --data-dir "$D" --score-json "$D/t4468.json"
```
