# T-3627 · Coda click count (`m`) vs. relative duration variability (`SD(ln Duration)`) across oceans (`S02`, `S782M`, `S01`)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; zero listener claim; reused recordings; all three oceans point positive — opposite to `1/sqrt(m)` independent-interval averaging — but none reaches the frozen `p_day < 0.01` gate in `P1`)
- **PR:** [#3627](https://github.com/DenisSergeevitch/whales2human/pull/3627)
- **Frozen plan:** [`experiments/cross-ocean-coda-click-count-vs-tempo-cv/plan.md`](../../experiments/cross-ocean-coda-click-count-vs-tempo-cv/plan.md) (committed in `60537cab6` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/cross-ocean-coda-click-count-vs-tempo-cv/score.py) · [`check.py`](../../experiments/cross-ocean-coda-click-count-vs-tempo-cv/check.py) (pure Python stdlib, max diff `3.123e-17`)
- **Datasets:** Reused recordings across three independent oceans (`S02` Pacific `pacific_coda_data.csv`, `S782M` Mediterranean `med.csv` `clean`, `S01` Dominica `DominicaCodas.csv` opened with `utf-8-sig`) plus overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`); all SHA-256 verified at runtime.

## Plain-language summary

Within the same recording day (`>= 3` qualifying `(date, group, coda_type, m)` cells with `n >= 15` codas and `>= 2` distinct `m` values), do longer codas (more click intervals `m = nClicks - 1`) have **lower** relative duration variability `SD(ln(Duration))` (as expected if click intervals varied independently with `1/sqrt(m)` averaging) or **higher** variability (as expected if longer codas undergo stronger tempo modulation or accumulating drift)? Under `P1` (`Spearman rho(m, SD(ln Dur))`), all three independent oceans point **positive** (`S02` `41` d: `+0.2123`, `p = 0.0243`; `S782M` `8` d: `+0.6009`, `7/8` pos, `p = 0.0156`; `S01` `9` d: `+0.2507`, `6/9` pos, `p = 0.1875`; overlapping `S19A`: `1` d, `+0.8660`), and `G1` (`IQR`) and `G2` (`min > 50 ms`) preserve the positive sign in all three oceans (reaching `p < 0.006` in `S02` `G2` and `G3` `even` `+0.5064`, `15/17` d, `p = 0.0012`). However, because none of the three oceans passes `p_day < 0.01` under `P1` (with `S782M` and `S01` underpowered at `8` and `9` qualifying days), the frozen gate yields **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Dataset | Days | Cells | Codas | `mean_stat` | `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (Spearman `rho(m, SD)`)** | `S02` (Pacific) | 41 | 178 | 7,999 | `+0.2123` | `0.0243` | `26/41` | `[+0.0345, +0.3901]` |
| **`P1` (Spearman `rho(m, SD)`)** | `S782M` (Med `clean`) | 8 | 34 | 946 | `+0.6009` | `0.0156` | `7/8` | `[+0.3981, +0.7547]` |
| **`P1` (Spearman `rho(m, SD)`)** | `S01` (Dominica) | 9 | 39 | 2,581 | `+0.2507` | `0.1875` | `6/9` | `[-0.1048, +0.5460]` |
| `P1` (overlap) | `S19A` (Dom. focal) | 1 | 3 | 343 | `+0.8660` | `1.0000` | `1/1` | `[+0.8660, +0.8660]` |
| **`G1` (`IQR` dispersion)** | `S02` / `S782M` / `S01` | 41 / 8 / 9 | 178 / 34 / 39 | 7,999 / 946 / 2,581 | `+0.1543` / `+0.7157` / `+0.1896` | `0.1009` / `0.0156` / `0.3438` | `25/41` / `7/8` / `5/9` | see JSON |
| **`G2` (`min > 50 ms`)** | `S02` / `S782M` / `S01` | 35 / 5 / 9 | 148 / 22 / 38 | 7,261 / 641 / 2,526 | `+0.2993` / `+0.7336` / `+0.2006` | `0.0058` / `0.0625` / `0.2813` | `25/35` / `5/5` / `6/9` | see JSON |
| **`G3` (`even` cells)** | `S02` / `S782M` / `S01` | 17 / 0 / 2 | 66 / 0 / 6 | 4,130 / 0 / 586 | `+0.5064` / `null` / `-0.1830` | `0.0012` / `null` / `1.0000` | `15/17` / `0/0` / `1/2` | see JSON |
| **`G4` (OLS `SD ~ ln(m)`)** | `S02` / `S782M` / `S01` | 41 / 8 / 9 | 178 / 34 / 39 | 7,999 / 946 / 2,581 | `+0.0635` / `+0.1584` / `-0.0137` | `0.0371` / `0.0391` / `0.9883` | `28/41` / `7/8` / `7/9` | see JSON |

## Strongest limitation & next decisive test

- **Strongest limitation:** Requiring `>= 3` cells of `>= 15` codas on the same recording day leaves only `8` qualifying days in `S782M` (where the minimum possible exact two-sided `p` is `2/256 = 0.0078`) and `9` days in `S01`, underpowering the cross-ocean `p < 0.01` gate; furthermore, group-level catalogues mix multiple individuals within a cell.
- **Next decisive test:** Test whether longer codas carry higher relative duration variability (`SD(ln Duration)` increasing with `m`) within **individual whales** on a larger multi-clan single-wearer tag dataset (`>= 20` days per ocean) while controlling for total coda duration.

## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-click-count-vs-tempo-cv/score.py --self-test
python3 -I experiments/cross-ocean-coda-click-count-vs-tempo-cv/score.py --data-dir "$D" --json-out "$D/t3627.json"
python3 -I experiments/cross-ocean-coda-click-count-vs-tempo-cv/check.py --data-dir "$D" --score-json "$D/t3627.json"
```
