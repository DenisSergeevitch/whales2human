# T-3507 · Excess edge timing variability in regular (`even`) codas holds in Dominica (`S01`) but not in the Pacific (`S02`)

- **Verdict:** `NOT_SUPPORTED` (Stage 2; zero listener claim; reused recordings)
- **PR:** [#3507](https://github.com/DenisSergeevitch/whales2human/pull/3507)
- **Frozen plan:** [`experiments/cross-ocean-even-coda-first-vs-last-var/plan.md`](../../experiments/cross-ocean-even-coda-first-vs-last-var/plan.md) (committed in `e39dc3b29` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/cross-ocean-even-coda-first-vs-last-var/score.py) · [`check.py`](../../experiments/cross-ocean-even-coda-first-vs-last-var/check.py) (pure Python stdlib, max diff `3.442e-15`)
- **Datasets:** Reused recordings across `S02` (Pacific `pacific_coda_data.csv`), `S01` (Dominica `DominicaCodas.csv`, opened with `utf-8-sig`), low-N secondary `S782M` (`med.csv` `clean`), and overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`); all SHA-256 verified at runtime.

## Plain-language summary

Following up the exploratory `even`-coda lead in `T-2983` (`#2983`), we tested a priori on regular/`even` codas (`m >= 4`, cell-mean `max(ICI)/min(ICI) <= 1.5`, `n >= 10` codas/cell) whether the **first interval** (`v_first = ln(SD(ln ICI_1) / mean_int(SD(ln ICI_k)))`), the **final interval** (`v_last = ln(SD(ln ICI_m) / mean_int(SD(ln ICI_k)))`), or both are systematically more variable than interior intervals across both well-powered independent oceans (`S02` and `S01`). In Dominica (`S01`, `47` days, `2,050` codas), both edges exceed interior variability — especially the first interval (`v_first = +0.2039`, `p = 0.0001`; `v_last = +0.1167`, `p = 0.0127`; overlapping `S19A`: `v_first = +0.3993`, `p = 0.0492`). In the Pacific (`S02`, `67` days, `6,532` codas), however, **neither edge reaches significance** (`v_first = +0.0118`, `p = 0.7643`; `v_last = +0.0589`, `p = 0.1836`; `v_diff = +0.0471`, `p = 0.4013`), and the same Pacific null holds under `G1` (`min_ICI > 50 ms`) and `G2` (`IQR`). Thus, excess onset or offset timing variability in regular codas does **not** generalize universally across oceans (`NOT_SUPPORTED`).

## Observed results vs. guards

`S782M` (`2` qualifying days, `41` codas) and overlapping `S19A` (`7` days, `196` codas, never pooled with `S01`) are reported beside the two primary well-powered independent oceans `S02` and `S01`.

| Spec | Dataset | Days | Cells | Codas | `v_first` (`p`) | `v_last` (`p`) | `v_diff` (`p`) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **`P1` (`m >= 4`, `SD`)** | `S02` (Pacific) | 67 | 164 | 6,532 | `+0.0118` (`0.7643`) | `+0.0589` (`0.1836`) | `+0.0471` (`0.4013`) |
| **`P1` (`m >= 4`, `SD`)** | `S01` (Dominica) | 47 | 62 | 2,050 | `+0.2039` (`0.0001`) | `+0.1167` (`0.0127`) | `-0.0872` (`0.0641`) |
| `P1` (low-N secondary) | `S782M` (Med `clean`) | 2 | 3 | 41 | `+0.1735` (`0.5047`) | `+0.4768` (`0.5047`) | `+0.3033` (`0.5047`) |
| `P1` (overlap) | `S19A` (Dom. focal) | 7 | 8 | 196 | `+0.3993` (`0.0492`) | `+0.1279` (`0.3302`) | `-0.2714` (`0.2673`) |
| **`G1` (`min > 50 ms`)** | `S02` / `S01` | 67 / 46 | 165 / 61 | 6,539 / 2,022 | `+0.0076` (`0.8482`) / `+0.1922` (`0.0001`) | `+0.0593` (`0.1815`) / `+0.1262` (`0.0076`) | `+0.0517` / `-0.0660` |
| **`G2` (`IQR` scale)** | `S02` / `S01` | 67 / 47 | 164 / 62 | 6,532 / 2,050 | `+0.0122` (`0.7613`) / `+0.1700` (`0.0008`) | `+0.0696` (`0.1485`) / `+0.1558` (`0.0091`) | `+0.0574` / `-0.0142` |
| **`G3` (`m >= 5`)** | `S02` / `S01` | 44 / 4 | 97 / 5 | 2,412 / 74 | `+0.1292` (`0.0001`) / `-0.1200` (`0.3780`) | `+0.0575` (`0.2746`) / `-0.0315` (`0.4932`) | `-0.0717` / `+0.0885` |

## Strongest limitation & next decisive test

- **Strongest limitation:** In `S02`, `G3` (`m >= 5`, `44` days) turns positive on `v_first` (`+0.1292`, `p = 0.0001`) whereas `m = 4` cells dilute `P1` to `+0.0118`; meanwhile `S01` has only `4` qualifying days at `m >= 5`. Thus `even`-coda edge variability appears repertoire- and length-dependent rather than a universal boundary rule.
- **Next decisive test:** Test whether onset/offset variability differences reflect **clan-specific regular coda types** (e.g., `5R` vs. `6R`–`8R`) on independent non-overlapping catalogues with verified click-detection SNR.

## Reproduction

```bash
python3 -I experiments/cross-ocean-even-coda-first-vs-last-var/score.py --self-test
python3 -I experiments/cross-ocean-even-coda-first-vs-last-var/score.py --data-dir "$D" --json-out "$D/t3507.json"
python3 -I experiments/cross-ocean-even-coda-first-vs-last-var/check.py --data-dir "$D" --score-json "$D/t3507.json"
```
