# T-4471 · Within-coda interval dispersion (IQR / median) vs. click count in Mediterranean codas (S782M)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; coda interval structure; zero listener or next-move claim; reused catalogue)
- **PR:** [#4471](https://github.com/DenisSergeevitch/whales2human/pull/4471)
- **Frozen plan:** [`experiments/s782m-ici-iqr-vs-nclicks/plan.md`](../../experiments/s782m-ici-iqr-vs-nclicks/plan.md) (committed in `1e229e5ce2` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s782m-ici-iqr-vs-nclicks/score.py) · [`check.py`](../../experiments/s782m-ici-iqr-vs-nclicks/check.py) (pure Python stdlib, `CHECK_PASS max_diff=5.551e-17`)

## Plain-language summary

Across clean Mediterranean codas (`>= 4` clicks, `nclicks == len(icis) + 1`) in `S782M`, does within-coda interval dispersion (`(Q3 - Q1) / median`) correlate with `nclicks`? Across `62` qualifying dates (`3943` items), `P1` averages **`-0.2386`** (`15/62` positive, `p = 0.0001`, 95% CI `[-0.3239, -0.1518]`). Guards: `G1` `-0.2872` (`U=56`, `p=0.0001`), `G2` `-0.1814` (`U=14`, `p=0.0121`), `G3` `-0.1185` (`U=23`, `p=0.0288`), `G4` `-0.3168` (`U=40`, `p=0.0001`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (P1 (All clean codas)) | 62 | 3943 | `-0.2386` | `0.0001` | `15/62` | `[-0.3239, -0.1518]` |
| **`G1`** (G1 (Dense dates >= 15 codas)) | 56 | 3883 | `-0.2872` | `0.0001` | `10/56` | `[-0.3640, -0.2064]` |
| **`G2`** (G2 (Year-grouped)) | 14 | 3943 | `-0.1814` | `0.0121` | `2/14` | `[-0.2840, -0.0626]` |
| **`G3`** (G3 (`BAL` basin only)) | 23 | 1755 | `-0.1185` | `0.0288` | `7/23` | `[-0.2103, -0.0227]` |
| **`G4`** (G4 (`HEL` basin only)) | 40 | 2168 | `-0.3168` | `0.0001` | `9/40` | `[-0.4278, -0.2035]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused coda catalogue (`S782M`) without individual caller IDs or synchronized movement.
- **Next decisive test:** Replicate on an independent acoustic-tag coda dataset with verified caller identity.

## Reproduction

```bash
python3 -I experiments/s782m-ici-iqr-vs-nclicks/score.py --self-test
python3 -I experiments/s782m-ici-iqr-vs-nclicks/score.py --data-dir "$D" --json-out "$D/t4471.json"
python3 -I experiments/s782m-ici-iqr-vs-nclicks/check.py --data-dir "$D" --score-json "$D/t4471.json"
```
