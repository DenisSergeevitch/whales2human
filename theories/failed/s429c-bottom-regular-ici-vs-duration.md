# T-4210 · Within-whale bottom-phase duration vs. regular click pace (>0.50 s) in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4210](https://github.com/DenisSergeevitch/whales2human/pull/4210)
- **Frozen plan:** [`experiments/s429c-bottom-regular-ici-vs-duration/plan.md`](../../experiments/s429c-bottom-regular-ici-vs-duration/plan.md) (committed in `160da667e` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-bottom-regular-ici-vs-duration/score.py) · [`check.py`](../../experiments/s429c-bottom-regular-ici-vs-duration/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090, T-4121–T-4125, T-4163–T-4167.

## Plain-language summary

Within deep bottom-phase clicks (`z >= 0.80 * max_seg_z`, `dur_bot >= 60 s`, `>= 20` intervals in `(0.50, 2.50] s`) in `S429C`, does bottom-phase duration (`dur_bot`) predict bottom-phase median regular ICI (`med_ICI_gt05`) within each whale? Across `70` qualifying tags (`756` items), `P1` is **`-0.0827`** (`21/70` positive tags, `p = 0.0760`, 95% CI `[-0.1689, 0.0077]`). Guards: `G1` `-0.1243` (`U=70`, `p=0.0121`), `G2` `-0.0947` (`U=55`, `p=0.0422`), `G3` `-0.0885` (`U=67`, `p=0.0658`), `G4` `-0.0672` (`U=68`, `p=0.1486`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Bottom clicks `z >= 0.80 * max_seg_z`, `dur_bot >= 60 s`, `>= 20` intervals in `(0.50, 2.50] s` (`>= 6` segs/tag).) | 70 | 756 | `-0.0827` | `0.0760` | `21/70` | `[-0.1689, 0.0077]` |
| **`G1`** (Stricter bottom zone `z >= 0.85 * max_seg_z` (`>= 6` segs/tag).) | 70 | 754 | `-0.1243` | `0.0121` | `22/70` | `[-0.2162, -0.0271]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag correlations.) | 55 | 756 | `-0.0947` | `0.0422` | `15/55` | `[-0.1811, -0.0020]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 6` segs/tag).) | 67 | 714 | `-0.0885` | `0.0658` | `20/67` | `[-0.1781, 0.0041]` |
| **`G4`** (Longer bottom phases `dur_bot >= 300 s` (`>= 6` segs/tag).) | 68 | 713 | `-0.0672` | `0.1486` | `23/68` | `[-0.1571, 0.0278]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Deeper dives having both different bottom durations and different two-way acoustic range / regular ICI.
- **Next decisive test:** Test bottom duration vs. regular click pace at fixed depth bins on continuous-pressure DTAGs.



**Clarification on `dur_bot` and relative-depth cutoff:** Here `dur_bot` is the elapsed time from the first to the last click meeting `z >= 0.80 * max_seg_z` (in `340` of `756` segments, this span includes intermediate clicks shallower than the threshold). Because the `80%` threshold scales with each segment's `max_seg_z`, this comparison is a relative-depth subset rather than a fixed-depth matched comparison.

## Reproduction

```bash
python3 -I experiments/s429c-bottom-regular-ici-vs-duration/score.py --self-test
python3 -I experiments/s429c-bottom-regular-ici-vs-duration/score.py --data-dir "$D" --json-out "$D/t4210.json"
python3 -I experiments/s429c-bottom-regular-ici-vs-duration/check.py --data-dir "$D" --score-json "$D/t4210.json"
```
