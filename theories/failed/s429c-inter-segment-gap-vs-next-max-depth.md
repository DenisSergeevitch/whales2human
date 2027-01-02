# T-4125 · Within-whale elapsed time between qualifying deep segments vs. next segment max depth in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4125](https://github.com/DenisSergeevitch/whales2human/pull/4125)
- **Frozen plan:** [`experiments/s429c-inter-segment-gap-vs-next-max-depth/plan.md`](../../experiments/s429c-inter-segment-gap-vs-next-max-depth/plan.md) (committed in `67b85e772` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-inter-segment-gap-vs-next-max-depth/score.py) · [`check.py`](../../experiments/s429c-inter-segment-gap-vs-next-max-depth/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks on `S429C`: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090.

## Plain-language summary

Across consecutive deep `> 120 s` segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`) separated by a elapsed time between qualifying deep segments in `(120, 7200] s` in `S429C`, does the elapsed time between qualifying deep segments predict the next segment's deepest listed click depth (`max_seg_z_next`) within each whale? Across `61` qualifying tags (`621` items), `P1` is **`0.1598`** (`39/61` positive tags, `p = 0.0042`, 95% CI `[0.0631, 0.2626]`). Guards: `G1` `0.1706` (`U=59`, `p=0.0027`), `G2` `0.1411` (`U=49`, `p=0.0146`), `G3` `0.1692` (`U=60`, `p=0.0018`), `G4` `-0.0627` (`U=61`, `p=0.1914`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Consecutive deep segments with `120 < gap <= 7200 s` (`>= 6` pairs/tag).) | 61 | 621 | `0.1598` | `0.0042` | `39/61` | `[0.0631, 0.2626]` |
| **`G1`** (Tighter inter-segment gap `120 < gap <= 3600 s` (`>= 6` pairs/tag).) | 59 | 591 | `0.1706` | `0.0027` | `39/59` | `[0.0668, 0.2732]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag correlations.) | 49 | 621 | `0.1411` | `0.0146` | `31/49` | `[0.0294, 0.2488]` |
| **`G3`** (Both segments deep `max_seg_z >= 400 m` (`>= 6` pairs/tag).) | 60 | 589 | `0.1692` | `0.0018` | `41/60` | `[0.0683, 0.2661]` |
| **`G4`** (Outcome replaced by depth change `ln(max_seg_z_next / max_seg_z_prev)` (`>= 6` pairs/tag).) | 61 | 621 | `-0.0627` | `0.1914` | `23/61` | `[-0.1498, 0.0334]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Surface recovery time scaling with prior dive depth (and adjacent dives having autocorrelated depths, `T-4087`; `G4` tests `ln(max_seg_z_next / max_seg_z_prev)` to remove prior-depth persistence).
- **Next decisive test:** Test surface-interval duration vs. next-dive depth after controlling for prior-dive duration on continuous-pressure DTAGs.



**Intervening listed clicks (elapsed time vs. silence):** In `score.py:131–141`, the interval is the elapsed time between successive retained deep segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`), not a verified silence gap. In `82` of the `621` pairs (`13.2%`), the span contains intervening listed clicks (e.g., `pm10_211b` has `13` marks between `2371.507 s` and `3640.951 s`). Excluding those `82` pairs and reapplying the `>= 6`-pair minimum leaves `490` pairs across `50` tags with mean `+0.1069` (same negative verdict).

## Reproduction

```bash
python3 -I experiments/s429c-inter-segment-gap-vs-next-max-depth/score.py --self-test
python3 -I experiments/s429c-inter-segment-gap-vs-next-max-depth/score.py --data-dir "$D" --json-out "$D/t4125.json"
python3 -I experiments/s429c-inter-segment-gap-vs-next-max-depth/check.py --data-dir "$D" --score-json "$D/t4125.json"
```
