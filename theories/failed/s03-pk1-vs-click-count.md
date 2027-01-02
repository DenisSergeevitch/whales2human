# T-4106 · Within-date coda click count vs. primary spectral peak frequency (mean_pk1) in S03 (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S03`)
- **PR:** [#4106](https://github.com/DenisSergeevitch/whales2human/pull/4106)
- **Frozen plan:** [`experiments/s03-pk1-vs-click-count/plan.md`](../../experiments/s03-pk1-vs-click-count/plan.md) (committed in `8b4a6357a` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s03-pk1-vs-click-count/score.py) · [`check.py`](../../experiments/s03-pk1-vs-click-count/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S03` (`s03_galapagos_2023.csv` / `codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, 687 codas across 23 dates; Gašper Beguš, OSF `xbaur`; no separate dataset license was apparent in the project metadata; local analysis only). Earlier looks on `S03`: T-201, T-229, T-560, T-2462, T-2466, T-2489, T-2631.

## Plain-language summary

Within each 2023 Galápagos recording date in reused `S03`, does coda click count (`nClicks = 1 + count(ICI1..ICI25 > 0)`) predict primary spectral peak frequency (`mean_pk1`)? Across `23` qualifying recording dates (`685` codas), `P1` is **`-0.0058`** (`11/23` positive dates, `p = 0.9210`, 95% CI `[-0.1123, 0.1053]`). Guards: `G1` `0.0358` (`U=12`, `p=0.7294`), `G2` `-0.0049` (`U=19`, `p=0.9449`), `G3` `0.0670` (`U=22`, `p=0.2494`), `G4` `0.0051` (`U=22`, `p=0.9328`). Outcome: **`NOT_SUPPORTED`**.


**Relation to `#4799` (shared `S03` codas):** The primary `P1` estimate (`-0.0058`, `685` codas, `23` dates) is identical to the primary result reported in [#4799](s03-pk1-vs-nclicks.md) on the same `S03` codas and should not be read as independent evidence. This report adds sensitivity checks restricting by vowel assignment (`G1`: `autovbycoda == 'a'`, `G2`: `autovbycoda == 'i'`), exact vowel agreement (`G3`: `mismatchN == 0`), and coda duration (`G4`: `codadur >= 0.4 s`).

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with finite positive `mean_pk1` and `nClicks >= 3` (`>= 6` codas/date).) | 23 | 685 | `-0.0058` | `0.9210` | `11/23` | `[-0.1123, 0.1053]` |
| **`G1`** (Restricted to `autovbycoda == 'a'` (`>= 6` codas/date).) | 12 | 115 | `0.0358` | `0.7294` | `7/12` | `[-0.1651, 0.2147]` |
| **`G2`** (Restricted to `autovbycoda == 'i'` (`>= 6` codas/date).) | 19 | 221 | `-0.0049` | `0.9449` | `11/19` | `[-0.1632, 0.1520]` |
| **`G3`** (Restricted to `mismatchN == 0` (`>= 6` codas/date).) | 22 | 367 | `0.0670` | `0.2494` | `14/22` | `[-0.0453, 0.1749]` |
| **`G4`** (Restricted to `codadur >= 0.4` s (`>= 6` codas/date).) | 22 | 551 | `0.0051` | `0.9328` | `12/22` | `[-0.1099, 0.1159]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coda-type / vocal-clan mixture within a date (longer codas belonging to a different vowel or clan class) or click-rate spectral shift.
- **Next decisive test:** Test click-count vs. spectral peak within single known callers on DTAG audio with off-axis angle controlled.

## Reproduction

```bash
python3 -I experiments/s03-pk1-vs-click-count/score.py --self-test
python3 -I experiments/s03-pk1-vs-click-count/score.py --data-dir "$D" --json-out "$D/t4106.json"
python3 -I experiments/s03-pk1-vs-click-count/check.py --data-dir "$D" --score-json "$D/t4106.json"
```
