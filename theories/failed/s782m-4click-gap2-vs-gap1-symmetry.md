# T-4189 · Opening pair ratio ln(ICI2 / ICI1) in Mediterranean 4-click codas across BAL and HEL (S782M) (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S782M`)
- **PR:** [#4189](https://github.com/DenisSergeevitch/whales2human/pull/4189)
- **Frozen plan:** [`experiments/s782m-4click-gap2-vs-gap1-symmetry/plan.md`](../../experiments/s782m-4click-gap2-vs-gap1-symmetry/plan.md) (committed in `3c328b36c` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s782m-4click-gap2-vs-gap1-symmetry/score.py) · [`check.py`](../../experiments/s782m-4click-gap2-vs-gap1-symmetry/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`, `clean`, 33 `T-3340` duplicates excluded; Hersh et al. 2026, Balearic and Hellenic survey teams). Earlier looks: T-782, T-2631, T-3340, T-4080–T-4084, T-4126–T-4130, T-4158–T-4162.

## Plain-language summary

Within 4-click clean, deduplicated Mediterranean codas (`nclicks == 4`, 3 positive ICIs) in reused `S782M`, does `ln(ICI2 / ICI1)` differ systematically from zero across dates, survey years (`G2`), and independently in both the Balearic (`BAL`, `G3`) and Hellenic (`HEL`, `G4`) sub-basins? Across `78` qualifying units (`3181` items), `P1` is **`0.0405`** (`47/78` positive, `p = 0.0024`, 95% CI `[0.0156, 0.0656]`). Guards: `G1` `0.0389` (`U=60`, `p=0.0041`), `G2` `0.0196` (`U=15`, `p=0.3160`), `G3` `-0.0298` (`U=40`, `p=0.0165`), `G4` `0.1137` (`U=40`, `p=0.0001`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Codas | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All clean, `T-3340`-deduplicated `S782M` codas, by `date` (`>= 6` codas/date).) | 78 | 3181 | `0.0405` | `0.0024` | `47/78` | `[0.0156, 0.0656]` |
| **`G1`** (High-sample dates (`>= 15` codas/date).) | 60 | 2998 | `0.0389` | `0.0041` | `36/60` | `[0.0138, 0.0630]` |
| **`G2`** (Clustered by survey `year` (mean of per-date stats per `year`).) | 15 | 3181 | `0.0196` | `0.3160` | `9/15` | `[-0.0172, 0.0566]` |
| **`G3`** (Balearic sub-basin only (`loc == 'BAL'`), by `date` (`>= 6` codas/date).) | 40 | 1971 | `-0.0298` | `0.0165` | `15/40` | `[-0.0568, -0.0073]` |
| **`G4`** (Hellenic sub-basin only (`loc == 'HEL'`), by `date` (`>= 6` codas/date).) | 40 | 1210 | `0.1137` | `0.0001` | `34/40` | `[0.0860, 0.1432]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Local dialect sub-type proportions (e.g., `3+1` variants) or individual whale repetition within survey dates.
- **Next decisive test:** Test opening-pair asymmetry within fixed `3+1` coda sub-types on independent Mediterranean deployments.



**Source-count validation (`codanum 5649`):** Both `score.py` and `check.py` enforce `nclicks == len(icis) + 1` in addition to `len(icis) == 3`, excluding `codanum 5649` (`HEL`, `2006-08-09`, which lists `nclicks = 5` with only 3 positive intervals) to leave `3181` verified 4-click codas overall and `1210` in `HEL`.

## Reproduction

```bash
python3 -I experiments/s782m-4click-gap2-vs-gap1-symmetry/score.py --self-test
python3 -I experiments/s782m-4click-gap2-vs-gap1-symmetry/score.py --data-dir "$D" --json-out "$D/t4189.json"
python3 -I experiments/s782m-4click-gap2-vs-gap1-symmetry/check.py --data-dir "$D" --score-json "$D/t4189.json"
```
