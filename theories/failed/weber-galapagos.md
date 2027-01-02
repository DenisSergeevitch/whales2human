# Fixed-ms vs Fixed-% Click-Timing Tolerance in 2023 Galapagos Sperm Whales (`S03`)

- **ID:** T-2841 · [#2841](https://github.com/DenisSergeevitch/whales2human/pull/2841) · **Owner:** @lebedevilya with Antigravity · **Date:** 2026-12-25
- **Pre-registered plan:** [experiments/weber-galapagos/plan.md](../../experiments/weber-galapagos/plan.md) (frozen in commit `952292928` before scoring).
- **Verdict:** **`MIXED_OR_TIE`** — On the 2023 Galapagos campaign catalogue ([S03](../../SOURCES.md#s03-galapagos-codas)), the comparison between fixed milliseconds (`M_ms`) and fixed percentage (`M_pct`) is **undecided** (neither evidence against fixed-ms nor a lean toward fixed-%): primary `ALL_4_10_CLUSTER` yields $\Delta\text{NLL} = -0.15305$ (`95%` date-bootstrap CI `[-0.53236, +0.09537]`, equal-date mean `-0.13424`, `9/21` dates favouring `M_ms`, $\beta_{\text{fit}} = +0.5738$, uneven `pos_beta` $= +0.3534$), while dropping a single date (`2023-05-02`, added after scoring) shifts the estimate to `+0.02543` (`95%` CI `[-0.18488, +0.17923]`, `11/20` dates favouring `M_ms`).

## Question & Context

[T-1427](../current/weber.md) found fixed-ms timing scatter (`~7–9 ms`) in Dominica (`S01`) and Pacific Regular (`REG`) even codas. [T-1843](weber-all-clans.md) reproduced fixed-ms in Pacific `REG` (`+0.06165`) but found a tie across the other 6 historical Pacific clans (`+0.00201`). [T-2124](../current/weber-mediterranean.md) found fixed-ms beat fixed-% in the Mediterranean (`S782M`, `+0.23553`) with an intermediate power-law exponent (`0.389` overall, `0.602` on 5–10 clicks).

Here we test the independent 2023 Galapagos campaign (`S03`, `codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6…`, `687` rows across `23` dates) using the identical leave-one-call-out rhythm-template and leave-one-date-out (LODO) Gaussian NLL protocol. Because `S03` has no `coda_type` column, the primary sample (`ALL_4_10_CLUSTER`) partitions each `(date, nclicks)` cell via order-invariant connected-component clustering on relative ICIs ($\max_k |r_{i,k} - r_{j,k}| \le 0.12$), while `ALL_4_10_UNCLUSTERED` reports the unclustered sensitivity.

## Results (generated directly from [`results.json`](../../experiments/weber-galapagos/results.json))

| Subset | Dates | Groups | Calls | Gaps | `NLL(M_ms)` | `NLL(M_pct)` | `NLL(M_fit)` | `Delta NLL (pct - ms)` [95% boot CI] | Equal-date `Delta NLL` (`>0`) | Median `beta_fit` | Median RMS / MAD | Uneven `pos_beta` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | --- | ---: |
| `ALL_4_10_CLUSTER` (primary) | 21 | 34 | 309 | 1,199 | 5.23426 | 5.08121 | 5.02717 | `-0.15305 [-0.53236, +0.09537]` | `-0.13424` (`9/21`) | `+0.5738` | `25.81 / 17.88 ms` | `+0.3534` |
| `NC_5_10_CLUSTER` (`T-1843` range) | 17 | 20 | 184 | 824 | 5.23725 | 5.06523 | 5.00128 | `-0.17202 [-0.59341, +0.12430]` | `-0.13492` (`8/17`) | `+0.5436` | `25.07 / 18.18 ms` | `+0.1131` |
| `NC_4_CLUSTER` (4-click only) | 14 | 14 | 125 | 375 | 5.26383 | 5.09578 | 5.10555 | `-0.16805 [-0.47454, +0.09893]` | `-0.20569` (`4/14`) | `+0.7548` | `27.16 / 16.71 ms` | `+0.8341` |
| `ALL_4_10_UNCLUSTERED` (no clustering) | 21 | 41 | 383 | 1,516 | 5.66303 | 5.71782 | 5.56819 | `+0.05479 [-0.08124, +0.20449]` | `+0.09674` (`13/21`) | `+0.4522` | `51.51 / 27.74 ms` | `+0.2982` |
| `EVEN_CLUSTER` (`ratio < 1.3`) | < 5 | — | — | — | — | — | — | — | — | — | — | — |
| `UNEVEN_CLUSTER` (`ratio >= 1.3`) | 21 | 30 | 279 | 1,109 | 5.26433 | 5.05649 | 5.01968 | `-0.20784 [-0.60459, +0.05354]` | `-0.18677` (`8/21`) | `+0.6170` | `26.67 / 18.18 ms` | `+0.3534` |

## Post-hoc Sensitivities (added after scoring)

### Clustering Threshold Sensitivity (`4–10` clicks, added after scoring)

| Threshold (`tol`) | Dates | Groups | Calls | Gaps | `NLL(M_ms)` | `NLL(M_pct)` | `NLL(M_fit)` | `Delta NLL (pct - ms)` [95% boot CI] | Equal-date `Delta NLL` (`>0`) | Median `beta_fit` | Median RMS / MAD | Uneven `pos_beta` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | --- | ---: |
| `tol = 0.06` | 19 | 28 | 248 | 948 | 4.52276 | 4.76742 | 4.52751 | `+0.24466 [+0.08418, +0.44527]` | `+0.24837` (`13/19`) | `+0.1537` | `18.60 / 13.20 ms` | `+0.3510` |
| `tol = 0.08` | 21 | 33 | 292 | 1,138 | 4.91430 | 4.94042 | 4.79399 | `+0.02612 [-0.26262, +0.21486]` | `-0.03875` (`11/21`) | `+0.4453` | `24.29 / 17.43 ms` | `+0.3903` |
| `tol = 0.10` | 21 | 34 | 302 | 1,177 | 5.16770 | 5.04196 | 4.97015 | `-0.12575 [-0.51058, +0.12893]` | `-0.11598` (`9/21`) | `+0.5397` | `24.56 / 17.88 ms` | `+0.4269` |
| `tol = 0.12` (pre-registered primary) | 21 | 34 | 309 | 1,199 | 5.23426 | 5.08121 | 5.02717 | `-0.15305 [-0.53236, +0.09537]` | `-0.13424` (`9/21`) | `+0.5738` | `25.81 / 17.88 ms` | `+0.3534` |
| `tol = 0.15` | 21 | 35 | 330 | 1,282 | 5.37299 | 5.39867 | 5.26819 | `+0.02568 [-0.17224, +0.23014]` | `+0.06232` (`12/21`) | `+0.4605` | `38.84 / 19.79 ms` | `+0.2842` |

- **Drop `2023-05-02` on `ALL_4_10_CLUSTER` (added after scoring):** removing the single date `2023-05-02` leaves `20` dates (`32` groups, `288` calls, `1,108` gaps) and shifts $\Delta\text{NLL}$ from `-0.15305` (`[-0.53236, +0.09537]`) to `+0.02543` (`95%` CI `[-0.18488, +0.17923]`, equal-date `-0.02826`, `11/20` dates favouring `M_ms`, $\beta_{\text{fit}} = +0.4539$).
- **`M_fit` vs `M_pct` on `ALL_4_10_CLUSTER` (added after scoring):** $\text{NLL}(M_{\text{fit}}) - \text{NLL}(M_{\text{pct}}) = -0.05404$ (`95%` date-bootstrap CI `[-0.17504, +0.11491]`, equal-date `-0.08642`, `16/21` dates favouring `M_fit`), which crosses zero and is unsettled.

## Limits & Interpretation

- **Row hygiene (`ALL_4_10_CLUSTER`):** `687` total rows → `529` eligible calls (`150` outside `4–10` clicks, `6` short/bad `< 15 ms` gap, `2` within-`(date, nclicks)` `<= 2 ms` duplicates) → `309` calls in `34` rhythm clusters of `>= 5` calls (`220` calls in smaller clusters). Without rhythm clustering (`ALL_4_10_UNCLUSTERED`), `383` calls fall into `41` `(date, nclicks)` groups.
- **Undecided tie — sign depends on clustering threshold and a single date:** Across the post-hoc clustering thresholds (`tol = 0.06..0.15`, added after scoring), the sign of $\Delta\text{NLL}$ depends on the chosen threshold: `+0.24466` (`[+0.08418, +0.44527]`) at `0.06`, `+0.02612` at `0.08`, `-0.12575` at `0.10`, `-0.15305` at `0.12`, and `+0.02568` at `0.15` (unclustered: `+0.05479`, `[-0.08124, +0.20449]`). Dropping `2023-05-02` alone also flips the `tol = 0.12` estimate to `+0.02543` (`[-0.18488, +0.17923]`). This `MIXED_OR_TIE` result is therefore **undecided** — it is neither evidence against fixed milliseconds nor a lean toward fixed percentage.
- **`M_fit` vs `M_pct` is unsettled:** In `NC_4_CLUSTER`, `M_pct` (`5.09578`) beats `M_fit` (`5.10555`). In `ALL_4_10_CLUSTER`, `M_fit` (`5.02717`) is slightly lower than `M_pct` (`5.08121`), but the difference (`-0.05404`, `95%` date-bootstrap CI `[-0.17504, +0.11491]`, added after scoring) spans zero and is unsettled.
- **Even-coda sample too small:** `EVEN_CLUSTER` (`ratio < 1.3`) had fewer than 5 qualifying dates in `S03`, so even vs uneven cannot be contrasted within `S03` alone.
- **As-marked catalogue scatter only:** Cannot separate biological timing variance from click-marking error without sub-millisecond audio re-marking.
- **Next step:** Separate biological timing jitter from annotation error on raw Galapagos or multi-sensor audio, or re-run if validated coda-type labels are published for `S03`.

## Reproduce

Python 3.11+, standard library only. Obtain `codasp.galapagos.20260423.csv` ([S03](../../SOURCES.md#s03-galapagos-codas)) separately.

```sh
python3 -I experiments/weber-galapagos/score.py \
  --s03 "$D/S03/codasp.galapagos.20260423.csv" \
  --out experiments/weber-galapagos/results.json

python3 -I experiments/weber-galapagos/check.py \
  --s03 "$D/S03/codasp.galapagos.20260423.csv"
```
