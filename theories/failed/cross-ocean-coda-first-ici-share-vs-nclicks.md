# T-4127 · Length-normalized opening interval share vs. click count across four ocean catalogues (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed universal cross-ocean `p < 0.01` & `U >= 6` same-sign gate across `S02`, `S782M`, `S01`, `S03`; zero listener claim)
- **PR:** [#4127](https://github.com/DenisSergeevitch/whales2human/pull/4127)
- **Frozen plan:** [`experiments/cross-ocean-coda-first-ici-share-vs-nclicks/plan.md`](../../experiments/cross-ocean-coda-first-ici-share-vs-nclicks/plan.md) (committed in `aab0e174d` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/cross-ocean-coda-first-ici-share-vs-nclicks/score.py) · [`check.py`](../../experiments/cross-ocean-coda-first-ici-share-vs-nclicks/check.py) (`CHECK_PASS max_diff=8.327e-17`)
- **Datasets & earlier looks:** Reuses `S02` (Pacific, Hersh et al. 2022), `S782M` (Mediterranean `clean`, excluding 33 `T-3340` duplicate `codanum`s, Hersh et al. 2026), `S01` (Dominica, Sharma et al. 2024), and `S03` (2023 Galápagos, Beguš 2026). Earlier looks: W01, W04, T-2631, T-3340, T-4080–T-4084.

## Plain-language summary

Within each recording date across four ocean catalogues (`S02`, `S782M`, `S01`, `S03`), does coda click count (`nClicks >= 4`) predict the length-normalized opening interval share `(ICI_1 / sum(ICIs)) * (nClicks - 1)`? Results by catalogue: `S02` `-0.1047` (`U=218`, `p=0.0001`), `S782M` `-0.0070` (`U=62`, `p=0.8656`), `S01` `-0.2126` (`U=83`, `p=0.0001`), `S03` `-0.2321` (`U=23`, `p=0.0027`). Outcome: **`NOT_SUPPORTED`**.

## Observed results across ocean catalogues

| Catalogue | Dates | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | 218 | 20012 | `-0.1047` | `0.0001` | `77/218` | `[-0.1500, -0.0572]` |
| **`S782M`** | 62 | 3944 | `-0.0070` | `0.8656` | `31/62` | `[-0.0907, 0.0731]` |
| **`S01`** | 83 | 8420 | `-0.2126` | `0.0001` | `26/83` | `[-0.3072, -0.1177]` |
| **`S03`** | 23 | 563 | `-0.2321` | `0.0027` | `5/23` | `[-0.3595, -0.1000]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Regional coda-type composition (e.g., `1+1+3` / `1+3+1` long-opening codas at `nClicks == 5` vs. regular codas at other lengths).
- **Next decisive test:** Compare opening-interval share across click counts strictly within regular-rhythm codas on independent deployments.



**Interval stopping rule, `S01` date normalization, and one-copy sensitivity (`tools/coda-pairs.csv`):** Both `score.py` and `check.py` now stop at the first missing or nonpositive interval (aligning with `plan.md`, e.g., `DominicaCodas.csv` lines 5076 and 8424) and normalize `/` and `-` date separators in `S01` (`83` calendar dates, `8420` codas, `S01 = -0.21256`, `p = 0.0001`). Keeping one copy per linked call in `tools/coda-pairs.csv` (`445` later-listed duplicate rows dropped) gives `S01 = -0.21157` (`p = 0.0001`, `7978` codas across `83` dates).

## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-first-ici-share-vs-nclicks/score.py --self-test
python3 -I experiments/cross-ocean-coda-first-ici-share-vs-nclicks/score.py --data-dir "$D" --json-out "$D/t4127.json"
python3 -I experiments/cross-ocean-coda-first-ici-share-vs-nclicks/check.py --data-dir "$D" --score-json "$D/t4127.json"
```
