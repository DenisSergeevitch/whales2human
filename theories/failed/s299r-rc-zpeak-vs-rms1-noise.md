# T-4139 · Within-whale low-band RMS (rms1_25) vs. peak click level (zpeak0) in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4139](https://github.com/DenisSergeevitch/whales2human/pull/4139)
- **Frozen plan:** [`experiments/s299r-rc-zpeak-vs-rms1-noise/plan.md`](../../experiments/s299r-rc-zpeak-vs-rms1-noise/plan.md) (committed in `06a709016` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-zpeak-vs-rms1-noise/score.py) · [`check.py`](../../experiments/s299r-rc-zpeak-vs-rms1-noise/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`s299r_supplement.csv` / `Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains in reused `S299R`, does low-band RMS (`rms1_25`) predict peak click level (`zpeak0`) within each whale? Across `15` qualifying whales (`5995` items), `P1` is **`-0.1164`** (`1/15` positive whales, `p = 0.0004`, 95% CI `[-0.1703, -0.0713]`). Guards: `G1` `-0.1141` (`U=15`, `p=0.0004`), `G2` `-0.1414` (`U=15`, `p=0.0005`), `G3` `-0.1593` (`U=15`, `p=0.0044`), `G4` `-0.0448` (`U=15`, `p=0.0822`). Outcome: **`NOT_SUPPORTED`**.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* This effect rests on the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out). Without them `P1` is −0.038 (−0.082 to +0.008), p .15. In 20 copies that lack as many trains drawn by lot it stays between −0.129 and −0.099, and in 20 more that keep the doubtful ones between −0.137 and −0.117. In each of the 15 whales the median doubtful train begins with a weaker click, in more low-band sound and with more movement than the median of the others. That fits the flow noise named below, and `G4`, which asks for 20 clicks, had shrunk in the same way ([T-5512](../../experiments/norway-trains/README.md)).

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Items | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite `rms1_25` and `zpeak0`; `>= 6` trains/whale).) | 15 | 5995 | `-0.1164` | `0.0004` | `1/15` | `[-0.1703, -0.0713]` |
| **`G1`** (Include all exposure types (`>= 6` trains/whale).) | 15 | 6968 | `-0.1141` | `0.0004` | `2/15` | `[-0.1663, -0.0698]` |
| **`G2`** (Restricted to baseline `RC` trains in `state == '3'` (`>= 6` trains/whale).) | 15 | 3885 | `-0.1414` | `0.0005` | `2/15` | `[-0.1982, -0.0854]` |
| **`G3`** (Restricted to baseline `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 15 | 3296 | `-0.1593` | `0.0044` | `3/15` | `[-0.2528, -0.0725]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 15 | 5011 | `-0.0448` | `0.0822` | `5/15` | `[-0.0891, 0.0024]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Direct acoustic bleed of click energy or hydrodynamic flow noise into `rms1_25`, or depth/tag-orientation coupling.
- **Next decisive test:** Measure background noise strictly during silent pauses preceding each click train to exclude click-energy bleed.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries. 

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `3722` distinct trains across `15` tags (`tag mean = -0.1198`) and `12` deployment dates: **`-0.1056`** (`2/12` positive dates, exact two-sided sign-flip `p = 0.0132`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-zpeak-vs-rms1-noise/score.py --self-test
python3 -I experiments/s299r-rc-zpeak-vs-rms1-noise/score.py --data-dir "$D" --json-out "$D/t4139.json"
python3 -I experiments/s299r-rc-zpeak-vs-rms1-noise/check.py --data-dir "$D" --score-json "$D/t4139.json"
```
