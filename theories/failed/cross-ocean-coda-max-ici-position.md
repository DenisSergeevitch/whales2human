# T-4080 · Edge concentration of the longest interval in regular (even) codas across three oceans (`S02`, `S782M` `clean`, `S01`, plus overlapping `S19A`)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; cross-ocean coda structure; zero listener or social-call claim; reused recordings)
- **PR:** [#4080](https://github.com/DenisSergeevitch/whales2human/pull/4080)
- **Frozen plan:** [`experiments/cross-ocean-coda-max-ici-position/plan.md`](../../experiments/cross-ocean-coda-max-ici-position/plan.md) (committed in `61022b212` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/cross-ocean-coda-max-ici-position/score.py) · [`check.py`](../../experiments/cross-ocean-coda-max-ici-position/check.py) (pure Python stdlib, max diff `2.776e-17`)
- **Datasets:** Reused `S02` (`pacific_coda_data.csv`; credits Hersh et al. and Pacific field teams), `S782M` (`med.csv`, `codacontam == "clean"` only; credits Hersh et al. and Balearic/Hellenic teams), `S01` (`DominicaCodas.csv`, `utf-8-sig`; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project), and overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant).

## Plain-language summary

Within regular (`even`) sperm whale codas (`m >= 4` intervals, `max(mean_ICI)/min(mean_ICI) <= 1.5`) across three independent oceans (`S02` Pacific, `S782M` Mediterranean `clean`, `S01` Dominica, plus overlapping `S19A`), does the longest interval (`argmax ICI_k`) occur at an edge (`first` or `last` gap) more or less often than the uniform expectation `2/m`? Across the three independent oceans (`P1`), results are S02: +0.2137 (p=0.0001), S782M: +0.3750 (p=0.5000), S01: +0.1289 (p=0.0001) (overlapping `S19A`: `+0.1293`, `p = 0.0625`), yielding **`NOT_SUPPORTED`** under the frozen three-ocean `p_day < 0.01` rule across `P1`, `G1`, and `G2`.

## Observed results across oceans and guards

| Dataset | Spec | Days | Codas | `mean_stat` | `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | `P1` | 67 | 6,532 | `+0.2137` | `0.0001` | `50/67` | `[+0.1503, +0.2787]` |
| **`S02`** | `G1` | 67 | 6,539 | `+0.2129` | `0.0001` | `50/67` | `[+0.1492, +0.2796]` |
| **`S02`** | `G2` | 57 | 6,182 | `+0.1718` | `0.0001` | `42/57` | `[+0.1166, +0.2294]` |
| **`S782M`** | `P1` | 2 | 43 | `+0.3750` | `0.5000` | `2/2` | `[+0.2000, +0.5500]` |
| **`S782M`** | `G1` | 2 | 43 | `+0.3750` | `0.5000` | `2/2` | `[+0.2000, +0.5500]` |
| **`S782M`** | `G2` | 1 | 10 | `+0.2000` | `1.0000` | `1/1` | `[+0.2000, +0.2000]` |
| **`S01`** | `P1` | 47 | 2,050 | `+0.1289` | `0.0001` | `36/47` | `[+0.0729, +0.1817]` |
| **`S01`** | `G1` | 46 | 2,022 | `+0.1204` | `0.0001` | `35/46` | `[+0.0657, +0.1723]` |
| **`S01`** | `G2` | 25 | 1,331 | `+0.1648` | `0.0001` | `20/25` | `[+0.1055, +0.2205]` |
| `S19A` (overlapping `S01`) | `P1` | 7 | 196 | `+0.1293` | `0.0625` | `6/7` | `[+0.0219, +0.2535]` |
| `S19A` (overlapping `S01`) | `G1` | 7 | 196 | `+0.1293` | `0.0625` | `6/7` | `[+0.0218, +0.2462]` |
| `S19A` (overlapping `S01`) | `G2` | 5 | 117 | `+0.0143` | `0.8750` | `3/5` | `[-0.1899, +0.2084]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Edge concentration of the longest interval can reflect dialect-specific opening/closing contour rather than a universal motor constraint, and `S01`/`S02`/`S782M` pool multiple unlocalized callers per day.
- **Next decisive test:** Compare edge-vs-interior longest-interval rates separately by coda type and single localized caller across multiple oceans.



## Dominica (`S01`) Single-View Sensitivity (`tools/coda-pairs.csv`)

The frozen `S01` results above are **recording-row counts** (which retain both views of dual-tag calls listed in `tools/coda-pairs.csv`). Using sorted ISO dates, `10,000` sign-flip draws, and the exact original `S01` seeds from `score.py` (`P1`: `202612486`, `G1`: `202612496`, `G2`: `202612506`), re-evaluating `S01` after keeping one view per linked pair in `tools/coda-pairs.csv` (dropping the later-listed line before applying the cell threshold; note this drops line 7560 when its linked line 7501 has 4 clicks) yields:

| `S01` Spec | Frozen (recording rows) | Frozen Mean (`p`) | Single-View (`n` rows, days) | Single-View Mean (`p`, pos days) |
| --- | ---: | ---: | ---: | ---: |
| `P1` | 2050 | +0.1289 (0.00010) | 1950 (47 d) | +0.1289 (0.00010, 36/47) |
| `G1` | 2022 | +0.1204 (0.00010) | 1922 (46 d) | +0.1204 (0.00010, 35/46) |
| `G2` | 1331 | +0.1648 (0.00010) | 1231 (25 d) | +0.1647 (0.00010, 20/25) |


## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-max-ici-position/score.py --self-test
python3 -I experiments/cross-ocean-coda-max-ici-position/score.py --data-dir "$D" --json-out "$D/t4080.json"
python3 -I experiments/cross-ocean-coda-max-ici-position/check.py --data-dir "$D" --score-json "$D/t4080.json"
```
