# T-3531 · Inter-coda gap vs. tempo change in chronological single-wearer `S19A` sequences (`13` days, `19` tags)

- **Verdict:** `NOT_SUPPORTED` (strictly under the frozen `G1 < 0.01` gate; `P1`, `G2`, and `G3` all pass at `p_day < 0.0015`; Stage 2; zero listener claim; reused recordings)
- **PR:** [#3531](https://github.com/DenisSergeevitch/whales2human/pull/3531)
- **Frozen plan:** [`experiments/s19a-inter-coda-gap-vs-tempo-change/plan.md`](../../experiments/s19a-inter-coda-gap-vs-tempo-change/plan.md) (committed in `0180013d4` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s19a-inter-coda-gap-vs-tempo-change/score.py) · [`check.py`](../../experiments/s19a-inter-coda-gap-vs-tempo-change/check.py) (pure Python stdlib, max diff `6.939e-18`)
- **Datasets:** Reused `S19A` (`S19A.csv`, `Focal in {"1", "1.0"}`, `1,312` deduplicated focal codas across `19` tags / `13` recording days, cross-tag duplicates within `(date, m)` at `<= 0.002 s` excluded on both copies; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant) with recording dates resolved via `S01` (`DominicaCodas.csv` opened with `encoding="utf-8-sig"`; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project).

## Plain-language summary

In chronological single-wearer coda sequences (`S19A`, sorted by `TsTo`), does a whale's coda tempo drift further (`|ln(Dur_{t+1}) - ln(Dur_t)|`) as more time (`ln(dt)`) elapses between consecutive same-type codas? Across `0.5–600 s` (`P1`, `13` days, `19` tags, `1,074` pairs), the slope is positive in **`12/13` recording days** (`+0.0328`, exact two-sided `p_day = 0.00122`, 95% CI `[+0.0197, +0.0460]`), and both Spearman rank correlation (`G2`: `+0.2277`, `12/13` pos, `p_day = 0.00146`) and the `> 50 ms` echo guard (`G3`: `+0.0285`, `12/13` pos, `p_day = 0.00146`) pass comfortably at `p < 0.01`. However, the pre-registered short-gap guard (`G1`, `0.5–30 s`, `12` days, `988` pairs), while positive with nearly identical magnitude (`+0.0281`, `9/12` pos, 95% CI `[+0.0086, +0.0459]`), yields exact `p_day = 0.01953`, missing the frozen `p < 0.01` gate. Respecting the frozen decision rule without moving the goalposts, the verdict is **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Metric | Days | Tags | Pairs | `mean_stat` | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (`0.5–600 s`, OLS)** | Slope on `ln(dt)` | 13 | 19 | 1,074 | `+0.0328` | `0.00122` | `12/13` | `[+0.0197, +0.0460]` |
| **`G1` (`0.5–30 s`, short bout)** | Slope on `ln(dt)` | 12 | 18 | 988 | `+0.0281` | `0.01953` | `9/12` | `[+0.0086, +0.0459]` |
| **`G2` (`0.5–600 s`, Spearman)** | Rank `rho` | 13 | 19 | 1,074 | `+0.2277` | `0.00146` | `12/13` | `[+0.1201, +0.3462]` |
| **`G3` (`min(ICI) > 50 ms`)** | Slope on `ln(dt)` | 13 | 19 | 1,021 | `+0.0285` | `0.00146` | `12/13` | `[+0.0164, +0.0403]` |
| **`G4` (`even` codas subset)** | Slope on `ln(dt)` | 7 | 9 | 212 | `+0.0274` | `0.03125` | `6/7` | `[+0.0107, +0.0476]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `S19A` contains only `12–13` qualifying focal recording days (all from Dominica), limiting statistical power for the narrow `0.5–30 s` short-gap window (`G1`: `p = 0.0195`) and leaving open whether the `0.5–600 s` drift reflects gradual within-bout decay or discrete tempo resets across separate bouts (`> 30 s`).
- **Next decisive test:** Collect `>= 25` recording days of timestamped single-wearer focal codas across multiple clans and directly compare within-bout (`dt <= 30 s`) vs. across-bout (`30 < dt <= 600 s`) tempo jumps to test whether tempo memory decays continuously or resets at bout boundaries.

## Reproduction

```bash
python3 -I experiments/s19a-inter-coda-gap-vs-tempo-change/score.py --self-test
python3 -I experiments/s19a-inter-coda-gap-vs-tempo-change/score.py --data-dir "$D" --json-out "$D/t3531.json"
python3 -I experiments/s19a-inter-coda-gap-vs-tempo-change/check.py --data-dir "$D" --score-json "$D/t3531.json"
```
