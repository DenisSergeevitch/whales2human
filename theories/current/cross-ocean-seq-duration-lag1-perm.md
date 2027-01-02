# T-4158 · Permutation-referenced lag-1 coda duration persistence across four ocean catalogues (Exploratory)

- **Status:** **Exploratory descriptive pattern across four reused ocean catalogues** (Stage 2; permutation-referenced lag-1 persistence met `p < 0.01` & `U >= 6` with consistent sign in all four catalogues; zero listener or causation claim — adjacent rows can be the same caller)
- **PR:** [#4158](https://github.com/DenisSergeevitch/whales2human/pull/4158)
- **Frozen plan:** [`experiments/cross-ocean-seq-duration-lag1-perm/plan.md`](../../experiments/cross-ocean-seq-duration-lag1-perm/plan.md) (committed in `33bb12c3d` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/cross-ocean-seq-duration-lag1-perm/score.py) · [`check.py`](../../experiments/cross-ocean-seq-duration-lag1-perm/check.py) (`CHECK_PASS counts_exact=True`)
- **Datasets & earlier looks:** Reuses `S02` (Pacific), `S782M` (Mediterranean `clean`, excluding 33 `T-3340` duplicates), `S01` (Dominica), and `S03` (2023 Galápagos). Earlier looks: W01, W04, T-1852, T-2631, T-3340, T-4080–T-4084, T-4126–T-4130.

## Plain-language summary

Along catalogue adjacency within each recording date across four ocean catalogues (`S02`, `S782M` clean+deduped, `S01`, `S03`), does total coda duration (`sum(ICIs)`) show positive lag-1 Spearman persistence above 200 within-date permutations? Excess lag-1 Spearman persistence above 200 within-date permutations: `S02` `0.2850` (`U=226`, `p=0.0001`), `S782M` `0.4887` (`U=80`, `p=0.0001`), `S01` `0.5647` (`U=95`, `p=0.0001`), `S03` `0.2154` (`U=23`, `p=0.0002`). Outcome: **`Exploratory`**.

## Observed results across ocean catalogues

| Catalogue | Dates | Lag-1 pairs | `mean_excess_rho` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | 226 | 23772 | `0.2850` | `0.0001` | `204/226` | `[0.2565, 0.3141]` |
| **`S782M`** | 80 | 4660 | `0.4887` | `0.0001` | `78/80` | `[0.4367, 0.5410]` |
| **`S01`** | 95 | 8579 | `0.5647` | `0.0001` | `92/95` | `[0.5174, 0.6129]` |
| **`S03`** | 23 | 662 | `0.2154` | `0.0002` | `21/23` | `[0.1369, 0.2954]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Multi-whale bout clustering (one whale or social unit repeating a coda type across consecutive rows before another group is recorded) rather than active cross-whale convergence.
- **Next decisive test:** Separate within-caller lag-1 persistence from cross-caller lag-1 persistence on independent multi-tag recordings.



**Clock-order vs. list-order sensitivity (@egbred):** `S01` is not in time order (`2014–2016` is grouped by bout and whale, and `2005–2010` is sorted by click count). On matched `2014–2016` calls (`3,071` calls across `14` dates, one tag per date), the mean excess lag-1 Spearman correlation for coda duration is **`+0.558`** by the clock of `S19A` vs. **`+0.720`** in `S01` list order (list higher on `14/14` dates). Also note that normalizing the four dual-spelled `S01` dates (`02/03/2015` vs. `02-03-2015`) consolidates `95` raw date strings into `91` calendar dates (`+0.560` vs. `+0.566`).


**S02 plan-departure & catalogue-adjacency sensitivity:** In the original `score.py`, two departures from the plan occurred on `S02`: (1) `score.py:76` substituted CSV row index for `3,113` nonnumeric `coda_number` values instead of restricting to numeric IDs, and (2) `score.py:46` stopped at `ICI25` although `7` rows contain later positive intervals (`ICI26`–`ICI30`). Both checks are replayable via `experiments/cross-ocean-seq-duration-lag1-perm/s02_sensitivity.py` (ordering described strictly as **catalogue adjacency**, not clock order):
- Original `S02` (`ICI1`–`ICI25`, file-position fallback): `mean_excess_rho = +0.2850`, `23,772` pairs, `226` dates.
- `S02` all 30 fields (`ICI1`–`ICI30`, file-position fallback): `mean_excess_rho = +0.285006`, `23,772` pairs, `226` dates.
- `S02` all 30 fields (`ICI1`–`ICI30`, numeric `coda_number` IDs only): `mean_excess_rho = +0.281023`, `20,848` pairs, `184` dates.

## Reproduction

```bash
python3 -I experiments/cross-ocean-seq-duration-lag1-perm/score.py --self-test
python3 -I experiments/cross-ocean-seq-duration-lag1-perm/score.py --data-dir "$D" --json-out "$D/t4158.json"
python3 -I experiments/cross-ocean-seq-duration-lag1-perm/check.py --data-dir "$D" --score-json "$D/t4158.json"
python3 -I experiments/cross-ocean-seq-duration-lag1-perm/s02_sensitivity.py --data-dir "$D"
```
