# T-4084 · Tail heaviness (Moors octile excess kurtosis) of coda log-duration across three oceans (`S02`, `S782M` `clean`, `S01`, plus overlapping `S19A`)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; cross-ocean coda structure; zero listener or social-call claim; reused recordings)
- **PR:** [#4084](https://github.com/DenisSergeevitch/whales2human/pull/4084)
- **Frozen plan:** [`experiments/cross-ocean-coda-duration-kurtosis/plan.md`](../../experiments/cross-ocean-coda-duration-kurtosis/plan.md) (committed in `c05ee6855` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/cross-ocean-coda-duration-kurtosis/score.py) · [`check.py`](../../experiments/cross-ocean-coda-duration-kurtosis/check.py) (pure Python stdlib, max diff `4.163e-17`)
- **Datasets:** Reused `S02` (`pacific_coda_data.csv`; credits Hersh et al. and Pacific field teams), `S782M` (`med.csv`, `codacontam == "clean"` only; credits Hersh et al. and Balearic/Hellenic teams), `S01` (`DominicaCodas.csv`, `utf-8-sig`; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project), and overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant).

## Plain-language summary

Within `(date, group, coda_type, m)` cells (`n >= 20`, `m >= 2`) across three independent oceans (`S02`, `S782M` `clean`, `S01`, plus overlapping `S19A`), are coda log-duration (`ln(Duration)`) distributions systematically heavier-tailed or lighter-tailed than Gaussian (`Moors octile kurtosis - 1.2331`)? Across the three independent oceans (`P1`), results are S02: +0.1278 (p=0.0111), S782M: +0.1258 (p=0.1634), S01: +0.2175 (p=0.0052) (overlapping `S19A`: `+0.0966`, `p = 0.7969`), yielding **`NOT_SUPPORTED`** under the frozen three-ocean `p_day < 0.01` rule across `P1`, `G1`, and `G2`.

## Observed results across oceans and guards

| Dataset | Spec | Days | Codas | `mean_stat` | `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | `P1` | 102 | 10,825 | `+0.1278` | `0.0111` | `55/102` | `[+0.0346, +0.2331]` |
| **`S02`** | `G1` | 95 | 10,240 | `+0.1144` | `0.0282` | `48/95` | `[+0.0165, +0.2225]` |
| **`S02`** | `G2` | 69 | 8,769 | `+0.0578` | `0.2476` | `35/69` | `[-0.0358, +0.1578]` |
| **`S782M`** | `P1` | 32 | 1,795 | `+0.1258` | `0.1634` | `15/32` | `[-0.0324, +0.3025]` |
| **`S782M`** | `G1` | 22 | 1,334 | `+0.0926` | `0.3462` | `11/22` | `[-0.0866, +0.2780]` |
| **`S782M`** | `G2` | 13 | 981 | `+0.0316` | `0.6199` | `7/13` | `[-0.0905, +0.1507]` |
| **`S01`** | `P1` | 50 | 5,904 | `+0.2175` | `0.0052` | `31/50` | `[+0.0810, +0.3658]` |
| **`S01`** | `G1` | 50 | 5,811 | `+0.2303` | `0.0030` | `31/50` | `[+0.0882, +0.3905]` |
| **`S01`** | `G2` | 39 | 5,204 | `+0.1078` | `0.1757` | `20/39` | `[-0.0357, +0.2602]` |
| `S19A` (overlapping `S01`) | `P1` | 7 | 844 | `+0.0966` | `0.7969` | `3/7` | `[-0.4322, +0.7200]` |
| `S19A` (overlapping `S01`) | `G1` | 7 | 844 | `+0.0966` | `0.7969` | `3/7` | `[-0.4505, +0.7031]` |
| `S19A` (overlapping `S01`) | `G2` | 7 | 722 | `+0.2014` | `0.5625` | `3/7` | `[-0.3801, +0.8633]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Pooling multiple unlocalized callers or distinct behavioral contexts within a day can inflate tail heaviness relative to a single caller's stationary distribution.
- **Next decisive test:** Measure Moors octile excess kurtosis of `ln(Duration)` strictly within single localized callers and single bouts on unseen deployments.



## Dominica (`S01`) Single-View Sensitivity (`tools/coda-pairs.csv`)

The frozen `S01` results above are **recording-row counts** (which retain both views of dual-tag calls listed in `tools/coda-pairs.csv`). Using sorted ISO dates, `10,000` sign-flip draws, and the exact original `S01` seeds from `score.py` (`P1`: `202612490`, `G1`: `202612500`, `G2`: `202612510`), re-evaluating `S01` after keeping one view per linked pair in `tools/coda-pairs.csv` (dropping the later-listed line before applying the cell threshold; note this drops line 7560 when its linked line 7501 has 4 clicks) yields:

| `S01` Spec | Frozen (recording rows) | Frozen Mean (`p`) | Single-View (`n` rows, days) | Single-View Mean (`p`, pos days) |
| --- | ---: | ---: | ---: | ---: |
| `P1` | 5904 | +0.2175 (0.00520) | 5497 (50 d) | +0.2115 (0.00580, 30/50) |
| `G1` | 5811 | +0.2303 (0.00300) | 5404 (50 d) | +0.2243 (0.00350, 30/50) |
| `G2` | 5204 | +0.1078 (0.17568) | 4848 (39 d) | +0.1043 (0.18848, 21/39) |


**Interval-sum duration note:** `evaluate_table` computes log-duration from the sum of recorded intervals `sum(ic)` rather than the separate Mediterranean `duration` column (using the `med.csv` `duration` column yields `+0.1255` with `16` positive days vs. `+0.1258` with `15` positive days; same negative cross-ocean verdict).

## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-duration-kurtosis/score.py --self-test
python3 -I experiments/cross-ocean-coda-duration-kurtosis/score.py --data-dir "$D" --json-out "$D/t4084.json"
python3 -I experiments/cross-ocean-coda-duration-kurtosis/check.py --data-dir "$D" --score-json "$D/t4084.json"
```
