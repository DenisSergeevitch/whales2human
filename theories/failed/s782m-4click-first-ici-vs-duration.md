# T-4467 · Opening interval share (ICI1 / sum(ICIs)) vs. duration in 4-click Mediterranean codas (S782M)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; coda interval structure; zero listener or next-move claim; reused catalogue)
- **PR:** [#4467](https://github.com/DenisSergeevitch/whales2human/pull/4467)
- **Frozen plan:** [`experiments/s782m-4click-first-ici-vs-duration/plan.md`](../../experiments/s782m-4click-first-ici-vs-duration/plan.md) (committed in `2126578d40` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s782m-4click-first-ici-vs-duration/score.py) · [`check.py`](../../experiments/s782m-4click-first-ici-vs-duration/check.py) (pure Python stdlib, `CHECK_PASS max_diff=5.551e-17`)

## Plain-language summary

In clean 4-click Mediterranean codas (`nclicks == 4`, `len(icis) == 3`) in `S782M`, does opening interval share `ICI1 / sum(ICIs)` correlate with total coda duration across dates and basins? Across `78` qualifying dates (`3181` items), `P1` averages **`0.0657`** (`41/78` positive, `p = 0.2826`, 95% CI `[-0.0525, 0.1834]`). Guards: `G1` `0.0419` (`U=60`, `p=0.5362`), `G2` `0.1413` (`U=15`, `p=0.0680`), `G3` `0.2271` (`U=40`, `p=0.0037`), `G4` `-0.1306` (`U=40`, `p=0.1296`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (P1 (All clean codas)) | 78 | 3181 | `0.0657` | `0.2826` | `41/78` | `[-0.0525, 0.1834]` |
| **`G1`** (G1 (Dense dates >= 15 codas)) | 60 | 2998 | `0.0419` | `0.5362` | `31/60` | `[-0.0918, 0.1748]` |
| **`G2`** (G2 (Year-grouped)) | 15 | 3181 | `0.1413` | `0.0680` | `10/15` | `[0.0060, 0.2724]` |
| **`G3`** (G3 (`BAL` basin only)) | 40 | 1971 | `0.2271` | `0.0037` | `27/40` | `[0.0891, 0.3623]` |
| **`G4`** (G4 (`HEL` basin only)) | 40 | 1210 | `-0.1306` | `0.1296` | `14/40` | `[-0.2906, 0.0319]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused coda catalogue (`S782M`) without individual caller IDs or synchronized movement.
- **Next decisive test:** Replicate on an independent acoustic-tag coda dataset with verified caller identity.



**Pooled-date basin note:** Two dates (`2006-07-23` and `2006-07-24`) combine rows from both basins (`BAL` and `HEL`) in the pooled date calculation.

## Reproduction

```bash
python3 -I experiments/s782m-4click-first-ici-vs-duration/score.py --self-test
python3 -I experiments/s782m-4click-first-ici-vs-duration/score.py --data-dir "$D" --json-out "$D/t4467.json"
python3 -I experiments/s782m-4click-first-ici-vs-duration/check.py --data-dir "$D" --score-json "$D/t4467.json"
```
