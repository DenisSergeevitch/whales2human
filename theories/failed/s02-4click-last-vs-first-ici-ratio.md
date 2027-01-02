# T-4463 · Closing vs. opening interval ratio ln(ICI3 / ICI1) in 4-click Pacific codas (S02)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; coda interval structure; zero listener or next-move claim; reused catalogue)
- **PR:** [#4463](https://github.com/DenisSergeevitch/whales2human/pull/4463)
- **Frozen plan:** [`experiments/s02-4click-last-vs-first-ici-ratio/plan.md`](../../experiments/s02-4click-last-vs-first-ici-ratio/plan.md) (committed in `4013317d37` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s02-4click-last-vs-first-ici-ratio/score.py) · [`check.py`](../../experiments/s02-4click-last-vs-first-ici-ratio/check.py) (pure Python stdlib, `CHECK_PASS max_diff=5.551e-17`)

## Plain-language summary

In 4-click named-clan Pacific codas (`nclicks == 4`, `len(icis) == 3`) in `S02`, is `ln(ICI3 / ICI1)` systematically nonzero across recording dates and locations? Across `65` qualifying dates (`1553` items), `P1` averages **`0.4199`** (`52/65` positive, `p = 0.0001`, 95% CI `[0.3001, 0.5459]`). Guards: `G1` `0.3508` (`U=26`, `p=0.0012`), `G2` `0.3592` (`U=16`, `p=0.0048`), `G3` `0.1333` (`U=10`, `p=0.0539`), `G4` `0.4072` (`U=34`, `p=0.0001`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (P1 (Named clans, complete dates)) | 65 | 1553 | `0.4199` | `0.0001` | `52/65` | `[0.3001, 0.5459]` |
| **`G1`** (G1 (Dense dates >= 20 codas)) | 26 | 1104 | `0.3508` | `0.0012` | `18/26` | `[0.1698, 0.5342]` |
| **`G2`** (G2 (Location-grouped `(loc, date)`)) | 16 | 1548 | `0.3592` | `0.0048` | `13/16` | `[0.1650, 0.5648]` |
| **`G3`** (G3 (`REG` clan only)) | 10 | 118 | `0.1333` | `0.0539` | `7/10` | `[0.0318, 0.2449]` |
| **`G4`** (G4 (`SH` clan only)) | 34 | 811 | `0.4072` | `0.0001` | `30/34` | `[0.2523, 0.5554]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused coda catalogue (`S02`) without individual caller IDs or synchronized movement.
- **Next decisive test:** Replicate on an independent acoustic-tag coda dataset with verified caller identity.



## Seven-Clan Recount (`PALI`, `PO`, `RI`, `SI`, `REG`, `SH`, `FP`)

The frozen `CLANS` list above (`REG`, `SH`, `FP`, `P1`, `P2`, `SL`, `SP`) matches only the **three** clans `REG`, `SH`, and `FP` in `S02` (`P1`, `P2`, `SL`, and `SP` do not appear in `clan_name`). Preserving the frozen three-clan result intact, re-evaluating with all **seven** actual named clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`; stored under `seven_clan_recount` in `score.py` output) gives:

| Spec (7 clans) | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All 7 named clans) | 120 | 3244 | `0.4557` | `0.0001` | `94/120` | `[0.3595, 0.5557]` |
| **`G1`** (Dense dates `>= 20`) | 56 | 2472 | `0.4321` | `0.0001` | `39/56` | `[0.2898, 0.5805]` |
| **`G2`** (Location-grouped) | 20 | 3239 | `0.4294` | `0.0001` | `18/20` | `[0.2566, 0.6236]` |
| **`G3`** (`REG` clan only) | 10 | 118 | `0.1333` | `0.0539` | `7/10` | `[0.0318, 0.2449]` |
| **`G4`** (`SH` clan only) | 34 | 811 | `0.4072` | `0.0001` | `30/34` | `[0.2523, 0.5554]` |


## Reproduction

```bash
python3 -I experiments/s02-4click-last-vs-first-ici-ratio/score.py --self-test
python3 -I experiments/s02-4click-last-vs-first-ici-ratio/score.py --data-dir "$D" --json-out "$D/t4463.json"
python3 -I experiments/s02-4click-last-vs-first-ici-ratio/check.py --data-dir "$D" --score-json "$D/t4463.json"
```
