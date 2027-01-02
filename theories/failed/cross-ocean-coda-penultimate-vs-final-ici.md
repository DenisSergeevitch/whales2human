# T-4082 · Final single-step contrast ln(ICI_m / ICI_{m-1}) in regular (even) codas across three oceans (`S02`, `S782M` `clean`, `S01`, plus overlapping `S19A`)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; cross-ocean coda structure; zero listener or social-call claim; reused recordings)
- **PR:** [#4082](https://github.com/DenisSergeevitch/whales2human/pull/4082)
- **Frozen plan:** [`experiments/cross-ocean-coda-penultimate-vs-final-ici/plan.md`](../../experiments/cross-ocean-coda-penultimate-vs-final-ici/plan.md) (committed in `e21f50188` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/cross-ocean-coda-penultimate-vs-final-ici/score.py) · [`check.py`](../../experiments/cross-ocean-coda-penultimate-vs-final-ici/check.py) (pure Python stdlib, max diff `6.939e-18`)
- **Datasets:** Reused `S02` (`pacific_coda_data.csv`; credits Hersh et al. and Pacific field teams), `S782M` (`med.csv`, `codacontam == "clean"` only; credits Hersh et al. and Balearic/Hellenic teams), `S01` (`DominicaCodas.csv`, `utf-8-sig`; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project), and overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant).

## Plain-language summary

Within regular (`even`) sperm whale codas (`m >= 4`, `max(mean_ICI)/min(mean_ICI) <= 1.5`) across three independent oceans (`S02`, `S782M` `clean`, `S01`, plus overlapping `S19A`), does the final interval lengthen or shorten relative to the immediately preceding interval (`ln(ICI_m / ICI_{m-1})`)? Across the three independent oceans (`P1`), results are S02: +0.0389 (p=0.0008), S782M: +0.1352 (p=0.5000), S01: -0.0081 (p=0.3877) (overlapping `S19A`: `-0.0073`, `p = 0.8125`), yielding **`NOT_SUPPORTED`** under the frozen three-ocean `p_day < 0.01` rule across `P1`, `G1`, and `G2`.

## Observed results across oceans and guards

| Dataset | Spec | Days | Codas | `mean_stat` | `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | `P1` | 67 | 6,532 | `+0.0389` | `0.0008` | `49/67` | `[+0.0173, +0.0606]` |
| **`S02`** | `G1` | 67 | 6,539 | `+0.0402` | `0.0009` | `49/67` | `[+0.0189, +0.0627]` |
| **`S02`** | `G2` | 57 | 6,182 | `+0.0215` | `0.0031` | `41/57` | `[+0.0079, +0.0354]` |
| **`S782M`** | `P1` | 2 | 43 | `+0.1352` | `0.5000` | `2/2` | `[+0.0908, +0.1796]` |
| **`S782M`** | `G1` | 2 | 43 | `+0.1352` | `0.5000` | `2/2` | `[+0.0908, +0.1796]` |
| **`S782M`** | `G2` | 1 | 10 | `+0.0908` | `1.0000` | `1/1` | `[+0.0908, +0.0908]` |
| **`S01`** | `P1` | 47 | 2,050 | `-0.0081` | `0.3877` | `20/47` | `[-0.0261, +0.0099]` |
| **`S01`** | `G1` | 46 | 2,022 | `-0.0081` | `0.4034` | `20/46` | `[-0.0269, +0.0102]` |
| **`S01`** | `G2` | 25 | 1,331 | `+0.0339` | `0.0022` | `18/25` | `[+0.0151, +0.0533]` |
| `S19A` (overlapping `S01`) | `P1` | 7 | 196 | `-0.0073` | `0.8125` | `4/7` | `[-0.0633, +0.0485]` |
| `S19A` (overlapping `S01`) | `G1` | 7 | 196 | `-0.0073` | `0.8125` | `4/7` | `[-0.0652, +0.0452]` |
| `S19A` (overlapping `S01`) | `G2` | 5 | 117 | `+0.0179` | `0.6250` | `3/5` | `[-0.0357, +0.0715]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Final-step contours differ by regional dialect (`T-3513`), and `S01`/`S02`/`S782M` pool multiple unlocalized callers per day.
- **Next decisive test:** Compare single-caller final-step contours within matched coda types across dialects on new deployments.



## Dominica (`S01`) Single-View Sensitivity (`tools/coda-pairs.csv`)

The frozen `S01` results above are **recording-row counts** (which retain both views of dual-tag calls listed in `tools/coda-pairs.csv`). Using sorted ISO dates, `10,000` sign-flip draws, and the exact original `S01` seeds from `score.py` (`P1`: `202612488`, `G1`: `202612498`, `G2`: `202612508`), re-evaluating `S01` after keeping one view per linked pair in `tools/coda-pairs.csv` (dropping the later-listed line before applying the cell threshold; note this drops line 7560 when its linked line 7501 has 4 clicks) yields:

| `S01` Spec | Frozen (recording rows) | Frozen Mean (`p`) | Single-View (`n` rows, days) | Single-View Mean (`p`, pos days) |
| --- | ---: | ---: | ---: | ---: |
| `P1` | 2050 | -0.0081 (0.38766) | 1950 (47 d) | -0.0081 (0.38446, 20/47) |
| `G1` | 2022 | -0.0081 (0.40336) | 1922 (46 d) | -0.0081 (0.39876, 20/46) |
| `G2` | 1331 | +0.0339 (0.00220) | 1231 (25 d) | +0.0339 (0.00200, 18/25) |


## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-penultimate-vs-final-ici/score.py --self-test
python3 -I experiments/cross-ocean-coda-penultimate-vs-final-ici/score.py --data-dir "$D" --json-out "$D/t4082.json"
python3 -I experiments/cross-ocean-coda-penultimate-vs-final-ici/check.py --data-dir "$D" --score-json "$D/t4082.json"
```
