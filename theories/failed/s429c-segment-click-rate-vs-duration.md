# T-4086 · Mean listed click rate vs. active clicking duration per >120 s segment in S429C (`70` tags)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging click-segment dynamics; zero listener or social-call claim; reused recordings)
- **PR:** [#4086](https://github.com/DenisSergeevitch/whales2human/pull/4086)
- **Frozen plan:** [`experiments/s429c-segment-click-rate-vs-duration/plan.md`](../../experiments/s429c-segment-click-rate-vs-duration/plan.md) (committed in `9ffa3e5fb` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-segment-click-rate-vs-duration/score.py) · [`check.py`](../../experiments/s429c-segment-click-rate-vs-duration/check.py) (pure Python stdlib, max diff `2.082e-17`)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Within an individual tag's deep `> 120 s`-delimited click segments (`>= 6` segments/tag, deepest listed click `>= 200 m`, active clicking duration `>= 300 s`, `>= 30` listed clicks) in `S429C`, does mean click rate (`n_clicks / seg_dur`, Hz) systematically increase or decrease with segment duration? Across `70` qualifying listed tags (`759` observations), `P1` is **`-0.0618`** (`32/70` positive tags, `p = 0.1906`, 95% CI `[-0.1547, +0.0283]`), with guards `G1` `-0.1107` (`p = 0.0201`), `G2` `-0.0431` (`p = 0.3612`), `G3` `-0.0806` (`p = 0.0979`), `G4` `+0.0234` (`p = 0.8052`), yielding **`NOT_SUPPORTED`** under the frozen `p < 0.01` rule across `P1` and `G1`–`G4`.

## Observed results vs. pre-registered guards

| Spec | Units | Observations | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All listed clicks, deep segments (`max_seg_z >= 200 m`), by tag) | 70 | 759 | `-0.0618` | `0.1906` | `32/70` | `[-0.1547, +0.0283]` |
| **`G1`** (Rapid-click runs removed (`>= 5` consecutive ICIs `< 0.2 s` stripped before segmenting)) | 70 | 760 | `-0.1107` | `0.0201` | `28/70` | `[-0.2015, -0.0201]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`)) | 55 | 759 | `-0.0431` | `0.3612` | `25/55` | `[-0.1307, +0.0452]` |
| **`G3`** (Deeper segments (`max_seg_z >= 400 m`)) | 67 | 717 | `-0.0806` | `0.0979` | `30/67` | `[-0.1736, +0.0106]` |
| **`G4`** (Partial OLS `ln(rate) ~ ln(seg_dur) + ln(max_seg_z)` controlling deepest listed click depth) | 70 | 759 | `+0.0234` | `0.8052` | `33/70` | `[-0.1563, +0.2000]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Segmenting `clall.txt` by `> 120 s` gaps can split a single physical dive (`T-3524`), and `n_clicks / seg_dur` divides by `seg_dur`, which can induce a negative mechanical correlation if click counts are noisy.
- **Next decisive test:** Test click rate vs. total submerged dive duration using independent pressure-sensor dive boundaries and continuous raw-audio click detections.

## Reproduction

```bash
python3 -I experiments/s429c-segment-click-rate-vs-duration/score.py --self-test
python3 -I experiments/s429c-segment-click-rate-vs-duration/score.py --data-dir "$D" --json-out "$D/t4086.json"
python3 -I experiments/s429c-segment-click-rate-vs-duration/check.py --data-dir "$D" --score-json "$D/t4086.json"
```
