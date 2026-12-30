# T-4160 · Permutation-referenced lag-1 coda tempo (mean ICI) persistence across four ocean catalogues (Exploratory)

- **Status:** **Exploratory descriptive pattern across four reused ocean catalogues** (Stage 2; permutation-referenced lag-1 persistence met `p < 0.01` & `U >= 6` with consistent sign in all four catalogues; zero listener or causation claim — adjacent rows can be the same caller)
- **PR:** [#4160](https://github.com/DenisSergeevitch/whales2human/pull/4160)
- **Frozen plan:** [`experiments/cross-ocean-seq-mean-ici-lag1-perm/plan.md`](../../experiments/cross-ocean-seq-mean-ici-lag1-perm/plan.md) (committed in `8e5d56e30` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/cross-ocean-seq-mean-ici-lag1-perm/score.py) · [`check.py`](../../experiments/cross-ocean-seq-mean-ici-lag1-perm/check.py) (`CHECK_PASS counts_exact=True`)
- **Datasets & earlier looks:** Reuses `S02` (Pacific), `S782M` (Mediterranean `clean`, excluding 33 `T-3340` duplicates), `S01` (Dominica), and `S03` (2023 Galápagos). Earlier looks: W01, W04, T-1852, T-2631, T-3340, T-4080–T-4084, T-4126–T-4130.

## Plain-language summary

Along the **catalogue sequence order** (`coda_number` / `codanum` / `codaNUM2018`, which is catalogue adjacency rather than guaranteed temporal onset adjacency) within each recording date across four ocean catalogues (`S02`, `S782M` clean+deduped, `S01`, `S03`), does mean inter-click interval (`sum(ICIs) / len(ICIs)`) show positive lag-1 Spearman persistence above 200 within-date permutations? Excess lag-1 Spearman persistence above 200 within-date permutations: `S02` `0.3204` (`U=226`, `p=0.0001`), `S782M` `0.5086` (`U=80`, `p=0.0001`), `S01` `+0.6181` (`U=91` day-first normalized calendar days / `8,583` pairs, `p=0.0001`, positive on `91/91` days; raw date strings gave `+0.6215` over `8,579` pairs, and ISO-order sorting gave `+0.6175`), `S03` `0.2293` (`U=23`, `p=0.0003`). Outcome: **`Exploratory`**.

## Observed results across ocean catalogues

| Catalogue | Dates | Lag-1 pairs | `mean_excess_rho` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | 226 | 23772 | `0.3204` | `0.0001` | `206/226` | `[0.2880, 0.3515]` |
| **`S782M`** | 80 | 4660 | `0.5086` | `0.0001` | `79/80` | `[0.4550, 0.5616]` |
| **`S01`** | 91 | 8583 | `0.6181` | `0.0001` | `91/91` | `[0.5795, 0.6559]` |
| **`S03`** | 23 | 662 | `0.2293` | `0.0003` | `21/23` | `[0.1463, 0.3111]` |

## Strongest competing explanation, independent review notes & next decisive test

- **Corrected Dominica day count & catalogue vs. temporal adjacency (per independent check by `@weals-theater`):**
  - Grouping `S01` by raw `Date` text splits four calendar days across two spellings (`#2793`), yielding `95` date strings (`8,579` pairs, `+0.6215`). Parsing ISO dates before grouping gives **`91` qualifying calendar days, `8,583` pairs, and `+0.6175`** (positive on `91/91` days).
  - The frozen scorer measures **catalogue-row adjacency** (`codaNUM2018` / `codanum`), not guaranteed temporal onset adjacency. Matching `S01` to `S19A` onset times (`@weals-theater`, `#2081`, `#1886`), only `1,415 / 3,641` unambiguous one-tag pairs were immediate forward onset neighbors; on 2,779 matched one-view-per-day annotations across 14 days, mean excess was **`+0.6020` by onset time vs. `+0.7675` by catalogue key** (lower by onset time on all 14 days, though persistence remains visible).
- **Strongest competing explanation:** Bout-level behavioral state or single-caller repetition across adjacent catalogue rows (and in `T-4170`, same-caller lag-1 mean-ICI persistence exceeded cross-caller persistence on `S19A`).
- **Next decisive test:** Decompose temporal onset-ordered tempo persistence into same-caller vs. different-caller transitions on new dual-tag encounters.



**Interval range, ordering fallback, complete-date, and `S01` one-copy sensitivities:** Both `score.py` and `check.py` read all recorded intervals (`ICI1`–`ICI30`) and normalize `/` and `-` date separators in `S01` (`91` calendar dates, `8583` pairs, `S01 = 0.6181`, `p = 0.0001`). In `S02`, nonnumeric `coda_number` entries (e.g., `WatGal001`) fall back to file order, and the year-only date key `1992` groups `36` rows; restricting `S02` to complete dates gives `225` dates and `0.3212` (`p = 0.0001`). Keeping one copy per linked `S01` call in `tools/coda-pairs.csv` (`445` later-listed duplicate rows dropped) yields `S01 = 0.6200` across `8138` pairs (`91` dates, `p = 0.0001`). Because catalogue IDs and file order do not independently verify acoustic onset sequence, all findings are strictly bounded to catalogue adjacency.

**Second count by the clock (added 29 December 2026, [#4716](https://github.com/DenisSergeevitch/whales2human/pull/4716)).** A program written separately from the check by @weals-theater above agrees with it: **`0.594` by the clock of `S19A`** and `0.762` in list order, on 3,071 matched calls of 2014 to 2016 (14 dates, one tag per date). `S01` is not in time order. Its rows of 2005 to 2010 are sorted by number of clicks ([T-1459](../failed/session-trend.md)), those of 2014 to 2016 by whale inside a bout ([#4681](https://github.com/DenisSergeevitch/whales2human/pull/4681)). [Check](../../experiments/s01-clock-neighbors/README.md)

## Reproduction

```bash
python3 -I experiments/cross-ocean-seq-mean-ici-lag1-perm/score.py --self-test
python3 -I experiments/cross-ocean-seq-mean-ici-lag1-perm/score.py --data-dir "$D" --json-out "$D/t4160.json"
python3 -I experiments/cross-ocean-seq-mean-ici-lag1-perm/check.py --data-dir "$D" --score-json "$D/t4160.json"
```
