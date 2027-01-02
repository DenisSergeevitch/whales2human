# T-4178 · Within-whale swell state (Swell) vs. median click interval in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4178](https://github.com/DenisSergeevitch/whales2human/pull/4178)
- **Frozen plan:** [`experiments/s299r-rc-swell-vs-ici-med/plan.md`](../../experiments/s299r-rc-swell-vs-ici-med/plan.md) (committed in `4f953805d` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-swell-vs-ici-med/score.py) · [`check.py`](../../experiments/s299r-rc-swell-vs-ici-med/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119, T-4137–T-4141, T-4153–T-4157.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains with finite `Swell` in reused `S299R`, does `Swell` predict median click interval (`ICI_med`) within each whale? Across `13` qualifying whales (`3569` trains), `P1` is **`-0.0685`** (`4/13` positive whales, `p = 0.0868`, 95% CI `[-0.1336, 0.0017]`). Guards: `G1` `-0.0638` (`U=13`, `p=0.1023`), `G2` `-0.1333` (`U=13`, `p=0.0147`), `G3` `-0.0834` (`U=13`, `p=0.1880`), `G4` `-0.1120` (`U=13`, `p=0.0052`). Outcome: **`NOT_SUPPORTED`**.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* The doubtful trains hide part of this effect. Without them `P1` is −0.113 (−0.169 to −0.051), p .005. In 20 copies that lack as many trains drawn by lot it stays between −0.090 and −0.041, and in 20 more that keep the doubtful ones between −0.073 and −0.040. But nothing of it is left before the first sonar, as the last section found ([T-5512](../../experiments/norway-trains/README.md)).

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Trains | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite predictor and outcome; `>= 6` trains/whale).) | 13 | 3569 | `-0.0685` | `0.0868` | `4/13` | `[-0.1336, 0.0017]` |
| **`G1`** (Include all exposure types (`>= 6` trains/whale).) | 13 | 4221 | `-0.0638` | `0.1023` | `4/13` | `[-0.1294, 0.0012]` |
| **`G2`** (Restricted to baseline `RC` trains in foraging state `state == '3'` (`>= 6` trains/whale).) | 13 | 2312 | `-0.1333` | `0.0147` | `2/13` | `[-0.2138, -0.0474]` |
| **`G3`** (Restricted to baseline deep `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 13 | 1747 | `-0.0834` | `0.1880` | `3/13` | `[-0.1948, 0.0308]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 13 | 2907 | `-0.1120` | `0.0052` | `2/13` | `[-0.1737, -0.0511]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coarse environmental `Swell` categories coinciding with deployment time or dive depth.
- **Next decisive test:** Test swell effects on click pace using continuous buoy wave-height logs across multi-day deployments.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries.

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `1976` distinct trains across `12` tags (`tag mean = 0.0137`) and `10` deployment dates: **`0.0014`** (`2/10` positive dates, exact two-sided sign-flip `p = 0.9883`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-swell-vs-ici-med/score.py --self-test
python3 -I experiments/s299r-rc-swell-vs-ici-med/score.py --data-dir "$D" --json-out "$D/t4178.json"
python3 -I experiments/s299r-rc-swell-vs-ici-med/check.py --data-dir "$D" --score-json "$D/t4178.json"
```
