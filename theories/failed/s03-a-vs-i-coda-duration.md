# T-4109 · Within-date duration ratio of 'a'-vowel vs. 'i'-vowel codas in S03 (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S03`)
- **PR:** [#4109](https://github.com/DenisSergeevitch/whales2human/pull/4109)
- **Frozen plan:** [`experiments/s03-a-vs-i-coda-duration/plan.md`](../../experiments/s03-a-vs-i-coda-duration/plan.md) (committed in `c467cbfb2` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s03-a-vs-i-coda-duration/score.py) · [`check.py`](../../experiments/s03-a-vs-i-coda-duration/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S03` (`s03_galapagos_2023.csv` / `codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, 687 codas across 23 dates; Gašper Beguš, OSF `xbaur`; no separate dataset license was apparent in the project metadata; local analysis only). Earlier looks on `S03`: T-201, T-229, T-560, T-2462, T-2466, T-2489, T-2631.

## Plain-language summary

Within each 2023 Galápagos recording date in reused `S03` having `>= 3` `'a'`-vowel codas and `>= 3` `'i'`-vowel codas (`autovbycoda`), does `ln(median_codadur_a / median_codadur_i)` differ systematically from zero? Across `15` qualifying recording dates (`267` codas, following `plan.md` without an extra `nClicks >= 3` filter), `P1` is **`-0.0938`** (`7/15` positive dates, `p = 0.4004`, 95% CI `[-0.2985, 0.0801]`). Guards: `G1` `0.0253` (`U=11`, `p=0.7604`), `G2` `-0.0938` (`U=15`, `p=0.4132`), `G3` `0.0424` (`U=3`, `p=0.5025`), `G4` `0.0673` (`U=15`, `p=0.3851`). Outcome: **`NOT_SUPPORTED`**.

*Sensitivity (`nClicks >= 3`, excluding 2-click `i` coda 685 lasting `0.341625 s` on 15 Feb):* `266` codas across `15` dates, `P1 = -0.0875` (`p = 0.4431` (original seed)), same negative verdict.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `'a'` vs. `'i'` codas with finite positive `codadur` (`>= 3` per vowel per date).) | 15 | 267 | `-0.0938` | `0.4004` | `7/15` | `[-0.2985, 0.0801]` |
| **`G1`** (Restricted to `nClicks >= 4` (`>= 3` per vowel per date).) | 11 | 176 | `0.0253` | `0.7604` | `7/11` | `[-0.1218, 0.1756]` |
| **`G2`** (Restricted to `mismatchN == 0` (`>= 3` per vowel per date).) | 15 | 267 | `-0.0938` | `0.4132` | `7/15` | `[-0.2980, 0.0777]` |
| **`G3`** (Restricted to `nClicks == 5` (fixed click count, `>= 3` per vowel per date).) | 3 | 32 | `0.0424` | `0.5025` | `2/3` | `[-0.0313, 0.1081]` |
| **`G4`** (Duration-matched / `nClicks >= 3` residualized check) | 15 | 266 | `0.0673` | `0.3851` | `11/15` | `[-0.0820, 0.2025]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Different click-count distributions between `'a'` and `'i'` codas, or different vocal clans / individuals dominating each vowel class on the same date.
- **Next decisive test:** Test whether `'a'` and `'i'` vowel categories differ in duration within the same known caller and fixed coda type on independent encounters.

## Reproduction

```bash
python3 -I experiments/s03-a-vs-i-coda-duration/score.py --self-test
python3 -I experiments/s03-a-vs-i-coda-duration/score.py --data-dir "$D" --json-out "$D/t4109.json"
python3 -I experiments/s03-a-vs-i-coda-duration/check.py --data-dir "$D" --score-json "$D/t4109.json"
```
