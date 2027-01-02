# T-4083 · Interior interval-to-interval step drift in regular (even) codas across three oceans (`S02`, `S782M` `clean`, `S01`, plus overlapping `S19A`)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; cross-ocean coda structure; zero listener or social-call claim; reused recordings)
- **PR:** [#4083](https://github.com/DenisSergeevitch/whales2human/pull/4083)
- **Frozen plan:** [`experiments/cross-ocean-coda-interior-step-asymmetry/plan.md`](../../experiments/cross-ocean-coda-interior-step-asymmetry/plan.md) (committed in `58f6acb50` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/cross-ocean-coda-interior-step-asymmetry/score.py) · [`check.py`](../../experiments/cross-ocean-coda-interior-step-asymmetry/check.py) (pure Python stdlib, max diff `2.776e-17`)
- **Datasets:** Reused `S02` (`pacific_coda_data.csv`; credits Hersh et al. and Pacific field teams), `S782M` (`med.csv`, `codacontam == "clean"` only; credits Hersh et al. and Balearic/Hellenic teams), `S01` (`DominicaCodas.csv`, `utf-8-sig`; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project), and overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant).

## Plain-language summary

Excluding both opening (`ICI_1`) and closing (`ICI_m`) intervals in regular (`even`) codas (`m >= 4`, `max(mean_ICI)/min(mean_ICI) <= 1.5`) across three independent oceans (`S02`, `S782M` `clean`, `S01`, plus overlapping `S19A`), do interior intervals systematically lengthen or shorten (`mean_{k=2..m-2} ln(ICI_{k+1}/ICI_k)`)? Across the three independent oceans (`P1`), results are S02: -0.0055 (p=0.4754), S782M: +0.1039 (p=0.5000), S01: -0.1506 (p=0.0001) (overlapping `S19A`: `-0.1349`, `p = 0.0312`), yielding **`NOT_SUPPORTED`** under the frozen three-ocean `p_day < 0.01` rule across `P1`, `G1`, and `G2`.

## Observed results across oceans and guards

| Dataset | Spec | Days | Codas | `mean_stat` | `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | `P1` | 67 | 6,532 | `-0.0055` | `0.4754` | `29/67` | `[-0.0183, +0.0090]` |
| **`S02`** | `G1` | 67 | 6,539 | `-0.0059` | `0.4331` | `29/67` | `[-0.0191, +0.0091]` |
| **`S02`** | `G2` | 57 | 6,182 | `-0.0152` | `0.0009` | `24/57` | `[-0.0248, -0.0066]` |
| **`S782M`** | `P1` | 2 | 43 | `+0.1039` | `0.5000` | `2/2` | `[+0.0936, +0.1142]` |
| **`S782M`** | `G1` | 2 | 43 | `+0.1039` | `0.5000` | `2/2` | `[+0.0936, +0.1142]` |
| **`S782M`** | `G2` | 1 | 10 | `+0.1142` | `1.0000` | `1/1` | `[+0.1142, +0.1142]` |
| **`S01`** | `P1` | 47 | 2,050 | `-0.1506` | `0.0001` | `6/47` | `[-0.1771, -0.1233]` |
| **`S01`** | `G1` | 46 | 2,022 | `-0.1522` | `0.0001` | `6/46` | `[-0.1799, -0.1240]` |
| **`S01`** | `G2` | 25 | 1,331 | `-0.0792` | `0.0002` | `6/25` | `[-0.1098, -0.0508]` |
| `S19A` (overlapping `S01`) | `P1` | 7 | 196 | `-0.1349` | `0.0312` | `1/7` | `[-0.1999, -0.0706]` |
| `S19A` (overlapping `S01`) | `G1` | 7 | 196 | `-0.1349` | `0.0312` | `1/7` | `[-0.1999, -0.0706]` |
| `S19A` (overlapping `S01`) | `G2` | 5 | 117 | `-0.1068` | `0.1250` | `1/5` | `[-0.1568, -0.0421]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Requires `m >= 4` (`>= 5` clicks) so shorter codas are excluded, and `S01`/`S02`/`S782M` pool multiple unlocalized callers per day.
- **Next decisive test:** Test interior step drift within single localized callers on `>= 6`-click regular codas across multiple oceans.



## Dominica (`S01`) Single-View Sensitivity (`tools/coda-pairs.csv`)

The frozen `S01` results above are **recording-row counts** (which retain both views of dual-tag calls listed in `tools/coda-pairs.csv`). Using sorted ISO dates, `10,000` sign-flip draws, and the exact original `S01` seeds from `score.py` (`P1`: `202612489`, `G1`: `202612499`, `G2`: `202612509`), re-evaluating `S01` after keeping one view per linked pair in `tools/coda-pairs.csv` (dropping the later-listed line before applying the cell threshold; note this drops line 7560 when its linked line 7501 has 4 clicks) yields:

| `S01` Spec | Frozen (recording rows) | Frozen Mean (`p`) | Single-View (`n` rows, days) | Single-View Mean (`p`, pos days) |
| --- | ---: | ---: | ---: | ---: |
| `P1` | 2050 | -0.1506 (0.00010) | 1950 (47 d) | -0.1504 (0.00010, 6/47) |
| `G1` | 2022 | -0.1522 (0.00010) | 1922 (46 d) | -0.1521 (0.00010, 6/46) |
| `G2` | 1331 | -0.0792 (0.00020) | 1231 (25 d) | -0.0789 (0.00020, 6/25) |


## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-interior-step-asymmetry/score.py --self-test
python3 -I experiments/cross-ocean-coda-interior-step-asymmetry/score.py --data-dir "$D" --json-out "$D/t4083.json"
python3 -I experiments/cross-ocean-coda-interior-step-asymmetry/check.py --data-dir "$D" --score-json "$D/t4083.json"
```
