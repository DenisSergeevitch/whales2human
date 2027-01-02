# T-4211 · Depth-matched [200, 400] m ascent vs. descent regular click pace (>0.50 s) in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4211](https://github.com/DenisSergeevitch/whales2human/pull/4211)
- **Frozen plan:** [`experiments/s429c-descent-vs-ascent-regular-ici-200-400m/plan.md`](../../experiments/s429c-descent-vs-ascent-regular-ici-200-400m/plan.md) (committed in `41027d4c5` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-descent-vs-ascent-regular-ici-200-400m/score.py) · [`check.py`](../../experiments/s429c-descent-vs-ascent-regular-ici-200-400m/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090, T-4121–T-4125, T-4163–T-4167.

## Plain-language summary

Following up `T-2463` with buzz-approach intervals (`<= 0.50 s`) strictly excluded, within deep `> 120 s` segments (`max_seg_z >= 450 m`) having `>= 10` intervals in `(0.50, 2.50] s` inside `[200, 400] m` during descent (`idx < idx_max_z`) and `>= 10` inside `[200, 400] m` during ascent (`idx > idx_max_z`), does `ln(med_ICI_ascent / med_ICI_descent)` differ systematically from zero? Across `13` qualifying tags (`72` items), `P1` is **`-0.0758`** (`3/13` positive tags, `p = 0.0120`, 95% CI `[-0.1302, -0.0281]`). Guards: `G1` `-0.2110` (`U=3`, `p=0.2533`), `G2` `-0.0849` (`U=12`, `p=0.0066`), `G3` `-0.0101` (`U=33`, `p=0.4877`), `G4` `-0.0799` (`U=12`, `p=0.0088`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Segments `max_seg_z >= 450 m`, `[200, 400] m` window, `>= 10` intervals in `(0.50, 2.50] s` in both descent & ascent (`>= 3` segs/tag).) | 13 | 72 | `-0.0758` | `0.0120` | `3/13` | `[-0.1302, -0.0281]` |
| **`G1`** (Tighter depth match `abs(mean_z_asc - mean_z_des) < 25 m` (`>= 3` segs/tag).) | 3 | 21 | `-0.2110` | `0.2533` | `0/3` | `[-0.2777, -0.1499]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag means.) | 12 | 72 | `-0.0849` | `0.0066` | `2/12` | `[-0.1387, -0.0359]` |
| **`G3`** (Deeper band `[300, 500] m` on `max_seg_z >= 550 m` (`>= 3` segs/tag).) | 33 | 167 | `-0.0101` | `0.4877` | `16/33` | `[-0.0378, 0.0164]` |
| **`G4`** (Require `>= 20` intervals in `(0.50, 2.50] s` in both descent & ascent (`>= 3` segs/tag).) | 12 | 65 | `-0.0799` | `0.0088` | `2/12` | `[-0.1353, -0.0329]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Residual depth difference within the 200–400 m band (`abs(dz) < 25 m` tested in `G1`) or different search vs. transit behavior during ascent.
- **Next decisive test:** Test depth-matched ascent vs. descent regular click pace on continuous-pressure DTAGs with verified prey-buzz removal.

## Reproduction

```bash
python3 -I experiments/s429c-descent-vs-ascent-regular-ici-200-400m/score.py --self-test
python3 -I experiments/s429c-descent-vs-ascent-regular-ici-200-400m/score.py --data-dir "$D" --json-out "$D/t4211.json"
python3 -I experiments/s429c-descent-vs-ascent-regular-ici-200-400m/check.py --data-dir "$D" --score-json "$D/t4211.json"
```
