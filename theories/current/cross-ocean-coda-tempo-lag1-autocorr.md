# T-2984 · Consecutive same-type codas show strong lag-1 tempo persistence across all three oceans and survive linear detrending (`S02`, `S782M`, `S01`, `S19A`)

- **Verdict:** `CROSS_OCEAN_TEMPO_PERSISTENT` (Stage 2; zero listener claim)
- **PR:** [#2984](https://github.com/DenisSergeevitch/whales2human/pull/2984)
- **Frozen plan:** [`experiments/cross-ocean-coda-tempo-lag1-autocorr/plan.md`](../../experiments/cross-ocean-coda-tempo-lag1-autocorr/plan.md)
- **Scorer & independent verifier:** [`score.py`](../../experiments/cross-ocean-coda-tempo-lag1-autocorr/score.py) · [`check.py`](../../experiments/cross-ocean-coda-tempo-lag1-autocorr/check.py) (pure Python stdlib, max diff `2.220e-16`)
- **Datasets:** Reused recordings across three independent oceans (`S02` Pacific `pacific_coda_data.csv`, `S782M` Mediterranean `med.csv` `clean`, `S01` Dominica `DominicaCodas.csv`) plus the overlapping chronological single-wearer focal DTAG view (`S19A` `S19A.csv`, never double-counted with `S01`); all SHA-256 verified at runtime.

## Plain-language summary

Sharma et al. (2024) previously reported that adjacent codas in Dominica differ less in duration than random pairs of the same type. On reused recordings across all three independent oceans, we tested the exact permutation-bias-corrected lag-1 autocorrelation (`adj_raw = r_1 + 1/n`, whose exact expectation under random ordering is `0`) of coda tempo (`ln(Duration)`) between **catalogue neighbours** in same-day, same-group, same-type cells (`n >= 10`): Pacific `S02` (**`+0.2047`**, `147/162` days positive, `p_day = 0.0001`), Mediterranean `S782M` `clean` (**`+0.2532`**, `49/58` days positive, `p_day = 0.0001`), and Dominica `S01` (**`+0.3959`**, `75/81` days positive, `p_day = 0.0001`). Note that `S01` `codaNUM2018` order is **not** strictly chronological: [T-1459](../failed/session-trend.md) showed that 2005–2010 `S01` rows are sorted by click count and largely grouped by caller, so `S01` measures catalogue-neighbour similarity rather than guaranteed time order. In the overlapping single-wearer focal DTAG dataset `S19A` sorted strictly by ascending `TsTo` (true time order), tempo persistence is **`+0.5176`** (`13/13` days positive, `28` cells, `1,048` codas, `p_day = 0.0004`). Removing a within-cell linear trend (`G1`) leaves strong local neighbour-to-neighbour tempo persistence intact across every dataset (`perm_det`: `S02 +0.1655`, `S782M +0.1702`, `S01 +0.3581`, `S19A +0.4794`, all `p <= 0.0004`), and the effect holds across `min_ICI > 50 ms` (`G2`), `even` (`G3`), and `uneven` (`G4`) codas. *(Correction 2026-12-25 after review: opening `DominicaCodas.csv` with `utf-8-sig` fixed a BOM bug that previously dropped `618` usable `S19A` wearer codas on Hebrew-month dates, updating `S19A` from `12` d / `22` cells / `523` codas / `+0.5573` to `13` d / `28` cells / `1,048` codas / `+0.5176`; the three-ocean verdict is unchanged.)*

## Observed results vs. guards

Note on ordering: only `S19A` is strictly chronological single-wearer (`TsTo`); `S01` (`codaNUM2018`), `S782M` (`file, codanum`), and `S02` (file order) are **catalogue neighbours** rather than guaranteed wall-clock time order (in `S01`, [T-1459](../failed/session-trend.md) showed 2005–2010 rows are sorted by click count and largely grouped by caller). `S19A` overlaps `S01` and is reported separately, never pooled into the 3-ocean decision.

| Spec | Dataset | Days | Cells | Codas | `r_mean` | `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (raw `r_1 + 1/n`)** | `S02` (Pacific) | 162 | 509 | 14,886 | `+0.2047` | `0.0001` | `147/162` | `[+0.1801, +0.2294]` |
| **`P1` (raw `r_1 + 1/n`)** | `S782M` (Med `clean`) | 58 | 138 | 2,936 | `+0.2532` | `0.0001` | `49/58` | `[+0.1892, +0.3180]` |
| **`P1` (raw `r_1 + 1/n`)** | `S01` (Dominica) | 81 | 164 | 6,914 | `+0.3959` | `0.0001` | `75/81` | `[+0.3384, +0.4550]` |
| **`P1` (overlap, `TsTo`)** | `S19A` (Dom. focal) | 13 | 28 | 1,048 | `+0.5176` | `0.0004` | `13/13` | `[+0.4186, +0.6158]` |
| **`G1` (detrended, `perm_det`)** | `S02` / `S782M` / `S01` / `S19A` | 162 / 58 / 81 / 13 | 509 / 138 / 164 / 28 | 14,886 / 2,936 / 6,914 / 1,048 | `+0.1655` / `+0.1702` / `+0.3581` / `+0.4794` | `0.0001` / `0.0001` / `0.0001` / `0.0004` | `141/162` / `44/58` / `74/81` / `13/13` | analytic `+0.1052` / `+0.1065` / `+0.3038` / `+0.4203` |
| **`G2` (`min > 50 ms`)** | `S02` / `S782M` / `S01` / `S19A` | 156 / 40 / 81 / 13 | 446 / 90 / 159 / 27 | 13,695 / 2,040 / 6,800 / 1,036 | `+0.2050` / `+0.3392` / `+0.3903` / `+0.5237` | `0.0001` / `0.0001` / `0.0001` / `0.0004` | `139/156` / `36/40` / `75/81` / `13/13` | see JSON |
| **`G3` (`even` only)** | `S02` / `S782M` / `S01` / `S19A` | 120 / 17 / 51 / 7 | 251 / 23 / 69 / 10 | 8,875 / 283 / 2,370 / 225 | `+0.2309` / `+0.1737` / `+0.3626` / `+0.4318` | `0.0001` / `0.0085` / `0.0001` / `0.0172` | `108/120` / `13/17` / `45/51` / `7/7` | see JSON |
| **`G4` (`uneven` only)** | `S02` / `S782M` / `S01` / `S19A` | 98 / 54 / 57 / 10 | 258 / 115 / 95 / 18 | 6,011 / 2,653 / 4,544 / 823 | `+0.1681` / `+0.2805` / `+0.4532` / `+0.6045` | `0.0001` / `0.0001` / `0.0001` / `0.0019` | `81/98` / `47/54` / `55/57` / `10/10` | see JSON |

## Strongest limitation & next decisive test

- **Strongest limitation:** `S02`, `S782M`, and `S01` use catalogue-neighbour order rather than verified wall-clock timestamps (in `S01`, [T-1459](../failed/session-trend.md) showed 2005–2010 rows are sorted by click count and largely grouped by caller) and pool multiple whales per group; however, the strictly chronological single-wearer `S19A` focal tags (`+0.5176` raw, `+0.4794` detrended, `13/13` days) confirm that strong tempo persistence is present within a single whale's own time-ordered stream.
- **Next decisive test:** Using timestamped multi-tag dialogues (`S19A` + `S06`), separate within-caller tempo inertia (`self -> self` lag-1 autocorrelation) from cross-caller tempo accommodation (`caller A -> caller B` given `B`'s own prior tempo) as a function of inter-coda gap `dt`.

## Reproduction

```bash
python experiments/cross-ocean-coda-tempo-lag1-autocorr/score.py --self-test
python experiments/cross-ocean-coda-tempo-lag1-autocorr/score.py --data-dir /path/to/coda_data --json-out t2984.json
python experiments/cross-ocean-coda-tempo-lag1-autocorr/check.py --data-dir /path/to/coda_data --score-json t2984.json
```
