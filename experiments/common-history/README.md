# Reproduce the common-history audit

[Plan](plan.md) · [Report](../../theories/failed/common-history.md) · [Tables](results/)

Use Python 3.13 with NumPy and SciPy. Set D to the external directory
of [paired swing inputs](../README.md#paired-swing) containing the
S19A CSV and six S06 v2 prh10 MAT files for 078a/c, 090a/b and 091a/b.
Use fresh sibling directories. Run from the repository root.

```sh
git fetch https://github.com/loglapa/whales2human.git 82903f2430d199c79752d89995fdff2a50acb379 fbc7e35446eefda4749b030e1a9ef6f5bca12893 45346cdc3b723f8164fadace758e7edd14d97043 cbfc03847b10da12e865cac994a103da6e67bc52
git worktree add --detach ../common-fit 82903f2430d199c79752d89995fdff2a50acb379
git worktree add --detach ../common-motion fbc7e35446eefda4749b030e1a9ef6f5bca12893
git worktree add --detach ../common-prefix 45346cdc3b723f8164fadace758e7edd14d97043
git worktree add --detach ../common-view cbfc03847b10da12e865cac994a103da6e67bc52
V=../common-view/experiments/view-history/run.py
A=experiments/common-history
P=../common-prefix/experiments/prefix-veto/run.py
M=../common-motion/experiments/motion-donor/run.py
F=../common-fit/experiments/paired_rowreset.py
python3 -I "$A/test_common.py"
python3 -I "$A/run.py" "$V" "$P" "$M" "$F" tools/coda-pairs.csv "$D" ../common-output
diff -ru "$A/results" ../common-output
```

Expect four tests and ten 2,000-row tables. Join global_id to #3842. All switch magnitudes are in metres. restore0 and restore1 return the original histories to the first and second March 19 cases respectively. Support requires every fit.
