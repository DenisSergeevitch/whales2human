# Reproduce the source dispute audit

[Plan](plan.md) · [Report](../../theories/failed/prefix-veto.md) · [Tables](results/)

From the repository root with Python 3.13, SciPy and NumPy, set D to
the external [paired swing inputs](../README.md#paired-swing) containing
the S19A CSV and S06 v2 prh10 MAT files for 078a/c, 090a/b and 091a/b.
Use fresh sibling directories. The replay verifies pinned dependencies.

```sh
git fetch https://github.com/loglapa/whales2human.git 82903f2430d199c79752d89995fdff2a50acb379 fbc7e35446eefda4749b030e1a9ef6f5bca12893
git worktree add --detach ../veto-fit 82903f2430d199c79752d89995fdff2a50acb379
git worktree add --detach ../veto-motion fbc7e35446eefda4749b030e1a9ef6f5bca12893
A=experiments/prefix-veto
M=../veto-motion/experiments/motion-donor/run.py
F=../veto-fit/experiments/paired_rowreset.py
python3 -I "$A/test_prefix.py"
python3 -I "$A/run.py" "$M" "$F" "$D" ../veto-output
diff -ru "$A/results" ../veto-output
```

Expect four tests, two positive lags in seconds, ten batches of
2,000 rows. Join global_id to #3733. Original, common and expanded
are date-balanced gains in metres. max_shift is the largest absolute
change on any common case in metres. support applies to expanded fits.
