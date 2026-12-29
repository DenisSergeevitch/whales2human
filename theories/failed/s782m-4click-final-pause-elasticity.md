# T-4190 · Duration elasticity of closing pause ln(ICI3 / mean(ICI1, ICI2)) in Mediterranean 4-click codas (S782M) (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S782M`)
- **PR:** [#4190](https://github.com/DenisSergeevitch/whales2human/pull/4190)
- **Frozen plan:** [`experiments/s782m-4click-final-pause-elasticity/plan.md`](../../experiments/s782m-4click-final-pause-elasticity/plan.md) (committed in `6518d1778` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s782m-4click-final-pause-elasticity/score.py) · [`check.py`](../../experiments/s782m-4click-final-pause-elasticity/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`, `clean`, 33 `T-3340` duplicates excluded; Hersh et al. 2026, Balearic and Hellenic survey teams). Earlier looks: T-782, T-2631, T-3340, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Within 4-click clean, deduplicated Mediterranean codas (`nclicks == 4`) in reused `S782M`, does total coda duration (`sum(ICIs)`) predict the closing-pause ratio `ln(ICI3 / (0.5 * (ICI1 + ICI2)))` consistently across dates, years (`G2`), `BAL` (`G3`), and `HEL` (`G4`)? Across `78` qualifying units (`3181` items), `P1` is **`-0.1088`** (`32/78` positive, `p = 0.0819`, 95% CI `[-0.2251, 0.0079]`). Guards: `G1` `-0.0863` (`U=60`, `p=0.2134`), `G2` `-0.1868` (`U=15`, `p=0.0287`), `G3` `-0.2662` (`U=40`, `p=0.0020`), `G4` `0.0941` (`U=40`, `p=0.2537`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All clean, `T-3340`-deduplicated `S782M` codas, by `date` (`>= 6` codas/date).) | 78 | 3181 | `-0.1088` | `0.0819` | `32/78` | `[-0.2251, 0.0079]` |
| **`G1`** (High-sample dates (`>= 15` codas/date).) | 60 | 2998 | `-0.0863` | `0.2134` | `25/60` | `[-0.2145, 0.0545]` |
| **`G2`** (Clustered by survey `year` (mean of per-date stats per `year`).) | 15 | 3181 | `-0.1868` | `0.0287` | `6/15` | `[-0.3280, -0.0420]` |
| **`G3`** (Balearic sub-basin only (`loc == 'BAL'`), by `date` (`>= 6` codas/date).) | 40 | 1971 | `-0.2662` | `0.0020` | `11/40` | `[-0.4099, -0.1139]` |
| **`G4`** (Hellenic sub-basin only (`loc == 'HEL'`), by `date` (`>= 6` codas/date).) | 40 | 1210 | `0.0941` | `0.2537` | `24/40` | `[-0.0662, 0.2522]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Mixture of distinct 4-click coda types (`3+1` vs. `4R`) with different baseline durations.
- **Next decisive test:** Test closing-pause elasticity strictly within a single `3+1` coda class on independent recordings.



**Source-count validation (`codanum 5649`):** Both `score.py` and `check.py` enforce `nclicks == len(icis) + 1` in addition to `len(icis) == 3`, excluding `codanum 5649` (`HEL`, `2006-08-09`, which lists `nclicks = 5` with only 3 positive intervals) to leave `3181` verified 4-click codas overall and `1210` in `HEL`.

## Reproduction

```bash
python3 -I experiments/s782m-4click-final-pause-elasticity/score.py --self-test
python3 -I experiments/s782m-4click-final-pause-elasticity/score.py --data-dir "$D" --json-out "$D/t4190.json"
python3 -I experiments/s782m-4click-final-pause-elasticity/check.py --data-dir "$D" --score-json "$D/t4190.json"
```
