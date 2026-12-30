# T-4186 · Final vs. opening interval ratio ln(ICI4 / ICI1) in Pacific 5-click codas (S02) (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S02`)
- **PR:** [#4186](https://github.com/DenisSergeevitch/whales2human/pull/4186)
- **Frozen plan:** [`experiments/s02-5click-last-vs-first-ici-ratio/plan.md`](../../experiments/s02-5click-last-vs-first-ici-ratio/plan.md) (committed in `df9ffa0a6` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s02-5click-last-vs-first-ici-ratio/score.py) · [`check.py`](../../experiments/s02-5click-last-vs-first-ici-ratio/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, 24,237 codas; Hersh et al. 2022, *PNAS*). Earlier looks: W01, W04, T-2631, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Within 5-click codas (`nclicks == 5`, 4 positive ICIs) in reused `S02`, does `ln(ICI4 / ICI1)` differ systematically from zero across dates, geographic locations (`loc`), `REG` clan, and `SH` clan? Across `147` qualifying units (`6760` items), `P1` is **`0.5007`** (`112/147` positive, `p = 0.0001`, 95% CI `[0.4046, 0.6053]`). Guards: `G1` `0.4154` (`U=75`, `p=0.0001`), `G2` `0.5771` (`U=19`, `p=0.0001`), `G3` `0.0039` (`U=48`, `p=0.6399`), `G4` `0.4653` (`U=29`, `p=0.0004`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All named-clan codas (`clan_name in {REG, SH, FP, PALI, PO, RI, SI}`), by `date` (`>= 6` codas/date).) | 147 | 6760 | `0.5007` | `0.0001` | `112/147` | `[0.4046, 0.6053]` |
| **`G1`** (High-sample dates (`>= 20` codas/date).) | 75 | 5927 | `0.4154` | `0.0001` | `54/75` | `[0.2967, 0.5424]` |
| **`G2`** (Geographic clustering by `loc` (mean of per-date stats per `loc`).) | 19 | 6760 | `0.5771` | `0.0001` | `18/19` | `[0.3959, 0.7739]` |
| **`G3`** (Restricted to `REG` vocal clan only, by `date` (`>= 6` codas/date).) | 48 | 4376 | `0.0039` | `0.6399` | `22/48` | `[-0.0116, 0.0199]` |
| **`G4`** (Restricted to `SH` vocal clan only, by `date` (`>= 6` codas/date).) | 29 | 536 | `0.4653` | `0.0004` | `23/29` | `[0.2532, 0.7077]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Clan-specific asymmetric 5-click types (`4+1` in `SH` vs. `5R` in `REG`) producing clan-divergent rather than universal direction.
- **Next decisive test:** Compare `ln(ICI4 / ICI1)` across independent Pacific clans on new deployments.



**Data-cleaning & `G2` location-date grouping:** Both `score.py` and `check.py` read all recorded intervals (`ICI1`–`ICI30`), verify `nclicks == len(icis) + 1`, exclude incomplete year-only dates (e.g., `1992`), and compute `(loc, date)` scores separately before averaging across dates within each location in `G2` (avoiding pooling `CHL_N` and `MRQ` on `2000-08-24`).

## Reproduction

```bash
python3 -I experiments/s02-5click-last-vs-first-ici-ratio/score.py --self-test
python3 -I experiments/s02-5click-last-vs-first-ici-ratio/score.py --data-dir "$D" --json-out "$D/t4186.json"
python3 -I experiments/s02-5click-last-vs-first-ici-ratio/check.py --data-dir "$D" --score-json "$D/t4186.json"
```
