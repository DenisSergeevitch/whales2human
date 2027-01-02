# T-4107 · Within-date per-coda vowel mismatch fraction (mismatchpct) vs. click count in S03 (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S03`)
- **PR:** [#4107](https://github.com/DenisSergeevitch/whales2human/pull/4107)
- **Frozen plan:** [`experiments/s03-mismatch-rate-vs-click-count/plan.md`](../../experiments/s03-mismatch-rate-vs-click-count/plan.md) (committed in `fd211cbb5` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s03-mismatch-rate-vs-click-count/score.py) · [`check.py`](../../experiments/s03-mismatch-rate-vs-click-count/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S03` (`s03_galapagos_2023.csv` / `codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, 687 codas across 23 dates; Gašper Beguš, OSF `xbaur`; no separate dataset license was apparent in the project metadata; local analysis only). Earlier looks on `S03`: T-201, T-229, T-560, T-2462, T-2466, T-2489, T-2631.

## Plain-language summary

Within each 2023 Galápagos recording date in reused `S03`, does coda click count (`nClicks`) predict the automated per-click vowel mismatch fraction (`mismatchpct`)? Across `23` qualifying recording dates (`685` codas), `P1` is **`0.1436`** (`17/23` positive dates, `p = 0.0052`, 95% CI `[0.0519, 0.2273]`). Guards: `G1` `0.0881` (`U=23`, `p=0.1141`), `G2` `0.0469` (`U=22`, `p=0.2992`), `G3` `0.1212` (`U=22`, `p=0.0501`), `G4` `NA` (`U=0`, `p=NA`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with finite `mismatchpct` and `nClicks >= 3` (`>= 6` codas/date).) | 23 | 685 | `0.1436` | `0.0052` | `17/23` | `[0.0519, 0.2273]` |
| **`G1`** (Restricted to `nClicks >= 4` (`>= 6` codas/date).) | 23 | 563 | `0.0881` | `0.1141` | `18/23` | `[-0.0143, 0.1909]` |
| **`G2`** (Restricted to `4 <= nClicks <= 8` (`>= 6` codas/date).) | 22 | 501 | `0.0469` | `0.2992` | `15/22` | `[-0.0396, 0.1232]` |
| **`G3`** (Restricted to `codadur >= 0.4` s (`>= 6` codas/date).) | 22 | 551 | `0.1212` | `0.0501` | `16/22` | `[0.0080, 0.2328]` |
| **`G4`** (Restricted to `autovbycoda in {'a', 'i'}` (excluding `'?'`) (`>= 6` codas/date).) | 0 | 0 | `NA` | `NA` | `0/0` | `NA` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Mechanical discretization of `mismatchN / nClicks` at small `nClicks`, or longer codas spanning more head rotation / off-axis distortion.
- **Next decisive test:** Compare per-click spectral drift across click position on calibrated DTAG audio with known head orientation.



**Clarification on `G4` (`0` scoreable dates despite `372` eligible codas):** The `G4` filter (`plan.md` lines 9 and 16: `mismatch == 0` / no mismatch) selects `372` eligible codas (`367` across `22` dates meeting the `>= 6` codas/date minimum). Because every selected coda has mismatch fraction identically `0`, the Spearman rank correlation is undefined on all `22` dates and `score.py` lines 145–148 drop all `22` dates (`0` scoreable dates / `0` scored codas). `G4` therefore could never pass on these data; the frozen negative verdict is already established by `P1` and `G1`–`G3`.

## Reproduction

```bash
python3 -I experiments/s03-mismatch-rate-vs-click-count/score.py --self-test
python3 -I experiments/s03-mismatch-rate-vs-click-count/score.py --data-dir "$D" --json-out "$D/t4107.json"
python3 -I experiments/s03-mismatch-rate-vs-click-count/check.py --data-dir "$D" --score-json "$D/t4107.json"
```
