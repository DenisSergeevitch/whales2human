# Reproduce the history transfer audit

[Plan](plan.md) · [Report](../../theories/failed/history-transfer.md) · [Tables](results/)

Use Python 3.13 with NumPy and SciPy. Set D to the external directory
of [paired swing inputs](../README.md#paired-swing) containing the
S19A CSV and six S06 v2 prh10 MAT files for 078a/c, 090a/b and 091a/b.
Use fresh sibling directories. Run from the repository root.

```sh
git fetch https://github.com/loglapa/whales2human.git 9de22cc19bdd1e9d41c9955f818eeb8816c57b5a 82903f2430d199c79752d89995fdff2a50acb379 fbc7e35446eefda4749b030e1a9ef6f5bca12893 45346cdc3b723f8164fadace758e7edd14d97043 cbfc03847b10da12e865cac994a103da6e67bc52
git worktree add --detach ../common-fit 82903f2430d199c79752d89995fdff2a50acb379
git worktree add --detach ../common-motion fbc7e35446eefda4749b030e1a9ef6f5bca12893
git worktree add --detach ../common-prefix 45346cdc3b723f8164fadace758e7edd14d97043
git worktree add --detach ../common-view cbfc03847b10da12e865cac994a103da6e67bc52
git worktree add --detach ../transfer-parent 9de22cc19bdd1e9d41c9955f818eeb8816c57b5a
C=../transfer-parent/experiments/common-history/run.py
V=../common-view/experiments/view-history/run.py
A=experiments/history-transfer
P=../common-prefix/experiments/prefix-veto/run.py
M=../common-motion/experiments/motion-donor/run.py
F=../common-fit/experiments/paired_rowreset.py
python3 -I "$A/test_transfer.py"
python3 -I "$A/run.py" "$C" "$V" "$P" "$M" "$F" tools/coda-pairs.csv "$D" ../transfer-output
diff -ru "$A/results" ../transfer-output
```

Expect four tests and ten 2,000-row tables. Join global_id to #3860.
Columns abs and signed give contributions in metres after division by
three for 078 (March 19), 090 (March 31) and 091 (April 1). Positive
signed change means larger absolute error after restoring the list.
Support requires all eight fits for each held date.
