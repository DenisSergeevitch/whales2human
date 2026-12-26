# T-3018 · Replay the two timing contrasts

See the [result](../../theories/current/disjoint-coda-tilt.md) and [frozen plan](plan.md).
Python 3.11+ and NumPy are required. Place the four hash-pinned CSVs from
the [plan](plan.md#sources-units-and-exclusions) in an external directory.
Set `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1` in the environment.
Use an external output directory for the optional case and date ledgers.

```sh
python -I experiments/recheck-disjoint-coda-tilt/score.py "$D/pacific_coda_data.csv" "$D/med.csv" "$D/sperm-whale-dialogues.csv" "$D/retag.csv" --cases "$OUT"
python -I experiments/recheck-disjoint-coda-tilt/check.py "$D/pacific_coda_data.csv" "$D/med.csv" "$D/sperm-whale-dialogues.csv" "$D/retag.csv" --cases "$OUT"
```

Expect 9,649, 620, 403 and 173 forecasts. The baseline and signed losses
are equal in the first two panels because every fitted slope is negative
and the frozen rule uses its baseline. The post-result unrestricted Pacific
MAE is .22106254 against .22490982, a gain of .00384728 with a 95% date
bootstrap interval of .00089894 to .00689282. In S01 expect .18562812
and .18315267, respectively. The independent checker reads the source files
again, refits each fold by augmented least squares and rebuilds matches with
a pace-ordered scan. With `--cases` it compares every eligible/censored row,
prediction, absolute loss and primary matched pair with the scorer.
This includes the post-result unrestricted predictions and absolute losses. No case
ledger is included in the repository. No manual annotation steps are required.