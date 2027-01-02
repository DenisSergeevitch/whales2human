# T-4192 · Within-date click count vs. mean click interval across Mediterranean BAL and HEL (S782M) (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S782M`)
- **PR:** [#4192](https://github.com/DenisSergeevitch/whales2human/pull/4192)
- **Frozen plan:** [`experiments/s782m-nclicks-vs-mean-ici/plan.md`](../../experiments/s782m-nclicks-vs-mean-ici/plan.md) (committed in `3424edc74` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s782m-nclicks-vs-mean-ici/score.py) · [`check.py`](../../experiments/s782m-nclicks-vs-mean-ici/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`, `clean`, 33 `T-3340` duplicates excluded; Hersh et al. 2026, Balearic and Hellenic survey teams). Earlier looks: T-782, T-2631, T-3340, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Across all clean, deduplicated `S782M` codas (`nclicks >= 4`), does click count (`nclicks`) predict mean click interval (`sum(ICIs) / (nclicks - 1)`) consistently across dates, years (`G2`), `BAL` (`G3`), and `HEL` (`G4`)? Across `62` qualifying dates (`3944` codas), `P1` is **`0.0411`** (`27/62` positive dates, `p = 0.4815`, 95% CI `[-0.0708, 0.1553]`). Guards: `G1` `0.0789` (`U=56`, `p=0.1986`), `G2` (`year`) `-0.0914` (`U=14`, `p=0.3134`), `G3` (`BAL`) `-0.3035` (`U=23`, `p=0.0001`), `G4` (`HEL`) `0.2610` (`U=40`, `p=0.0011`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All clean, `T-3340`-deduplicated `S782M` codas, by `date` (`>= 6` codas/date).) | 62 | 3944 | `0.0411` | `0.4815` | `27/62` | `[-0.0708, 0.1553]` |
| **`G1`** (High-sample dates (`>= 15` codas/date).) | 56 | 3884 | `0.0789` | `0.1986` | `26/56` | `[-0.0349, 0.1999]` |
| **`G2`** (Clustered by survey `year` (mean of per-date stats per `year`).) | 14 | 3944 | `-0.0914` | `0.3134` | `6/14` | `[-0.2578, 0.0780]` |
| **`G3`** (Balearic sub-basin only (`loc == 'BAL'`), by `date` (`>= 6` codas/date).) | 23 | 1755 | `-0.3035` | `0.0001` | `1/23` | `[-0.3926, -0.2146]` |
| **`G4`** (Hellenic sub-basin only (`loc == 'HEL'`), by `date` (`>= 6` codas/date).) | 40 | 2169 | `0.2610` | `0.0011` | `27/40` | `[0.1253, 0.3907]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coda-type repertoire structure (e.g., slow 4-click `3+1` codas vs. faster longer codas).
- **Next decisive test:** Test click-count vs. mean-ICI scaling within individual callers on independent Mediterranean tags.



**`codanum 5649` discrepancy:** In `med.csv`, `codanum 5649` (`HEL`, `2006-08-09`) lists `nclicks = 5` but contains only 3 positive intervals; the frozen scorer infers click count as `len(icis) + 1 = 4`. Excluding `codanum 5649` leaves `3,943` eligible rows and yields the same rounded estimate (`+0.0411`) and negative verdict.

## Reproduction

```bash
python3 -I experiments/s782m-nclicks-vs-mean-ici/score.py --self-test
python3 -I experiments/s782m-nclicks-vs-mean-ici/score.py --data-dir "$D" --json-out "$D/t4192.json"
python3 -I experiments/s782m-nclicks-vs-mean-ici/check.py --data-dir "$D" --score-json "$D/t4192.json"
```
