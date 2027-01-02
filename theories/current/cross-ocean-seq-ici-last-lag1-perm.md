# T-4162 · Permutation-referenced lag-1 closing interval (ICI_last) persistence across four ocean catalogues (Exploratory)

- **Status:** **Exploratory descriptive pattern across four reused ocean catalogues** (Stage 2; permutation-referenced lag-1 persistence met `p < 0.01` & `U >= 6` with consistent sign in all four catalogues; zero listener or causation claim — adjacent rows can be the same caller)
- **PR:** [#4162](https://github.com/DenisSergeevitch/whales2human/pull/4162)
- **Frozen plan:** [`experiments/cross-ocean-seq-ici-last-lag1-perm/plan.md`](../../experiments/cross-ocean-seq-ici-last-lag1-perm/plan.md) (committed in `bba7aa354` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/cross-ocean-seq-ici-last-lag1-perm/score.py) · [`check.py`](../../experiments/cross-ocean-seq-ici-last-lag1-perm/check.py) (`CHECK_PASS counts_exact=True`)
- **Datasets & earlier looks:** Reuses `S02` (Pacific), `S782M` (Mediterranean `clean`, excluding 33 `T-3340` duplicates), `S01` (Dominica), and `S03` (2023 Galápagos). Earlier looks: W01, W04, T-1852, T-2631, T-3340, T-4080–T-4084, T-4126–T-4130.

## Plain-language summary

Along the sequential coda order within each recording date across four ocean catalogues (`S02`, `S782M` clean+deduped, `S01`, `S03`), does closing interval (`ICI_last`) show positive lag-1 Spearman persistence above 200 within-date permutations? Excess lag-1 Spearman persistence above 200 within-date permutations: `S02` `0.2639` (`U=226`, `p=0.0001`), `S782M` `0.3775` (`U=80`, `p=0.0001`), `S01` `0.4976` (`U=91`, `p=0.0001`), `S03` `0.2219` (`U=23`, `p=0.0001`). Outcome: **`Exploratory`**.

## Observed results across ocean catalogues

| Catalogue | Dates | Lag-1 pairs | `mean_excess_rho` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | 226 | 23772 | `0.2639` | `0.0001` | `205/226` | `[0.2347, 0.2921]` |
| **`S782M`** | 80 | 4660 | `0.3775` | `0.0001` | `75/80` | `[0.3239, 0.4304]` |
| **`S01`** | 91 | 8583 | `0.4976` | `0.0001` | `86/91` | `[0.4465, 0.5487]` |
| **`S03`** | 23 | 662 | `0.2219` | `0.0001` | `20/23` | `[0.1420, 0.3011]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Bout-level coda-type clustering or shared behavioral tempo.
- **Next decisive test:** Compare closing-interval lag-1 persistence within vs. across callers on independent paired recordings.



**Interval range, ordering fallback, complete-date, and `S01` one-copy sensitivities:** Both `score.py` and `check.py` read all recorded intervals (`ICI1`–`ICI30`) and normalize `/` and `-` date separators in `S01` (`91` calendar dates, `8583` pairs, `S01 = 0.4976`, `p = 0.0001`). In `S02`, nonnumeric `coda_number` entries (e.g., `WatGal001`) fall back to file order, and the year-only date key `1992` groups `36` rows; restricting `S02` to complete dates gives `225` dates and `0.2633` (`p = 0.0001`). Keeping one copy per linked `S01` call in `tools/coda-pairs.csv` (`445` later-listed duplicate rows dropped) yields `S01 = 0.4989` across `8138` pairs (`91` dates, `p = 0.0001`). Because catalogue IDs and file order do not independently verify acoustic onset sequence, all findings are strictly bounded to catalogue adjacency.

**By the clock (added 29 December 2026, [#4716](https://github.com/DenisSergeevitch/whales2human/pull/4716)).** `S01` is not in time order. Its rows of 2005 to 2010 are sorted by number of clicks ([T-1459](../failed/session-trend.md)), those of 2014 to 2016 by whale inside a bout ([#4681](https://github.com/DenisSergeevitch/whales2human/pull/4681)). On 3,071 matched calls of 2014 to 2016 (14 dates, one tag per date) the score is **`0.485` by the clock of `S19A`** and `0.672` in list order. It stays above zero by the clock (exact sign flips, p = 0.0004). We have no clock for the earlier years. [Check](../../experiments/s01-clock-neighbors/README.md)

## Reproduction

```bash
python3 -I experiments/cross-ocean-seq-ici-last-lag1-perm/score.py --self-test
python3 -I experiments/cross-ocean-seq-ici-last-lag1-perm/score.py --data-dir "$D" --json-out "$D/t4162.json"
python3 -I experiments/cross-ocean-seq-ici-last-lag1-perm/check.py --data-dir "$D" --score-json "$D/t4162.json"
```
