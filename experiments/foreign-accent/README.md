# T-1730 · A neighbouring clan before and after

[Result](../../theories/current/foreign-accent.md) · [Plan](plan.md) · [Output](output.txt) · [Checks](checks-output.txt)

Python 3.12 with NumPy 2.2.6. Keep the [S02](../../SOURCES.md#s02-pacific-codas) table outside the checkout. The scorer checks its digest ([inputs.sha256](inputs.sha256)).

```sh
curl -fsSL "https://osf.io/download/9hwmj/?version=2" -o "$D/pacific_coda_data.csv"
python3 -I experiments/foreign-accent/score.py --selftest
python3 -I experiments/foreign-accent/score.py "$D/pacific_coda_data.csv" --power    # the plan's table, 40 s on six cores
python3 -I experiments/foreign-accent/score.py "$D/pacific_coda_data.csv" --score    # output.txt, one second
python3 -I experiments/foreign-accent/checks.py "$D/pacific_coda_data.csv"           # after the score
```

Expect 84 cases, a share of +3.8%, p .237 and `UNDETERMINED`. The recount by a second agent reads the table from a folder `in/` beside the program:

```sh
mkdir -p "$D/recount/in"
cp experiments/foreign-accent/recount.py "$D/recount/" && cp "$D/pacific_coda_data.csv" "$D/recount/in/"
python3 -I "$D/recount/recount.py" --score
```

No manual step.
