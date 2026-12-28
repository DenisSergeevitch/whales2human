# T-4130 · Edge vs. interior interval ratio ln(mean_edge / mean_interior) across four ocean catalogues (Exploratory)

- **Status:** **Exploratory descriptive pattern across four reused ocean catalogues** (Stage 2; all four catalogues met `p < 0.01` & `U >= 6` with consistent sign on reused data; zero listener or next-move claim)
- **PR:** [#4130](https://github.com/DenisSergeevitch/whales2human/pull/4130)
- **Frozen plan:** [`experiments/cross-ocean-coda-edge-vs-interior-ratio/plan.md`](../../experiments/cross-ocean-coda-edge-vs-interior-ratio/plan.md) (committed in `afc460492` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/cross-ocean-coda-edge-vs-interior-ratio/score.py) · [`check.py`](../../experiments/cross-ocean-coda-edge-vs-interior-ratio/check.py) (`CHECK_PASS max_diff=3.469e-18`)
- **Datasets & earlier looks:** Reuses `S02` (Pacific, Hersh et al. 2022), `S782M` (Mediterranean `clean`, excluding 33 `T-3340` duplicate `codanum`s, Hersh et al. 2026), `S01` (Dominica, Sharma et al. 2024), and `S03` (2023 Galápagos, Beguš 2026). Earlier looks: W01, W04, T-2631, T-3340, T-4080–T-4084.

## Plain-language summary

Within each recording date across four ocean catalogues (`S02`, `S782M`, `S01`, `S03`) for codas with `>= 5` clicks (`m >= 4` intervals), does `ln(mean(ICI_1, ICI_last) / mean(ICI_2 .. ICI_{m-1}))` differ systematically from zero? Results by catalogue: `S02` `0.1846` (`U=213`, `p=0.0001`), `S782M` `0.1345` (`U=43`, `p=0.0001`), `S01` `0.0212` (`U=89`, `p=0.0137`), `S03` `0.1527` (`U=22`, `p=0.0040`). Outcome: **`Exploratory`**.

## Observed results across ocean catalogues

| Catalogue | Dates | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | 213 | 16597 | `0.1846` | `0.0001` | `164/213` | `[0.1543, 0.2169]` |
| **`S782M`** | 43 | 1107 | `0.1345` | `0.0001` | `42/43` | `[0.1115, 0.1620]` |
| **`S01`** | 89 | 7762 | `0.0212` | `0.0137` | `52/89` | `[0.0053, 0.0379]` |
| **`S03`** | 22 | 381 | `0.1527` | `0.0040` | `17/22` | `[0.0594, 0.2526]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coda-type specific long opening or closing intervals (e.g., `1+1+3` or `4+1` rubato) creating regional rather than species-universal edge lengthening.
- **Next decisive test:** Compare edge-to-interior ratio within regular-rhythm codas across independent populations.



**Interval stopping rule, `S01` date normalization, and one-copy sensitivity (`tools/coda-pairs.csv`):** Both `score.py` and `check.py` now stop at the first missing or nonpositive interval (aligning with `plan.md`, e.g., `DominicaCodas.csv` lines 5076 and 8424) and normalize `/` and `-` date separators in `S01` (`89` calendar dates, `7762` codas, `S01 = +0.02118`, `p = 0.0137`). Keeping one copy per linked call in `tools/coda-pairs.csv` (`445` later-listed duplicate rows dropped) gives `S01 = +0.02115` (`p = 0.0137`, `7322` codas across `89` dates).

## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-edge-vs-interior-ratio/score.py --self-test
python3 -I experiments/cross-ocean-coda-edge-vs-interior-ratio/score.py --data-dir "$D" --json-out "$D/t4130.json"
python3 -I experiments/cross-ocean-coda-edge-vs-interior-ratio/check.py --data-dir "$D" --score-json "$D/t4130.json"
```
