# T-4184 · Edge vs. interior interval ratio in Pacific 5-click codas across REG and SH clans (S02) (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S02`)
- **PR:** [#4184](https://github.com/DenisSergeevitch/whales2human/pull/4184)
- **Frozen plan:** [`experiments/s02-5click-edge-vs-interior-ratio/plan.md`](../../experiments/s02-5click-edge-vs-interior-ratio/plan.md) (committed in `bddc1b267` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s02-5click-edge-vs-interior-ratio/score.py) · [`check.py`](../../experiments/s02-5click-edge-vs-interior-ratio/check.py) (`CHECK_PASS max_diff=8.674e-19`)
- **Dataset & earlier looks:** Reused `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, 24,237 codas; Hersh et al. 2022, *PNAS*). Earlier looks: W01, W04, T-2631, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Following up `T-4130`, within 5-click codas (`nclicks == 5`, 4 positive ICIs) in reused `S02`, does `ln((ICI1 + ICI4) / (ICI2 + ICI3))` differ systematically from zero across dates, geographic locations (`loc`), and independently within both the `REG` and `SH` vocal clans? Across `147` qualifying units (`6760` items), `P1` is **`0.1813`** (`103/147` positive, `p = 0.0001`, 95% CI `[0.1398, 0.2235]`). Guards: `G1` `0.1582` (`U=75`, `p=0.0001`), `G2` `0.2474` (`U=19`, `p=0.0001`), `G3` `-0.0029` (`U=48`, `p=0.7674`), `G4` `0.1923` (`U=29`, `p=0.0001`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All named-clan codas (`clan_name in {REG, SH, FP, PALI, PO, RI, SI}`), by `date` (`>= 6` codas/date).) | 147 | 6760 | `0.1813` | `0.0001` | `103/147` | `[0.1398, 0.2235]` |
| **`G1`** (High-sample dates (`>= 20` codas/date).) | 75 | 5927 | `0.1582` | `0.0001` | `48/75` | `[0.1037, 0.2157]` |
| **`G2`** (Geographic clustering by `loc` (mean of per-date stats per `loc`).) | 19 | 6760 | `0.2474` | `0.0001` | `17/19` | `[0.1615, 0.3482]` |
| **`G3`** (Restricted to `REG` vocal clan only, by `date` (`>= 6` codas/date).) | 48 | 4376 | `-0.0029` | `0.7674` | `20/48` | `[-0.0159, 0.0140]` |
| **`G4`** (Restricted to `SH` vocal clan only, by `date` (`>= 6` codas/date).) | 29 | 536 | `0.1923` | `0.0001` | `24/29` | `[0.1257, 0.2614]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Asymmetric 5-click coda types (`4+1`, `1+4`) dominating specific dates or clans.
- **Next decisive test:** Test edge-vs-interior ratio strictly within regular-rhythm 5-click codas on independent Pacific encounters.



**Data-cleaning & `G2` location-date grouping:** Both `score.py` and `check.py` read all recorded intervals (`ICI1`–`ICI30`), verify `nclicks == len(icis) + 1`, exclude incomplete year-only dates (e.g., `1992`), and compute `(loc, date)` scores separately before averaging across dates within each location in `G2` (avoiding pooling `CHL_N` and `MRQ` on `2000-08-24`).

## Reproduction

```bash
python3 -I experiments/s02-5click-edge-vs-interior-ratio/score.py --self-test
python3 -I experiments/s02-5click-edge-vs-interior-ratio/score.py --data-dir "$D" --json-out "$D/t4184.json"
python3 -I experiments/s02-5click-edge-vs-interior-ratio/check.py --data-dir "$D" --score-json "$D/t4184.json"
```
