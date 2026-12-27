# T-3513 · Regular (`even`) sperm whale codas do not follow a universal phrase-final lengthening rule across oceans (`S02`, `S782M`, `S01`)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; zero listener claim; reused recordings)
- **PR:** [#3513](https://github.com/DenisSergeevitch/whales2human/pull/3513)
- **Frozen plan:** [`experiments/cross-ocean-coda-final-lengthening/plan.md`](../../experiments/cross-ocean-coda-final-lengthening/plan.md) (committed in `203767893` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/cross-ocean-coda-final-lengthening/score.py) · [`check.py`](../../experiments/cross-ocean-coda-final-lengthening/check.py) (pure Python stdlib, max diff `5.551e-17`)
- **Datasets:** Reused recordings across three independent oceans (`S02` Pacific `pacific_coda_data.csv`, `S782M` Mediterranean `med.csv` `clean`, `S01` Dominica `DominicaCodas.csv` opened with `utf-8-sig`) plus overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`); all SHA-256 verified at runtime.

## Plain-language summary

In human speech and some birdsongs, the final interval of a vocal phrase is systematically lengthened. Do regular/`even` sperm whale codas (`m >= 3`, cell-mean `max(ICI)/min(ICI) <= 1.5`, `n >= 10` codas/cell) share a universal phrase-final lengthening (`L = ln(ICI_m / mean(ICI_1..ICI_{m-1})) > 0`) or shortening (`< 0`) across oceans? No: the three independent oceans point in **opposite directions**. Mediterranean `S782M` `clean` (`12/12` days, `215` codas) shows strong final lengthening (`+0.2925`, `p_day = 0.0005`, `G3` last step `+0.3093`), Dominica `S01` (`51` days, `2,370` codas) shows strong final **shortening** (`-0.1076`, `13/51` pos, `p_day = 0.0001`; overlapping `S19A`: `-0.0895`, `7` d; `G3` last step flat at `-0.0056`), and Pacific `S02` (`88` days, `7,286` codas) is flat overall (`+0.0092`, `p_day = 0.4155`). Thus ending-interval contour in regular codas reflects **ocean/dialect-specific structure** rather than a universal physiological lengthening law (`NOT_SUPPORTED`).

## Observed results vs. guards

| Spec | Dataset | Days | Cells | Codas | `L_mean` | `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (`ICI_m / mean(1..m-1)`)** | `S02` (Pacific) | 88 | 192 | 7,286 | `+0.0092` | `0.4155` | `56/88` | `[-0.0123, +0.0313]` |
| **`P1` (`ICI_m / mean(1..m-1)`)** | `S782M` (Med `clean`) | 12 | 17 | 215 | `+0.2925` | `0.0005` | `12/12` | `[+0.2500, +0.3283]` |
| **`P1` (`ICI_m / mean(1..m-1)`)** | `S01` (Dominica) | 51 | 69 | 2,370 | `-0.1076` | `0.0001` | `13/51` | `[-0.1413, -0.0729]` |
| `P1` (overlap) | `S19A` (Dom. focal) | 7 | 10 | 225 | `-0.0895` | `0.1454` | `3/7` | `[-0.1751, -0.0037]` |
| **`G1` (`min > 50 ms`)** | `S02` / `S782M` / `S01` / `S19A` | 88 / 12 / 50 / 7 | 193 / 17 / 69 / 10 | 7,292 / 215 / 2,358 / 225 | `+0.0096` / `+0.2925` / `-0.1048` / `-0.0895` | `0.3932` / `0.0005` / `0.0001` / `0.1454` | `56/88` / `12/12` / `14/50` / `3/7` | see JSON |
| **`G2` (`m >= 4`, vs. interior)** | `S02` / `S782M` / `S01` / `S19A` | 67 / 2 / 47 / 7 | 164 / 3 / 62 / 8 | 6,532 / 41 / 2,050 / 196 | `+0.0395` / `+0.1887` / `-0.0898` / `-0.0784` | `0.0007` / `0.5048` / `0.0001` / `0.1293` | `49/67` / `2/2` / `13/47` / `3/7` | see JSON |
| **`G3` (`ICI_m / ICI_{m-1}`)** | `S02` / `S782M` / `S01` / `S19A` | 88 / 12 / 51 / 7 | 192 / 17 / 69 / 10 | 7,286 / 215 / 2,370 / 225 | `+0.0068` / `+0.3093` / `-0.0056` / `-0.0048` | `0.6364` / `0.0005` / `0.5261` / `0.9042` | `59/88` / `12/12` / `24/51` / `4/7` | see JSON |

## Strongest limitation & next decisive test

- **Strongest limitation:** The `max(mean_ICI)/min(mean_ICI) <= 1.5` cutoff retains mildly asymmetric clan-specific types (such as Mediterranean `3+1` / slow-ending 4-click codas and Dominica accelerating `5R` codas), so cross-ocean averages reflect clan repertoire composition rather than a single universal motor template.
- **Next decisive test:** Compare final-interval lengthening within the **same vocal clan** across different bout positions (e.g., bout-opening vs. bout-closing codas in timestamped `S19A` focal sequences) to test whether phrase-final lengthening operates at the bout level rather than universally across coda types.

## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-final-lengthening/score.py --self-test
python3 -I experiments/cross-ocean-coda-final-lengthening/score.py --data-dir "$D" --json-out "$D/t3513.json"
python3 -I experiments/cross-ocean-coda-final-lengthening/check.py --data-dir "$D" --score-json "$D/t3513.json"
```
