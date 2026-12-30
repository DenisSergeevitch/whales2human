# T-4462 · Closing vs. opening interval ratio ln(ICI5 / ICI1) in 6-click Pacific codas (S02)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; coda interval structure; zero listener or next-move claim; reused catalogue)
- **PR:** [#4462](https://github.com/DenisSergeevitch/whales2human/pull/4462)
- **Frozen plan:** [`experiments/s02-6click-last-vs-first-ici-ratio/plan.md`](../../experiments/s02-6click-last-vs-first-ici-ratio/plan.md) (committed in `fa0725d090` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s02-6click-last-vs-first-ici-ratio/score.py) · [`check.py`](../../experiments/s02-6click-last-vs-first-ici-ratio/check.py) (pure Python stdlib, `CHECK_PASS max_diff=0.000e+00`)

## Plain-language summary

In 6-click named-clan Pacific codas (`nclicks == 6`, `len(icis) == 5`) in `S02`, is `ln(ICI5 / ICI1)` systematically nonzero across recording dates and locations? Across `82` qualifying dates (`1919` items), `P1` averages **`0.4909`** (`67/82` positive, `p = 0.0001`, 95% CI `[0.3652, 0.6246]`). Guards: `G1` `0.6242` (`U=34`, `p=0.0001`), `G2` `0.6851` (`U=18`, `p=0.0002`), `G3` `0.0619` (`U=37`, `p=0.0468`), `G4` `0.5095` (`U=22`, `p=0.0001`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (P1 (Named clans, complete dates)) | 82 | 1919 | `0.4909` | `0.0001` | `67/82` | `[0.3652, 0.6246]` |
| **`G1`** (G1 (Dense dates >= 20 codas)) | 34 | 1422 | `0.6242` | `0.0001` | `30/34` | `[0.4254, 0.8299]` |
| **`G2`** (G2 (Location-grouped `(loc, date)`)) | 18 | 1914 | `0.6851` | `0.0002` | `17/18` | `[0.4574, 0.9124]` |
| **`G3`** (G3 (`REG` clan only)) | 37 | 834 | `0.0619` | `0.0468` | `26/37` | `[0.0042, 0.1225]` |
| **`G4`** (G4 (`SH` clan only)) | 22 | 288 | `0.5095` | `0.0001` | `19/22` | `[0.3179, 0.7050]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused coda catalogue (`S02`) without individual caller IDs or synchronized movement.
- **Next decisive test:** Replicate on an independent acoustic-tag coda dataset with verified caller identity.



## Seven-Clan Recount (`PALI`, `PO`, `RI`, `SI`, `REG`, `SH`, `FP`)

The frozen `CLANS` list above (`REG`, `SH`, `FP`, `P1`, `P2`, `SL`, `SP`) matches only the **three** clans `REG`, `SH`, and `FP` in `S02` (`P1`, `P2`, `SL`, and `SP` do not appear in `clan_name`). Preserving the frozen three-clan result intact, re-evaluating with all **seven** actual named clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`; stored under `seven_clan_recount` in `score.py` output) gives:

| Spec (7 clans) | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All 7 named clans) | 130 | 2909 | `0.6406` | `0.0001` | `115/130` | `[0.5422, 0.7390]` |
| **`G1`** (Dense dates `>= 20`) | 51 | 2063 | `0.6621` | `0.0001` | `47/51` | `[0.5142, 0.8072]` |
| **`G2`** (Location-grouped) | 22 | 2904 | `0.7265` | `0.0001` | `21/22` | `[0.5283, 0.9150]` |
| **`G3`** (`REG` clan only) | 37 | 834 | `0.0619` | `0.0468` | `26/37` | `[0.0042, 0.1225]` |
| **`G4`** (`SH` clan only) | 22 | 288 | `0.5095` | `0.0001` | `19/22` | `[0.3179, 0.7050]` |


## Reproduction

```bash
python3 -I experiments/s02-6click-last-vs-first-ici-ratio/score.py --self-test
python3 -I experiments/s02-6click-last-vs-first-ici-ratio/score.py --data-dir "$D" --json-out "$D/t4462.json"
python3 -I experiments/s02-6click-last-vs-first-ici-ratio/check.py --data-dir "$D" --score-json "$D/t4462.json"
```
