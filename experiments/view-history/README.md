# Reproduce the two recorder switches

[Plan](plan.md) · [Report](../../theories/failed/view-history.md) · [Tables](results/)

Use Python 3.13 with NumPy and SciPy. Set D to the external directory
of [paired swing inputs](../README.md#paired-swing) containing the
S19A CSV and six S06 v2 prh10 MAT files for 078a/c, 090a/b and 091a/b.
Use fresh sibling directories. Run from the repository root.

```sh
git fetch https://github.com/loglapa/whales2human.git 82903f2430d199c79752d89995fdff2a50acb379 fbc7e35446eefda4749b030e1a9ef6f5bca12893 45346cdc3b723f8164fadace758e7edd14d97043
git worktree add --detach ../view-fit 82903f2430d199c79752d89995fdff2a50acb379
git worktree add --detach ../view-motion fbc7e35446eefda4749b030e1a9ef6f5bca12893
git worktree add --detach ../view-prefix 45346cdc3b723f8164fadace758e7edd14d97043
A=experiments/view-history
P=../view-prefix/experiments/prefix-veto/run.py
M=../view-motion/experiments/motion-donor/run.py
F=../view-fit/experiments/paired_rowreset.py
python3 -I "$A/test_view.py"
python3 -I "$A/run.py" "$P" "$M" "$F" "$D" ../view-output
diff -ru "$A/results" ../view-output
```

Expect four tests, ten 2,000-row tables and one post-score exception
(index 1). Join global_id to #3829. BB, AB, BA and AA give reductions
in absolute error against speed persistence in metres. Gaps, history
and interaction measure absolute changes in forecasts in metres.
