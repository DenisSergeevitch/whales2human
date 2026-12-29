# S19A Closing Deceleration (`rho_end_A`) vs. Recipient Response Latency (`gap_AB`)

**Verdict:** `NOT_SUPPORTED` (retired to [`theories/failed/s19a-closing-decel-latency.md`](../../theories/failed/s19a-closing-decel-latency.md))

## Question

In one-view-per-date `S19A` non-overlapping cross-caller coda exchanges (`Whale_A != Whale_B`, same `REC` and `Bout`, `0 < gap_AB <= 5.0 s`), does partner `A`'s tempo-normalized closing deceleration (`rho_end_A = ln(ICI_last / median(ICI_1..k-1))`, `k >= 3`) predict recipient `B`'s response latency (`ln(gap_AB)`) beyond `A`'s total duration, coda type, raw `ICI_last`, and bout-level shared rhythm?

## Files

- `plan.md` — frozen pre-registered plan committed before outcome inspection (`667802fa7b57e222dc721e1820fed1018b9a555e`).
- `score.py` — stdlib-only scorer implementing `plan.md`.
- `check.py` — standalone stdlib-only independent verifier (does not import `score.py`).
- `results.json` — full per-date and aggregate results.
- `output.txt` — readable summary of `score.py`.
- `recount.txt` — verification output of `check.py` (`CHECK_PASS`, `max_abs_diff: 0.00e+00`).

## Reproducing

With `S19A.csv` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) placed at `../data/S19A.csv` relative to the repo root:

```bash
python3 experiments/s19a-closing-decel-latency/score.py
python3 experiments/s19a-closing-decel-latency/check.py
```

## Summary of results (pre-registered run)

- `rows_total`: `3933` (`sw133b` dropped: `157`; `14` calendar dates; `3080` rows kept after one-view-per-date selection; `0 / 461` cross-tag `tools/coda-pairs.csv` duplicates remaining).
- `qualifying_turns`: `992` (`903` with future-`A` placebo `A_next`).
- **`P1` (primary):** `U = 13` dates (`987` turns), `mean_r = -0.07920`, 95% CI `[-0.2243, +0.0361]`, exact sign-flip `p = 0.313477` (`7/6` neg/pos), shuffle null `p_shift = 0.184080` (`36/200` draws).
- **`G1` (dur-residualized):** `mean_r = -0.04248`, `p = 0.415771` (`6/7`).
- **`G2` (onset-to-onset secondary):** `mean_r = -0.16967`, 95% CI `[-0.2900, -0.0623]`, `p = 0.010254` (`11/2`).
- **`G3` (no `sw061b00`):** `U = 12` (`526` turns), `mean_r = -0.08047`, `p = 0.356934` (`6/6`).
- **`G4` (`Focal_B == 1`):** `U = 9` (`343` turns), `mean_r = -0.12154`, `p = 0.289062` (`6/3`).
- **`G5` (`guy_coda_type`-demeaned):** `mean_r = -0.03654`, `p = 0.699463` (`8/5`).
- **`G6` (future-`A` placebo, `U = 13`, `898` turns):** past `-0.06495` (`p = 0.444336`) vs. future `+0.01407` (`p = 0.891602`).
- **`G7` (residualized on `ln(ICI_last_A)`):** `mean_r = -0.04095`, `p = 0.441162` (`8/5`).

## Deviation / tag-string erratum (reported transparently)

`plan.md` referenced `Tag == "sw14_106a"` for the `T-4389` tag-off truncation (`TsTo >= 30625.0`), whereas the `Tag` column in `S19A.csv` spells this tag `sw106a` (59 rows with `TsTo >= 30625.0`). A post-hoc sensitivity run dropping `Tag == "sw106a"` at `TsTo >= 30625.0` yields `978` qualifying turns (`973` across `U = 13` dates) and leaves the verdict unchanged (`NOT_SUPPORTED`: `P1 = -0.08248`, `p = 0.278564`, `p_shift = 0.203980`; `G2 = -0.17119`, `p = 0.009521`, `11/2`).
