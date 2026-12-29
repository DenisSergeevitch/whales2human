# T-4469 · Closing vs. opening interval ratio ln(ICI2 / ICI1) in 3-click Mediterranean codas (S782M)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; coda interval structure; zero listener or next-move claim; reused catalogue)
- **PR:** [#4469](https://github.com/DenisSergeevitch/whales2human/pull/4469)
- **Frozen plan:** [`experiments/s782m-3click-last-vs-first-ici/plan.md`](../../experiments/s782m-3click-last-vs-first-ici/plan.md) (committed in `42ee4e07b7` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s782m-3click-last-vs-first-ici/score.py) · [`check.py`](../../experiments/s782m-3click-last-vs-first-ici/check.py) (pure Python stdlib, `CHECK_PASS max_diff=1.110e-16`)

## Plain-language summary

In clean 3-click Mediterranean codas (`nclicks == 3`, `len(icis) == 2`) in `S782M`, is `ln(ICI2 / ICI1)` systematically nonzero across dates and basins (`BAL` vs. `HEL`)? Across `22` qualifying dates (`336` items), `P1` averages **`0.5333`** (`22/22` positive, `p = 0.0001`, 95% CI `[0.3981, 0.6945]`). Guards: `G1` `0.6589` (`U=12`, `p=0.0004`), `G2` `0.4812` (`U=11`, `p=0.0017`), `G3` `0.4705` (`U=18`, `p=0.0001`), `G4` `0.8139` (`U=4`, `p=0.1247`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (P1 (All clean codas)) | 22 | 336 | `0.5333` | `0.0001` | `22/22` | `[0.3981, 0.6945]` |
| **`G1`** (G1 (Dense dates >= 15 codas)) | 12 | 240 | `0.6589` | `0.0004` | `12/12` | `[0.4692, 0.9106]` |
| **`G2`** (G2 (Year-grouped)) | 11 | 336 | `0.4812` | `0.0017` | `11/11` | `[0.3555, 0.5948]` |
| **`G3`** (G3 (`BAL` basin only)) | 18 | 270 | `0.4705` | `0.0001` | `18/18` | `[0.3897, 0.5385]` |
| **`G4`** (G4 (`HEL` basin only)) | 4 | 61 | `0.8139` | `0.1247` | `4/4` | `[0.1332, 1.4947]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused coda catalogue (`S782M`) without individual caller IDs or synchronized movement.
- **Next decisive test:** Replicate on an independent acoustic-tag coda dataset with verified caller identity.

## Reproduction

```bash
python3 -I experiments/s782m-3click-last-vs-first-ici/score.py --self-test
python3 -I experiments/s782m-3click-last-vs-first-ici/score.py --data-dir "$D" --json-out "$D/t4469.json"
python3 -I experiments/s782m-3click-last-vs-first-ici/check.py --data-dir "$D" --score-json "$D/t4469.json"
```
