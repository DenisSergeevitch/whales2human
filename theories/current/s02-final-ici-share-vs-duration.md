# T-4466 · Closing interval share (ICI_last / sum(ICIs)) vs. total coda duration in Pacific codas (S02)

- **Verdict:** `SUPPORTED` (Stage 3; coda interval structure; zero listener or next-move claim; reused catalogue)
- **PR:** [#4466](https://github.com/DenisSergeevitch/whales2human/pull/4466)
- **Frozen plan:** [`experiments/s02-final-ici-share-vs-duration/plan.md`](../../experiments/s02-final-ici-share-vs-duration/plan.md) (committed in `a2e6999d4b` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s02-final-ici-share-vs-duration/score.py) · [`check.py`](../../experiments/s02-final-ici-share-vs-duration/check.py) (pure Python stdlib, `CHECK_PASS max_diff=1.110e-16`)

## Plain-language summary

Across named-clan Pacific codas (`>= 4` clicks, complete `ICI1`–`ICI30` matching `nclicks`) in `S02`, does the closing interval's share `ICI_last / sum(ICIs)` correlate with total coda duration? Across `126` qualifying dates (`13150` items), `P1` averages **`-0.4243`** (`24/126` positive, `p = 0.0001`, 95% CI `[-0.4944, -0.3529]`). Guards: `G1` `-0.4718` (`U=115`, `p=0.0001`), `G2` `-0.2646` (`U=19`, `p=0.0013`), `G3` `-0.6967` (`U=50`, `p=0.0001`), `G4` `-0.1998` (`U=50`, `p=0.0027`). Outcome: **`SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (P1 (Named clans, complete dates)) | 126 | 13150 | `-0.4243` | `0.0001` | `24/126` | `[-0.4944, -0.3529]` |
| **`G1`** (G1 (Dense dates >= 20 codas)) | 115 | 13000 | `-0.4718` | `0.0001` | `17/115` | `[-0.5345, -0.4032]` |
| **`G2`** (G2 (Location-grouped `(loc, date)`)) | 19 | 13150 | `-0.2646` | `0.0013` | `6/19` | `[-0.3908, -0.1398]` |
| **`G3`** (G3 (`REG` clan only)) | 50 | 8224 | `-0.6967` | `0.0001` | `0/50` | `[-0.7488, -0.6390]` |
| **`G4`** (G4 (`SH` clan only)) | 50 | 2643 | `-0.1998` | `0.0027` | `18/50` | `[-0.3157, -0.0798]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused coda catalogue (`S02`) without individual caller IDs or synchronized movement.
- **Next decisive test:** Replicate on an independent acoustic-tag coda dataset with verified caller identity.



## Seven-Clan Recount (`PALI`, `PO`, `RI`, `SI`, `REG`, `SH`, `FP`)

The frozen `CLANS` list above (`REG`, `SH`, `FP`, `P1`, `P2`, `SL`, `SP`) matches only the **three** clans `REG`, `SH`, and `FP` in `S02` (`P1`, `P2`, `SL`, and `SP` do not appear in `clan_name`). Preserving the frozen three-clan result intact, re-evaluating with all **seven** actual named clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`; stored under `seven_clan_recount` in `score.py` output) gives:

| Spec (7 clans) | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All 7 named clans) | 191 | 19560 | `-0.4142` | `0.0001` | `32/191` | `[-0.4664, -0.3594]` |
| **`G1`** (Dense dates `>= 20`) | 178 | 19397 | `-0.4444` | `0.0001` | `25/178` | `[-0.4943, -0.3925]` |
| **`G2`** (Location-grouped) | 23 | 19560 | `-0.2948` | `0.0002` | `5/23` | `[-0.3942, -0.1922]` |
| **`G3`** (`REG` clan only) | 50 | 8224 | `-0.6967` | `0.0001` | `0/50` | `[-0.7488, -0.6390]` |
| **`G4`** (`SH` clan only) | 50 | 2643 | `-0.1998` | `0.0027` | `18/50` | `[-0.3157, -0.0798]` |

**Shared-denominator note:** Because total duration (`sum(ICIs)`) is the denominator of `ICI_last / sum(ICIs)`, this association alone cannot isolate a closing-specific effect.


## Reproduction

```bash
python3 -I experiments/s02-final-ici-share-vs-duration/score.py --self-test
python3 -I experiments/s02-final-ici-share-vs-duration/score.py --data-dir "$D" --json-out "$D/t4466.json"
python3 -I experiments/s02-final-ici-share-vs-duration/check.py --data-dir "$D" --score-json "$D/t4466.json"
```
