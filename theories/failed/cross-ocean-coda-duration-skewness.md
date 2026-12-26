# T-3517 · Within-type coda log-duration skewness is not universal across oceans (`S02`, `S782M`, `S01`)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; zero listener claim; reused recordings)
- **PR:** [#3517](https://github.com/DenisSergeevitch/whales2human/pull/3517)
- **Frozen plan:** [`experiments/cross-ocean-coda-duration-skewness/plan.md`](../../experiments/cross-ocean-coda-duration-skewness/plan.md) (committed in `c08a5c63a` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/cross-ocean-coda-duration-skewness/score.py) · [`check.py`](../../experiments/cross-ocean-coda-duration-skewness/check.py) (pure Python stdlib, max diff `1.360e-15`)
- **Datasets:** Reused recordings across three independent oceans (`S02` Pacific `pacific_coda_data.csv`, `S782M` Mediterranean `med.csv` `clean`, `S01` Dominica `DominicaCodas.csv` opened with `utf-8-sig`) plus overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`); all SHA-256 verified at runtime.

## Plain-language summary

Within a given sperm whale coda type, click count, group, and recording day (`n >= 15` codas, `m >= 2` intervals), is the log-duration distribution `ln(Duration)` universally skewed (e.g., right-skewed with a slow tail, or left-skewed with a fast tail) across oceans? No. Pacific `S02` (`132` days, `315` cells, `12,649` codas) shows a mild left skew under Bowley quartile skewness (`S_Q = -0.0637`, `p_day = 0.0047`, `48/132` pos; `G1` moment skew `-0.1668`, `p_day = 0.0154`; `G2` `min > 50 ms` `-0.0690`, `p_day = 0.0035`), whereas Mediterranean `S782M` `clean` (`44` days, `2,278` codas, `S_Q = +0.0166`, `p_day = 0.7521`) and Dominica `S01` (`65` days, `6,369` codas, `S_Q = +0.0448`, `p_day = 0.2392`) are flat/slightly positive (overlapping `S19A`: `-0.1349`, `11` days, `p_day = 0.2436`). Thus within-type log-duration skewness is not a universal cross-ocean property (`NOT_SUPPORTED`).

## Observed results vs. guards

| Spec | Dataset | Days | Cells | Codas | `d_mean` | `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (Bowley `S_Q`)** | `S02` (Pacific) | 132 | 315 | 12,649 | `-0.0637` | `0.0047` | `48/132` | `[-0.1063, -0.0190]` |
| **`P1` (Bowley `S_Q`)** | `S782M` (Med `clean`) | 44 | 82 | 2,278 | `+0.0166` | `0.7521` | `22/44` | `[-0.0798, +0.1157]` |
| **`P1` (Bowley `S_Q`)** | `S01` (Dominica) | 65 | 117 | 6,369 | `+0.0448` | `0.2392` | `35/65` | `[-0.0303, +0.1166]` |
| `P1` (overlap) | `S19A` (Dom. focal) | 11 | 18 | 930 | `-0.1349` | `0.2436` | `3/11` | `[-0.3354, +0.0592]` |
| **`G1` (Moment `g1`)** | `S02` / `S782M` / `S01` / `S19A` | 132 / 44 / 65 / 11 | 315 / 82 / 117 / 18 | 12,649 / 2,278 / 6,369 / 930 | `-0.1668` / `-0.1305` / `+0.1075` / `-0.0099` | `0.0154` / `0.1015` / `0.2844` / `0.9692` | `55/132` / `14/44` / `39/65` / `4/11` | see JSON |
| **`G2` (`min > 50 ms`)** | `S02` / `S782M` / `S01` / `S19A` | 124 / 30 / 65 / 11 | 274 / 55 / 115 / 18 | 11,708 / 1,637 / 6,293 / 928 | `-0.0690` / `+0.0291` / `+0.0438` / `-0.1307` | `0.0035` / `0.6782` / `0.2550` / `0.2541` | `48/124` / `14/30` / `35/65` / `3/11` | see JSON |
| **`G3` (`even` cells)** | `S02` / `S782M` / `S01` / `S19A` | 84 / 4 / 41 / 5 | 151 / 4 / 50 / 6 | 7,718 / 70 / 2,149 / 178 | `-0.0872` / `-0.0683` / `+0.0646` / `-0.0685` | `0.0109` / `0.4953` / `0.1511` / `0.8193` | `33/84` / `2/4` / `24/41` / `2/5` | see JSON |
| **`G4` (`uneven` cells)** | `S02` / `S782M` / `S01` / `S19A` | 80 / 44 / 43 / 8 | 164 / 78 / 67 / 12 | 4,931 / 2,208 / 4,220 / 752 | `-0.0444` / `+0.0174` / `-0.0577` / `-0.1966` | `0.0986` / `0.7313` / `0.2470` / `0.1405` | `28/80` / `21/44` / `16/43` / `2/8` | see JSON |

## Strongest limitation & next decisive test

- **Strongest limitation:** Group-level catalogues (`S02`, `S782M`, `S01`) pool multiple individuals within `(date, group, coda_type, m)`, so a mixture of two whales with different baseline tempos can induce apparent cell skewness in either direction; single-wearer `S19A` has only `11` qualifying days (`18` cells).
- **Next decisive test:** Measure within-individual coda duration skewness on a larger single-wearer tag dataset across multiple vocal clans to test whether the mild Pacific left skew (`S02`) reflects individual tempo asymmetry or multi-whale mixing.

## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-duration-skewness/score.py --self-test
python3 -I experiments/cross-ocean-coda-duration-skewness/score.py --data-dir "$D" --json-out "$D/t3517.json"
python3 -I experiments/cross-ocean-coda-duration-skewness/check.py --data-dir "$D" --score-json "$D/t3517.json"
```
