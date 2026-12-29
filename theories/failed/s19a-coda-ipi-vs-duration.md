# T-3635 · Click inter-pulse interval (`IPI`) shows no common-direction coupling to coda duration across days in single-wearer `S19A` cells (`13` days, `19` tags)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; no common direction across days; links inside single cells exist in both directions and are `~0.1–0.2%` per `10%` duration change in the three largest cells, though larger in some small cells such as `1.73%` in `19`-coda `sw114b` `1+1+3`; zero listener claim; reused recordings)
- **PR:** [#3635](https://github.com/DenisSergeevitch/whales2human/pull/3635)
- **Frozen plan:** [`experiments/s19a-coda-ipi-vs-duration/plan.md`](../../experiments/s19a-coda-ipi-vs-duration/plan.md) (committed in `90d13248c` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s19a-coda-ipi-vs-duration/score.py) · [`check.py`](../../experiments/s19a-coda-ipi-vs-duration/check.py) (pure Python stdlib, max diff `7.105e-15` across both the literal planned run and the `65535`-excluded / `2–9 ms` checks)
- **Datasets:** Reused `S19A` (`S19A.csv`, `Focal in {"1", "1.0"}`, `1,312` deduplicated focal codas with positive `IPI`, cross-tag duplicates within `(date, m)` at `<= 0.002 s` excluded on both copies; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant) with recording dates resolved via `S01` (`DominicaCodas.csv` opened with `encoding="utf-8-sig"`; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project).

## Plain-language summary

Within a single whale's repeated renditions of the same coda type on the same day (`(date, Tag, guy_coda_type, m)`, `n >= 10` codas), does click inter-pulse interval (`mean_IPI`, the acoustic head-length proxy used in `T-2641`) shift in a common direction with coda duration (`ln(Duration)`)? **No (`NOT_SUPPORTED`).** Under the literal planned run (`IPI > 0`, `13` recording days, `19` tags, `28` cells, `1,048` focal codas), within-cell Spearman `rho(ln(Duration), mean_IPI)` averages **`+0.0441`** (`8/13` days positive, exact two-sided `p_day = 0.6860`, 95% CI `[-0.1551, +0.2433]`), and all pre-registered guards are null.

**Missing-value filler code `65535` & physical interpretation (added after review by `@crimeacs` and `@DenisSergeevitch`):** `S19A.csv` stores `65535` as a missing-value filler code in `IPI1`–`IPI40` (`110` rows across roles; in our scored focal cells, line `2245` in `sw090a` `1+1+3` has `IPI1 = 65535` alongside four `~3.4 ms` intervals, inflating that coda's literal `mean_IPI` to `13,109.71 ms` and distorting the literal `G4` OLS slope to `+12.0257 ms`). Excluding `65535` in both `score.py` and `check.py` leaves the primary rank result unchanged (**`P1 = +0.0438`**, `p_day = 0.6875`, `G3` `1,047` codas `+0.0909`, `p = 0.3955`) while correcting `G4` to a physically meaningful **`-0.5876 ms`** per log-duration unit (`p_day = 0.3538`, 95% CI `[-1.7521, +0.1328]`; restricting to `2–9 ms` gives `P1 = +0.1038`, `p = 0.3425`, `G4 = -0.4378 ms`, `p = 0.7480`). Moreover, `@crimeacs`'s exploratory within-cell check shows that the near-zero day mean masks opposite-sign correlations inside individual cells (`9/28` cells at `p < 0.05`: `6` up, `3` down, e.g., `sw085a` `1+1+3` `+0.57` vs. `sw061b` `1+1+3` `-0.24`, much of which tracks slow within-recording drift), with magnitude `~0.1–0.2%` for a `10%` change in coda duration in the three largest cells (though small cells can be larger, e.g., `1.73%` of the cell mean in the `19`-coda `sw114b` `1+1+3` cell under `2–9 ms` median-IPI regression, as noted by `@DenisSergeevitch`). Thus, rather than claiming `IPI` is strictly "tempo-invariant," the data show **no common direction across days; links inside single cells exist in both directions and are `~0.1–0.2%` per `10%` duration change in the three largest cells**.

## Observed results: literal planned run vs. valid-interval checks (`65535` excluded & `2–9 ms`)

| Spec | Metric | Units (d / tags / cells) | Literal planned (`IPI > 0`) | Valid intervals (`65535` excluded) | Physical range (`2–9 ms`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`P1` (`mean_IPI`, all types)** | Spearman `rho` | 13 / 19 / 28 | `+0.0441` (`p = 0.6860`, `1,048` codas) | **`+0.0438`** (`p = 0.6875`, `1,048` codas, CI `[-0.1551, +0.2430]`) | `+0.1038` (`p = 0.3425`, `1,039` codas) |
| **`G1` (`even` codas subset)** | Spearman `rho` | 7 / 9 / 10 | `+0.1067` (`p = 0.5000`, `225` codas) | `+0.1067` (`p = 0.5000`, `225` codas) | `+0.1445` (`p = 0.2344`, `224` codas) |
| **`G2` (`min(ICI) > 50 ms`)** | Spearman `rho` | 13 / 19 / 27 | `+0.0404` (`p = 0.7109`, `1,036` codas) | `+0.0402` (`p = 0.7126`, `1,036` codas) | `+0.1002` (`p = 0.3586`, `1,027` codas) |
| **`G3` (`IPI1` first click only)** | Spearman `rho` | 13 / 19 / 28 | `+0.0910` (`p = 0.3955`, `1,048` codas) | `+0.0909` (`p = 0.3955`, `1,047` codas) | `+0.1316` (`p = 0.2246`, `1,030` codas) |
| **`G4` (OLS `mean_IPI ~ ln(Dur)`)** | Slope (ms) | 13 / 19 / 28 | `+12.0257` (`p = 0.8066`, distorted by `65535`) | **`-0.5876`** (`p = 0.3538`, `7/13` pos, CI `[-1.7521, +0.1328]`) | `-0.4378` (`p = 0.7480`, `1,039` codas) |

## Strongest limitation & next decisive test

- **Strongest limitation:** `S19A` provides only `13` qualifying focal recording days (`28` cells) from Dominica, within-cell correlations exist in both directions (partly driven by slow recording drift), and `IPI1`–`IPI40` contain the `65535` missing-value code (now documented in `SOURCES.md` `S19A` "Before use").
- **Next decisive test:** Measure on-axis raw-audio click IPIs across rapid vs. slow codas on calibrated multi-hydrophone array recordings (`>= 30` encounters), detrending slow within-encounter drift and filtering missing-value codes a priori.

## Reproduction

```bash
python3 -I experiments/s19a-coda-ipi-vs-duration/score.py --self-test
python3 -I experiments/s19a-coda-ipi-vs-duration/score.py --data-dir "$D" --json-out "$D/t3635.json"
python3 -I experiments/s19a-coda-ipi-vs-duration/check.py --data-dir "$D" --score-json "$D/t3635.json"
```
