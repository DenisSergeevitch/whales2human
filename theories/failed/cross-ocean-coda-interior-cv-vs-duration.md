# T-4128 · Within-date coda duration vs. interior-interval CV across four ocean catalogues (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed universal cross-ocean `p < 0.01` & `U >= 6` same-sign gate across `S02`, `S782M`, `S01`, `S03`; zero listener claim)
- **PR:** [#4128](https://github.com/DenisSergeevitch/whales2human/pull/4128)
- **Frozen plan:** [`experiments/cross-ocean-coda-interior-cv-vs-duration/plan.md`](../../experiments/cross-ocean-coda-interior-cv-vs-duration/plan.md) (committed in `46b584896` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/cross-ocean-coda-interior-cv-vs-duration/score.py) · [`check.py`](../../experiments/cross-ocean-coda-interior-cv-vs-duration/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Datasets & earlier looks:** Reuses `S02` (Pacific, Hersh et al. 2022), `S782M` (Mediterranean `clean`, excluding 33 `T-3340` duplicate `codanum`s, Hersh et al. 2026), `S01` (Dominica, Sharma et al. 2024), and `S03` (2023 Galápagos, Beguš 2026). Earlier looks: W01, W04, T-2631, T-3340, T-4080–T-4084.

## Plain-language summary

Within each recording date across four ocean catalogues (`S02`, `S782M`, `S01`, `S03`) for codas with `>= 5` clicks (`>= 4` intervals, so `>= 2` interior intervals `ICI_2 .. ICI_{m-1}`), does total coda duration (`sum(ICIs)`) predict the coefficient of variation (`sd / mean`, ddof=0) of the interior intervals? Results by catalogue: `S02` `0.1297` (`U=213`, `p=0.0001`), `S782M` `-0.1873` (`U=43`, `p=0.0002`), `S01` `0.3649` (`U=89`, `p=0.0001`), `S03` `-0.0449` (`U=22`, `p=0.6229`). Outcome: **`NOT_SUPPORTED`**.

## Observed results across ocean catalogues

| Catalogue | Dates | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | 213 | 16597 | `0.1297` | `0.0001` | `137/213` | `[0.0845, 0.1762]` |
| **`S782M`** | 43 | 1107 | `-0.1873` | `0.0002` | `12/43` | `[-0.2746, -0.0970]` |
| **`S01`** | 89 | 7762 | `0.3649` | `0.0001` | `74/89` | `[0.2937, 0.4349]` |
| **`S03`** | 22 | 381 | `-0.0449` | `0.6229` | `11/22` | `[-0.2165, 0.1241]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Mixture of short regular codas and longer multi-part codas (`1+1+3`, etc.) within the same date.
- **Next decisive test:** Test interior-interval CV vs. duration at fixed coda type within individual callers.



**Interval stopping rule, `S01` date normalization, and one-copy sensitivity (`tools/coda-pairs.csv`):** Both `score.py` and `check.py` now stop at the first missing or nonpositive interval (aligning with `plan.md`, e.g., `DominicaCodas.csv` lines 5076 and 8424) and normalize `/` and `-` date separators in `S01` (`89` calendar dates, `7762` codas, `S01 = +0.36494`, `p = 0.0001`). Keeping one copy per linked call in `tools/coda-pairs.csv` (`445` later-listed duplicate rows dropped) gives `S01 = +0.36561` (`p = 0.0001`, `7322` codas across `89` dates).

## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-interior-cv-vs-duration/score.py --self-test
python3 -I experiments/cross-ocean-coda-interior-cv-vs-duration/score.py --data-dir "$D" --json-out "$D/t4128.json"
python3 -I experiments/cross-ocean-coda-interior-cv-vs-duration/check.py --data-dir "$D" --score-json "$D/t4128.json"
```
