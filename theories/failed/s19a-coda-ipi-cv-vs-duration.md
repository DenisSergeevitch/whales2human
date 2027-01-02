# T-4077 · Within-coda click IPI dispersion (CV) vs. coda duration in single-wearer S19A cells (`13` days, `19` tags)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; individual vocal acoustics; zero listener or social-call claim; reused recordings)
- **PR:** [#4077](https://github.com/DenisSergeevitch/whales2human/pull/4077)
- **Frozen plan:** [`experiments/s19a-coda-ipi-cv-vs-duration/plan.md`](../../experiments/s19a-coda-ipi-cv-vs-duration/plan.md) (committed in `2c66fc853` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s19a-coda-ipi-cv-vs-duration/score.py) · [`check.py`](../../experiments/s19a-coda-ipi-cv-vs-duration/check.py) (pure Python stdlib, max diff `1.388e-17`)
- **Datasets:** Reused `S19A` (`S19A.csv`, `Focal in {"1", "1.0"}`, `2–9 ms` valid `IPI` excluding `65535`, cross-tag duplicates within `(date, m)` at `<= 0.002 s` excluded on both copies; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant) with recording dates resolved via `S01` (`DominicaCodas.csv`, `encoding="utf-8-sig"`; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project).

## Plain-language summary

Within single-wearer `(date, Tag, guy_coda_type, m)` cells (`n >= 10`, `>= 3` valid `2–9 ms` click IPIs per coda) in `S19A`, does within-coda click-to-click IPI dispersion (`CV = SD/mean`) vary systematically with coda duration (`Spearman rho(ln(Duration), CV(IPI))`)? Across `13` recording days (`19` tags, `1,032` observations), `P1` is **`+0.0708`** (`9/13` positive days, `p_day = 0.26294`, 95% CI `[-0.0314, +0.1878]`), with guards `G1` `+0.1037` (`p = 0.39062`), `G2` `+0.0691` (`p = 0.28491`), `G3` `+0.0777` (`p = 0.17480`), `G4` `+0.0538` (`p = 0.44702`), yielding **`NOT_SUPPORTED`** under the frozen `p_day < 0.01` rule.

## Observed results vs. pre-registered guards

| Spec | Days | Tags | Observations | `mean_stat` | `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All qualifying cells (`>= 3` valid `2–9 ms` IPIs per coda)) | 13 | 19 | 1,032 | `+0.0708` | `0.26294` | `9/13` | `[-0.0314, +0.1878]` |
| **`G1`** (`even` codas subset (`max(mean_ICI)/min(mean_ICI) <= 1.5`, descriptive)) | 7 | 9 | 221 | `+0.1037` | `0.39062` | `5/7` | `[-0.1056, +0.3255]` |
| **`G2`** (`min(ICI) > 50 ms` echo guard) | 13 | 19 | 1,020 | `+0.0691` | `0.28491` | `9/13` | `[-0.0389, +0.1877]` |
| **`G3`** (Robust dispersion `IQR / median`) | 13 | 19 | 1,032 | `+0.0777` | `0.17480` | `9/13` | `[-0.0205, +0.1818]` |
| **`G4`** (Longer codas (`nClicks >= 5`)) | 13 | 18 | 1,006 | `+0.0538` | `0.44702` | `9/13` | `[-0.0611, +0.1808]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `S19A` provides only `13` qualifying focal recording days from Dominica, and within-coda IPI scatter combines biological pulse variation with off-axis tag-to-head geometry and IPI-extractor noise.
- **Next decisive test:** Measure within-coda click IPI dispersion on calibrated on-axis multi-hydrophone arrays (`>= 30` encounters).



## Relation to #3546 and Exploratory No-Type Follow-Up

This test is directly related to @lebedevilya's [#3546](https://github.com/DenisSergeevitch/whales2human/pull/3546) (test 2a), which asked whether slower wearer codas have more scattered inter-pulse intervals; its pooled CV test was inconclusive, whereas its date-level analysis gave `+0.159` (`p = 0.007`). Our frozen primary test differs in grouping, eligibility, and weighting: it stratifies cells by `(date, tag, guy_coda_type, m = nClicks - 1)`, requires `>= 10` codas per cell, averages cell correlations within tag and then equally across days (`13` days, `19` tags, `1,032` codas, `P1 = +0.0708`, `p = 0.26294`).

**Exploratory follow-up (removing `guy_coda_type` from cell grouping, keeping all other filters, `>= 10`-call minimum per `(date, tag, m)` cell, and tag-then-day averaging):** `13` days, `19` tags, `1,103` codas, mean Spearman `rho = +0.1151`, exact day sign-flip `p = 0.04346` (`11/13` positive days). Dropping the coda-type stratification recovers `71` additional codas in smaller type cells and shifts the estimate modestly upward, though it remains exploratory and above the frozen `0.01` threshold.

## Reproduction

```bash
python3 -I experiments/s19a-coda-ipi-cv-vs-duration/score.py --self-test
python3 -I experiments/s19a-coda-ipi-cv-vs-duration/score.py --data-dir "$D" --json-out "$D/t4077.json"
python3 -I experiments/s19a-coda-ipi-cv-vs-duration/check.py --data-dir "$D" --score-json "$D/t4077.json"
```
