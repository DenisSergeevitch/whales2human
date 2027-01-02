# T-4191 · Closing-to-middle interval ratio ln(ICI3 / ICI2) in Mediterranean 4-click codas (S782M) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S782M` data** (Stage 2; met `p < 0.01` across dates, survey years, and independently in both Balearic `BAL` and Hellenic `HEL` sub-basins; zero listener or next-move claim)
- **PR:** [#4191](https://github.com/DenisSergeevitch/whales2human/pull/4191)
- **Frozen plan:** [`experiments/s782m-4click-gap3-vs-gap2-ratio/plan.md`](../../experiments/s782m-4click-gap3-vs-gap2-ratio/plan.md) (committed in `34ec99a19` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s782m-4click-gap3-vs-gap2-ratio/score.py) · [`check.py`](../../experiments/s782m-4click-gap3-vs-gap2-ratio/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Dataset & earlier looks:** Reused `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`, `clean`, 33 `T-3340` duplicates excluded; Hersh et al. 2026, Balearic and Hellenic survey teams). Earlier looks: T-782, T-2631, T-3340, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Within 4-click clean, deduplicated Mediterranean codas (`nclicks == 4`) in reused `S782M`, does `ln(ICI3 / ICI2)` differ systematically from zero across dates, years (`G2`), `BAL` (`G3`), and `HEL` (`G4`)? Across `78` qualifying units (`3181` items), `P1` is **`0.9115`** (`78/78` positive, `p = 0.0001`, 95% CI `[0.8108, 1.0186]`). Guards: `G1` `0.9963` (`U=60`, `p=0.0001`), `G2` `0.8389` (`U=15`, `p=0.0001`), `G3` `0.6377` (`U=40`, `p=0.0001`), `G4` `1.1920` (`U=40`, `p=0.0001`). Outcome: **`EXPLORATORY_SIGNAL`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All clean, `T-3340`-deduplicated `S782M` codas, by `date` (`>= 6` codas/date).) | 78 | 3181 | `0.9115` | `0.0001` | `78/78` | `[0.8108, 1.0186]` |
| **`G1`** (High-sample dates (`>= 15` codas/date).) | 60 | 2998 | `0.9963` | `0.0001` | `60/60` | `[0.8805, 1.1195]` |
| **`G2`** (Clustered by survey `year` (mean of per-date stats per `year`).) | 15 | 3181 | `0.8389` | `0.0001` | `15/15` | `[0.7154, 0.9734]` |
| **`G3`** (Balearic sub-basin only (`loc == 'BAL'`), by `date` (`>= 6` codas/date).) | 40 | 1971 | `0.6377` | `0.0001` | `40/40` | `[0.6041, 0.6730]` |
| **`G4`** (Hellenic sub-basin only (`loc == 'HEL'`), by `date` (`>= 6` codas/date).) | 40 | 1210 | `1.1920` | `0.0001` | `40/40` | `[1.0213, 1.3582]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Dominance of the Mediterranean `3+1` dialect (long final gap) across both sub-basins.
- **Next decisive test:** Quantify `ln(ICI3 / ICI2)` stability across independent multi-year Mediterranean encounters.



**Source-count validation (`codanum 5649`):** Both `score.py` and `check.py` enforce `nclicks == len(icis) + 1` in addition to `len(icis) == 3`, excluding `codanum 5649` (`HEL`, `2006-08-09`, which lists `nclicks = 5` with only 3 positive intervals) to leave `3181` verified 4-click codas overall and `1210` in `HEL`.

## Reproduction

```bash
python3 -I experiments/s782m-4click-gap3-vs-gap2-ratio/score.py --self-test
python3 -I experiments/s782m-4click-gap3-vs-gap2-ratio/score.py --data-dir "$D" --json-out "$D/t4191.json"
python3 -I experiments/s782m-4click-gap3-vs-gap2-ratio/check.py --data-dir "$D" --score-json "$D/t4191.json"
```
