# Replay: coda type and the wearer's activity near the surface

[Plan](plan.md) · [Result page](../../theories/failed/surface-activity-type.md). The folder keeps the name of the first design (arriving and leaving windows), dropped for lack of codas before any type was seen; the plan says why.

Inputs: S19A `retag.csv` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) and the S06 `sw*prh*.mat` files (all 27 match `experiments/inputs.sha256`; the "S06 `expected.sha256`" of the plan is a local copy of these checksums). Python 3.13 with NumPy, SciPy, pandas (here 2.5.5, 1.18.1, 3.1.2). No manual step. Each run takes 1 to 10 s. *(Corrected 26 December 2026: the first version said about a minute.)*

```sh
D=/path/to/data            # holds S01/retag.csv and S06/sw*prh*.mat
E=experiments/arrive-leave
python3 -I $E/windows.py "$D/S01/retag.csv" "$D/S06" --counts              # feasibility, no types -> results/feasibility-windows.txt
python3 -I $E/windows.py "$D/S01/retag.csv" "$D/S06" --stay-counts         # feasibility, no types -> results/feasibility-stays.txt
python3 -I $E/windows.py "$D/S01/retag.csv" "$D/S06" --stay-counts --any   # results/feasibility-stays-all-callers.txt
python3 -I $E/score.py "$D/S01/retag.csv" "$D/S06"                         # planned verdict -> results/score.txt
python3 -I $E/score.py "$D/S01/retag.csv" "$D/S06" --halves                # no vote -> results/halves.txt
python3 -I $E/score.py "$D/S01/retag.csv" "$D/S06" --any                   # no vote -> results/all-callers.txt
python3 -I $E/score.py "$D/S01/retag.csv" "$D/S06" --type 1+1+3            # post hoc -> results/forced-113.txt
python3 -I $E/check.py "$D/S01/retag.csv" "$D/S06"                         # independent recount -> results/check.txt
python3 -I $E/posthoc.py "$D/S01/retag.csv" "$D/S06"                       # post hoc, after review -> results/posthoc.txt
```

Expected: `RULE: T* = 10i, direction commoner when QUIET, log OR -1.851; gate p = 0.1574 -> FAILED (not found)`; recount `T* 10i, log OR -1.851, gate p 0.1469 -> FAILED; test codas of T* in active/quiet: 0 of 63`. The stderr lines of `s06.py` name the repairs made.

Every file in `results/` is the standard output of one of these commands. *Changed on 26 December 2026:* the first version had `secondary-and-posthoc.txt`, excerpts put together by hand. It is replaced by the full outputs `all-callers.txt` and `forced-113.txt` and by part 2 of `posthoc.txt`. The numbers are the same.

**Files after the first run.** `score.py` gained the option `--type` (8 lines, post hoc) in `e0e3c6b05`. The version of `838f91d2f`, committed before the first run, prints the same `score.txt` and `halves.txt`. **Do not reuse rule 12 as it is:** the statistic is undefined for a perfect tie ([why](../../theories/failed/surface-activity-type.md#what-this-does-not-show)).

**Two references in the plan** that a reader cannot open: `open-prs.tsv` was our export of the open pull requests of 25 December 2026, and the "shared claims file" a private note on who works on what. No program reads them. Two counts in the plan are wrong, see [the corrections](../../theories/failed/surface-activity-type.md#corrected-on-26-december-2026).
