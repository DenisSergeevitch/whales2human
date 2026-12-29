# Sub-second empirical audit of 1-second clock bounds (`S08` Hawaii + `S19A` Dominica)

Derived aggregate tables and replay code for the pre-registered audit of [#4493](https://github.com/DenisSergeevitch/whales2human/pull/4493) (`theories/current/clock-bound.md`) and [#4488](https://github.com/DenisSergeevitch/whales2human/pull/4488) (`theories/failed/pacific-overlap-lock.md`).

- **Plan (frozen before fetching `S19A` or scoring):** [plan.md](plan.md) (`7d6b8e0020`).
- **Report:** [clock-bound-subsecond.md](../../theories/current/clock-bound-subsecond.md).
- **Files (derived aggregates only — zero raw coda rows or audio):**
  - `score.py`: primary pure-stdlib scorer (verifies all 6 SHA-256 pins; supports `--s19a` and `--offline`).
  - `recount.py`: independent bin-bucketed verification script (`ALL CHECKS PASS`).
  - `s08_clock_audit.csv`: `S08` Hawaii overlap, `#4493` forced/non-forced splits, cross-bearing purity, and equal-`field_encounter` means (`phi = 0.00 s` and 100-phase average).
  - `s19a_clock_audit.csv`: `S19A` Dominica benchmark (`raw` and `#3074`-deduplicated, `phi = 0.00 s` and 100-phase average).
  - `pause_quantiles.csv`: continuous `gap = start_j - end_i` quantiles (`dt < 10 s`) for `same_caller` vs `cross_caller`.
  - `results.txt`: full printed summary and pre-registered gate verdicts.

## Replay

Python 3.11+ standard library only (zero external packages). Run from the repository root.

```sh
# 1. Offline verification of all S08 Hawaii tables (zero downloads needed)
python3 -I experiments/clock-bound-subsecond/recount.py --offline

# 2. Full two-ocean replay including S19A Dominica (SHA-256 verified)
d=$(mktemp -d)
curl -fsSL "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv" -o "$d/retag.csv"
python3 -I experiments/clock-bound-subsecond/score.py --s19a "$d/retag.csv" > "$d/results.txt"
diff -u experiments/clock-bound-subsecond/results.txt "$d/results.txt"
python3 -I experiments/clock-bound-subsecond/recount.py --s19a "$d/retag.csv"
```
