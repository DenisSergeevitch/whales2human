# Fast call and going down, family by family (replay)

**Inconclusive.** The frozen rule prints "held", but one of its three passes, F's, comes only from the 0.5 added to empty cells, the lower bounds of the other two (S, U) lean on it, and the verdict turns on how empty cells are treated. Page: [theories/current/meaning-units.md](../../theories/current/meaning-units.md) · [plan](plan.md), committed before the score, with a dated note.

Inputs, outside the repository, in a folder `$D`: [S19A](../../SOURCES.md#s19a-retagged-deployment) `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv` and the [S06](../../SOURCES.md#s06-depth-and-posture) `prh` files in `$D/S06`. `score.py` checks both against [inputs.sha256](../inputs.sha256) and prints whether they match. Depth is read through [tools/s06.py](../../tools/s06.py) with its default repair. Python 3 with NumPy, SciPy (for `tools/s06.py`) and pandas (for the recount). No manual step.

The frozen score and its recount:

```sh
python3 -I experiments/meaning-unit-descent/score.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --s06 "$D/S06" --sha experiments/inputs.sha256 --out experiments/meaning-unit-descent/results/score.txt
python3 -I experiments/meaning-unit-descent/recount.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --s06 "$D/S06" --out experiments/meaning-unit-descent/results/recount.txt
```

Expected: `score.txt` ends its primary block with `scored 4 of 4, passed 3, failed 1, wrong side 0 -> HELD ACROSS FAMILIES (exploratory)`, and `recount.txt` ends with the same line of the rule. This is the literal output and not the conclusion. The recount uses another bootstrap seed, so its lower bounds differ, most for A (3.96 against 4.67). It has the same estimator and the same 0.5, so it could not find the fault.

**Post hoc (2026-12-26, after review): the empty cells.** It takes the call table from `score.py`, builds its own stratum tables, shuffles the labels within strata and repeats the rule with other treatments of empty cells, for the main run, the three checks and `sw114a`.

```sh
python3 -I experiments/meaning-unit-descent/posthoc_zero_cells.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --s06 "$D/S06" --sha experiments/inputs.sha256 --frozen experiments/meaning-unit-descent/results/score.txt --t1947 experiments/way-down/results/fast-opening.txt --out experiments/meaning-unit-descent/results/posthoc-zero-cells.txt
```

Expected, in the main run: F has 0 fast and 0 slower calls in strata able to differ, and its shuffled odds ratio is 8.73 in every shuffle. Row b of the last block reads `passed 2, failed 1, abstained 1 -> INCONCLUSIVE`. All 52 resamples at or below U's lower bound of 1.77 hold no stratum able to differ. About half a minute.

**Post hoc: recounts of two checks and of `sw114a` in J.** Each checks the input checksums.

```sh
python3 -I experiments/meaning-unit-descent/recount.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --s06 "$D/S06" --sha experiments/inputs.sha256 --mindepth 60 --out experiments/meaning-unit-descent/results/recount-no-band.txt
python3 -I experiments/meaning-unit-descent/recount.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --s06 "$D/S06" --sha experiments/inputs.sha256 --vmin 0.3 --out experiments/meaning-unit-descent/results/recount-v03.txt
python3 -I experiments/meaning-unit-descent/recount.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --s06 "$D/S06" --sha experiments/inputs.sha256 --add114a --out experiments/meaning-unit-descent/results/recount-114a.txt
```

Expected: `FAILED`, then `HELD ACROSS FAMILIES (exploratory)`, then the same with J at log OR +1.291. The last two hold the same empty strata of F.

`score.py --calls FILE` writes the 887 kept calls with depth and vertical speed. Keep it outside the repository: S19A terms are unclear.
