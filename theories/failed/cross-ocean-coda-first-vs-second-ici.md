# T-4081 · Opening interval contrast ln(ICI_1 / ICI_2) in regular (even) codas across three oceans (`S02`, `S782M` `clean`, `S01`, plus overlapping `S19A`)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; cross-ocean coda structure; zero listener or social-call claim; reused recordings)
- **PR:** [#4081](https://github.com/DenisSergeevitch/whales2human/pull/4081)
- **Frozen plan:** [`experiments/cross-ocean-coda-first-vs-second-ici/plan.md`](../../experiments/cross-ocean-coda-first-vs-second-ici/plan.md) (committed in `2d58e04a9` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/cross-ocean-coda-first-vs-second-ici/score.py) · [`check.py`](../../experiments/cross-ocean-coda-first-vs-second-ici/check.py) (pure Python stdlib, max diff `5.204e-18`)
- **Datasets:** Reused `S02` (`pacific_coda_data.csv`; credits Hersh et al. and Pacific field teams), `S782M` (`med.csv`, `codacontam == "clean"` only; credits Hersh et al. and Balearic/Hellenic teams), `S01` (`DominicaCodas.csv`, `utf-8-sig`; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project), and overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant).

## Plain-language summary

Within regular (`even`) sperm whale codas (`m >= 3`, `max(mean_ICI)/min(mean_ICI) <= 1.5`) across three independent oceans (`S02`, `S782M` `clean`, `S01`, plus overlapping `S19A`), is the first interval systematically longer or shorter than the second (`ln(ICI_1 / ICI_2)`)? Across the three independent oceans (`P1`), results are S02: -0.0071 (p=0.5655), S782M: +0.0484 (p=0.0005), S01: +0.0098 (p=0.3881) (overlapping `S19A`: `+0.0011`, `p = 0.9531`), yielding **`NOT_SUPPORTED`** under the frozen three-ocean `p_day < 0.01` rule across `P1`, `G1`, and `G2`.

## Observed results across oceans and guards

| Dataset | Spec | Days | Codas | `mean_stat` | `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | `P1` | 88 | 7,286 | `-0.0071` | `0.5655` | `37/88` | `[-0.0321, +0.0167]` |
| **`S02`** | `G1` | 88 | 7,292 | `-0.0087` | `0.4877` | `36/88` | `[-0.0330, +0.0156]` |
| **`S02`** | `G2` | 71 | 6,568 | `-0.0026` | `0.7332` | `29/71` | `[-0.0180, +0.0119]` |
| **`S782M`** | `P1` | 12 | 217 | `+0.0484` | `0.0005` | `12/12` | `[+0.0333, +0.0644]` |
| **`S782M`** | `G1` | 12 | 217 | `+0.0484` | `0.0005` | `12/12` | `[+0.0330, +0.0648]` |
| **`S782M`** | `G2` | 3 | 32 | `+0.0089` | `0.2500` | `3/3` | `[+0.0016, +0.0133]` |
| **`S01`** | `P1` | 51 | 2,370 | `+0.0098` | `0.3881` | `27/51` | `[-0.0119, +0.0315]` |
| **`S01`** | `G1` | 50 | 2,358 | `+0.0066` | `0.5438` | `26/50` | `[-0.0140, +0.0269]` |
| **`S01`** | `G2` | 29 | 1,651 | `-0.0101` | `0.4550` | `12/29` | `[-0.0349, +0.0155]` |
| `S19A` (overlapping `S01`) | `P1` | 7 | 225 | `+0.0011` | `0.9531` | `4/7` | `[-0.0421, +0.0348]` |
| `S19A` (overlapping `S01`) | `G1` | 7 | 225 | `+0.0011` | `0.9531` | `4/7` | `[-0.0398, +0.0349]` |
| `S19A` (overlapping `S01`) | `G2` | 5 | 146 | `-0.0402` | `0.2500` | `1/5` | `[-0.0851, +0.0014]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Opening-step asymmetry varies across regional dialects and coda types (`m >= 3`), and `S01`/`S02`/`S782M` pool multiple unlocalized callers per day.
- **Next decisive test:** Compare `ln(ICI_1 / ICI_2)` across single localized callers within shared coda types in multiple oceans.



## Dominica (`S01`) Single-View Sensitivity (`tools/coda-pairs.csv`)

The frozen `S01` results above are **recording-row counts** (which retain both views of dual-tag calls listed in `tools/coda-pairs.csv` and 57 `5-NOISE` rows). Using sorted ISO dates, `10,000` sign-flip draws, and the exact original `S01` seeds from `score.py` (`P1`: `202612487`, `G1`: `202612497`, `G2`: `202612507`), re-evaluating `S01` after keeping one view per linked pair in `tools/coda-pairs.csv` and excluding `5-NOISE` rows yields:

| `S01` Spec | Frozen (recording rows) | Frozen Mean (`p`) | Single-View (`n` rows, days) | Single-View Mean (`p`, pos days) |
| --- | ---: | ---: | ---: | ---: |
| `P1` | 2370 | +0.0098 (0.38806) | 2213 (51 d) | +0.0096 (0.40036, 26/51) |
| `G1` | 2358 | +0.0066 (0.54385) | 2204 (50 d) | +0.0056 (0.60334, 25/50) |
| `G2` | 1651 | -0.0101 (0.45495) | 1520 (29 d) | -0.0090 (0.50435, 12/29) |


## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-first-vs-second-ici/score.py --self-test
python3 -I experiments/cross-ocean-coda-first-vs-second-ici/score.py --data-dir "$D" --json-out "$D/t4081.json"
python3 -I experiments/cross-ocean-coda-first-vs-second-ici/check.py --data-dir "$D" --score-json "$D/t4081.json"
```
