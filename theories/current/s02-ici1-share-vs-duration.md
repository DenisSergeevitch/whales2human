# T-4465 · Opening interval share (ICI1 / sum(ICIs)) vs. total coda duration in Pacific codas (S02)

- **Verdict:** `SUPPORTED` (Stage 3; coda interval structure; zero listener or next-move claim; reused catalogue)
- **PR:** [#4465](https://github.com/DenisSergeevitch/whales2human/pull/4465)
- **Frozen plan:** [`experiments/s02-ici1-share-vs-duration/plan.md`](../../experiments/s02-ici1-share-vs-duration/plan.md) (committed in `b6281be7b4` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s02-ici1-share-vs-duration/score.py) · [`check.py`](../../experiments/s02-ici1-share-vs-duration/check.py) (pure Python stdlib, `CHECK_PASS max_diff=5.551e-17`)

## Plain-language summary

Across named-clan Pacific codas (`>= 4` clicks, complete `ICI1`–`ICI30` matching `nclicks`) in `S02`, does the opening interval's share `ICI1 / sum(ICIs)` correlate with total coda duration? Across `126` qualifying dates (`13150` items), `P1` averages **`-0.4788`** (`11/126` positive, `p = 0.0001`, 95% CI `[-0.5314, -0.4248]`). Guards: `G1` `-0.4887` (`U=115`, `p=0.0001`), `G2` `-0.3896` (`U=19`, `p=0.0001`), `G3` `-0.6521` (`U=50`, `p=0.0001`), `G4` `-0.4508` (`U=50`, `p=0.0001`). Outcome: **`SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (P1 (Named clans, complete dates)) | 126 | 13150 | `-0.4788` | `0.0001` | `11/126` | `[-0.5314, -0.4248]` |
| **`G1`** (G1 (Dense dates >= 20 codas)) | 115 | 13000 | `-0.4887` | `0.0001` | `10/115` | `[-0.5427, -0.4313]` |
| **`G2`** (G2 (Location-grouped `(loc, date)`)) | 19 | 13150 | `-0.3896` | `0.0001` | `0/19` | `[-0.4615, -0.3101]` |
| **`G3`** (G3 (`REG` clan only)) | 50 | 8224 | `-0.6521` | `0.0001` | `0/50` | `[-0.6991, -0.6004]` |
| **`G4`** (G4 (`SH` clan only)) | 50 | 2643 | `-0.4508` | `0.0001` | `2/50` | `[-0.5147, -0.3860]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused coda catalogue (`S02`) without individual caller IDs or synchronized movement.
- **Next decisive test:** Replicate on an independent acoustic-tag coda dataset with verified caller identity.



## Seven-Clan Recount (`PALI`, `PO`, `RI`, `SI`, `REG`, `SH`, `FP`)

The frozen `CLANS` list above (`REG`, `SH`, `FP`, `P1`, `P2`, `SL`, `SP`) matches only the **three** clans `REG`, `SH`, and `FP` in `S02` (`P1`, `P2`, `SL`, and `SP` do not appear in `clan_name`). Preserving the frozen three-clan result intact, re-evaluating with all **seven** actual named clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`; stored under `seven_clan_recount` in `score.py` output) gives:

| Spec (7 clans) | Units | Items | `mean_stat` | `p_val` | Pos units | 95% CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All 7 named clans) | 191 | 19560 | `-0.4301` | `0.0001` | `23/191` | `[-0.4769, -0.3812]` |
| **`G1`** (Dense dates `>= 20`) | 178 | 19397 | `-0.4358` | `0.0001` | `21/178` | `[-0.4834, -0.3855]` |
| **`G2`** (Location-grouped) | 23 | 19560 | `-0.3443` | `0.0001` | `1/23` | `[-0.4335, -0.2304]` |
| **`G3`** (`REG` clan only) | 50 | 8224 | `-0.6521` | `0.0001` | `0/50` | `[-0.6991, -0.6004]` |
| **`G4`** (`SH` clan only) | 50 | 2643 | `-0.4508` | `0.0001` | `2/50` | `[-0.5147, -0.3860]` |

**Shared-denominator & click-count explanation:** Because duration (`sum(ICIs)`) is the denominator of `ICI1 / sum(ICIs)`, a negative correlation arises mechanically when `ICI1` varies less than click count/total duration. Restricting the frozen 3-clan subset to 5-click codas alone yields only `-0.0727` across `99` dates.

In the [matched five-click follow-up](../../experiments/pacific-opening-share-pairing/README.md), the date-average correlation was −0.0991 observed versus −0.2617 when recombining openings and remaining spans within date, location, catalogue group, clan and type. The difference was +0.1626 [0.1090, 0.2160] across 4,681 codas and 74 reused dates. Actual interval pairing attenuated the negative relationship under this control. The next comparison needs independently identified callers.


## Reproduction

```bash
python3 -I experiments/s02-ici1-share-vs-duration/score.py --self-test
python3 -I experiments/s02-ici1-share-vs-duration/score.py --data-dir "$D" --json-out "$D/t4465.json"
python3 -I experiments/s02-ici1-share-vs-duration/check.py --data-dir "$D" --score-json "$D/t4465.json"
```
