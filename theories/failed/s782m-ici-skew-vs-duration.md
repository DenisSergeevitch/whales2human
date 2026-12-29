# T-4470 · Normalized edge asymmetry (ICI_last - ICI1) / sum(ICIs) vs. duration in Mediterranean codas (S782M)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; coda interval structure; zero listener or next-move claim; reused catalogue)
- **PR:** [#4470](https://github.com/DenisSergeevitch/whales2human/pull/4470)
- **Frozen plan:** [`experiments/s782m-ici-skew-vs-duration/plan.md`](../../experiments/s782m-ici-skew-vs-duration/plan.md) (committed in `c4adb35583` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s782m-ici-skew-vs-duration/score.py) · [`check.py`](../../experiments/s782m-ici-skew-vs-duration/check.py) (pure Python stdlib, `CHECK_PASS max_diff=5.551e-17`)

## Plain-language summary

Across clean Mediterranean codas (`>= 4` clicks, `nclicks == len(icis) + 1`) in `S782M`, does normalized edge asymmetry `(ICI_last - ICI1) / sum(ICIs)` correlate with total coda duration? Across `81` qualifying dates (`4344` items), `P1` averages **`-0.3467`** (`17/81` positive, `p = 0.0001`, 95% CI `[-0.4391, -0.2467]`). Guards: `G1` `-0.4060` (`U=67`, `p=0.0001`), `G2` `-0.3175` (`U=16`, `p=0.0002`), `G3` `-0.1879` (`U=42`, `p=0.0147`), `G4` `-0.4989` (`U=41`, `p=0.0001`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (P1 (All clean codas)) | 81 | 4344 | `-0.3467` | `0.0001` | `17/81` | `[-0.4391, -0.2467]` |
| **`G1`** (G1 (Dense dates >= 15 codas)) | 67 | 4201 | `-0.4060` | `0.0001` | `10/67` | `[-0.4932, -0.3119]` |
| **`G2`** (G2 (Year-grouped)) | 16 | 4344 | `-0.3175` | `0.0002` | `2/16` | `[-0.4204, -0.2057]` |
| **`G3`** (G3 (`BAL` basin only)) | 42 | 2150 | `-0.1879` | `0.0147` | `15/42` | `[-0.3317, -0.0414]` |
| **`G4`** (G4 (`HEL` basin only)) | 41 | 2194 | `-0.4989` | `0.0001` | `3/41` | `[-0.5873, -0.4015]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused coda catalogue (`S782M`) without individual caller IDs or synchronized movement.
- **Next decisive test:** Replicate on an independent acoustic-tag coda dataset with verified caller identity.

## Reproduction

```bash
python3 -I experiments/s782m-ici-skew-vs-duration/score.py --self-test
python3 -I experiments/s782m-ici-skew-vs-duration/score.py --data-dir "$D" --json-out "$D/t4470.json"
python3 -I experiments/s782m-ici-skew-vs-duration/check.py --data-dir "$D" --score-json "$D/t4470.json"
```
