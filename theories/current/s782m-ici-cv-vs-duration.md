# T-4193 · Within-date coda duration vs. interval CV across Mediterranean BAL and HEL (S782M) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S782M` data** (Stage 2; met `p < 0.01` across dates, survey years, and independently in both Balearic `BAL` and Hellenic `HEL` sub-basins; zero listener or next-move claim)
- **PR:** [#4193](https://github.com/DenisSergeevitch/whales2human/pull/4193)
- **Frozen plan:** [`experiments/s782m-ici-cv-vs-duration/plan.md`](../../experiments/s782m-ici-cv-vs-duration/plan.md) (committed in `2de52b2fb` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s782m-ici-cv-vs-duration/score.py) · [`check.py`](../../experiments/s782m-ici-cv-vs-duration/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`, `clean`, 33 `T-3340` duplicates excluded; Hersh et al. 2026, Balearic and Hellenic survey teams). Earlier looks: T-782, T-2631, T-3340, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Across all clean, deduplicated `S782M` codas (`nclicks >= 4`), does total coda duration (`sum(ICIs)`) predict within-coda interval CV (`sd(ICIs) / mean(ICIs)`) consistently across dates, years (`G2`), `BAL` (`G3`), and `HEL` (`G4`)? Across `81` qualifying dates (`4345` codas), `P1` is **`-0.3139`** (`18/81` positive dates, `p = 0.0001`, 95% CI `[-0.4064, -0.2161]`). Guards: `G1` `-0.3649` (`U=67`, `p=0.0001`), `G2` (`year`) `-0.3335` (`U=16`, `p=0.0002`), `G3` (`BAL`) `-0.2436` (`U=42`, `p=0.0032`), `G4` (`HEL`) `-0.3684` (`U=41`, `p=0.0001`). Outcome: **`Exploratory`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All clean, `T-3340`-deduplicated `S782M` codas, by `date` (`>= 6` codas/date).) | 81 | 4345 | `-0.3139` | `0.0001` | `18/81` | `[-0.4064, -0.2161]` |
| **`G1`** (High-sample dates (`>= 15` codas/date).) | 67 | 4202 | `-0.3649` | `0.0001` | `11/67` | `[-0.4481, -0.2732]` |
| **`G2`** (Clustered by survey `year` (mean of per-date stats per `year`).) | 16 | 4345 | `-0.3335` | `0.0002` | `1/16` | `[-0.4204, -0.2372]` |
| **`G3`** (Balearic sub-basin only (`loc == 'BAL'`), by `date` (`>= 6` codas/date).) | 42 | 2150 | `-0.2436` | `0.0032` | `13/42` | `[-0.3886, -0.0950]` |
| **`G4`** (Hellenic sub-basin only (`loc == 'HEL'`), by `date` (`>= 6` codas/date).) | 41 | 2195 | `-0.3684` | `0.0001` | `6/41` | `[-0.4692, -0.2560]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coda-type mixture (irregular `3+1` codas vs. regular codas of different durations).
- **Next decisive test:** Test interval CV vs. duration within fixed coda types on independent deployments.



**`codanum 5649` note:** In `med.csv`, `codanum 5649` (`HEL`, `2006-08-09`) lists `nclicks = 5` but only 3 positive intervals, so its interval sum may be incomplete. Excluding that row gives `-0.3139` across `81` dates (unchanged verdict).

## Reproduction

```bash
python3 -I experiments/s782m-ici-cv-vs-duration/score.py --self-test
python3 -I experiments/s782m-ici-cv-vs-duration/score.py --data-dir "$D" --json-out "$D/t4193.json"
python3 -I experiments/s782m-ici-cv-vs-duration/check.py --data-dir "$D" --score-json "$D/t4193.json"
```
