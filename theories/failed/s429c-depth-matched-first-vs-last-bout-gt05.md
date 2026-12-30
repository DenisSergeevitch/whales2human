# T-4212 · Depth-matched, buzz-free (>0.50 s) last vs. first click-bout pace in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4212](https://github.com/DenisSergeevitch/whales2human/pull/4212)
- **Frozen plan:** [`experiments/s429c-depth-matched-first-vs-last-bout-gt05/plan.md`](../../experiments/s429c-depth-matched-first-vs-last-bout-gt05/plan.md) (committed in `d46677bb9` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-depth-matched-first-vs-last-bout-gt05/score.py) · [`check.py`](../../experiments/s429c-depth-matched-first-vs-last-bout-gt05/check.py) (`CHECK_PASS max_diff=1.735e-18`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090, T-4121–T-4125, T-4163–T-4167.

## Plain-language summary

Directly testing the next-decisive-test from `T-4090` (`@siriusfreak` review): within `> 120 s` segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`) with `>= 3` qualifying bouts separated by `> 5.0 s` gaps (excluding segments with any gap `> 60.0 s` in `P1`–`G4`), strictly restricted to **depth-matched first vs. last bouts (`abs(mean_z_last - mean_z_first) < 50 m`)** and **excluding buzz-approach intervals (`(0.50, 2.50] s`)**, does `ln(med_ICI_last / med_ICI_first)` differ from zero? Across `4` qualifying tags (`18` items), `P1` is **`-0.0049`** (`2/4` positive tags, `p = 1.0000`, 95% CI `[-0.1012, 0.1089]`). Guards: `G1` `-0.0503` (`U=3`, `p=0.2454`), `G2` `-0.0049` (`U=4`, `p=1.0000`), `G3` `0.0361` (`U=2`, `p=1.0000`), `G4` `NA` (`U=0`, `p=NA`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Segments with no gap `> 60 s`, `>= 3` bouts (`>= 5` clicks, `>= 4` ICIs in `(0.50, 2.50] s`), `abs(dz) < 50 m` (`>= 2` segs/tag).) | 4 | 18 | `-0.0049` | `1.0000` | `2/4` | `[-0.1012, 0.1089]` |
| **`G1`** (Tighter depth match `abs(dz) < 25 m` (`>= 2` segs/tag).) | 3 | 12 | `-0.0503` | `0.2454` | `0/3` | `[-0.1403, -0.0016]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag means.) | 4 | 18 | `-0.0049` | `1.0000` | `2/4` | `[-0.1012, 0.1089]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 2` segs/tag).) | 2 | 8 | `0.0361` | `1.0000` | `1/2` | `[-0.0707, 0.1429]` |
| **`G4`** (Both first and last bout mean depth `>= 200 m` (`>= 2` segs/tag).) | 0 | 0 | `NA` | `NA` | `0/0` | `NA` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Residual depth difference (`abs(dz) < 25 m` in `G1`) or shallow opening/closing bouts (`>= 200 m` both in `G4`).
- **Next decisive test:** Test depth-matched, buzz-free bout pace on new continuous-pressure DTAG deployments.

## Reproduction

```bash
python3 -I experiments/s429c-depth-matched-first-vs-last-bout-gt05/score.py --self-test
python3 -I experiments/s429c-depth-matched-first-vs-last-bout-gt05/score.py --data-dir "$D" --json-out "$D/t4212.json"
python3 -I experiments/s429c-depth-matched-first-vs-last-bout-gt05/check.py --data-dir "$D" --score-json "$D/t4212.json"
```
