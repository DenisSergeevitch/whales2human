# Reproduce the alignment audit

[T-4079 plan](plan.md) · [Report](../../theories/current/rise-alignment.md) · [Tables](results/)

Use Python 3.13, NumPy and SciPy. Set D to the external directory of
[paired swing inputs](../README.md#paired-swing) with S19A CSV and six S06 v2
prh10 MAT files for 078a/c, 090a/b and 091a/b. From the repository root
use fresh sibling paths. The loaders verify code and table hashes.

```sh
git fetch https://github.com/loglapa/whales2human.git a0b5f1854d6e75f7c7c650ab13a922f078d225cb 0f1929d938bd5aa22841cbd60a18d57a36f93247 68b1b2a562dafff47cc44e65eba8400f7d283c33 82903f2430d199c79752d89995fdff2a50acb379 fbc7e35446eefda4749b030e1a9ef6f5bca12893 3cc1eb0aa27a06dcd48ad5d36e18a2ca3a6b6884
git worktree add --detach ../order-fit 82903f2430d199c79752d89995fdff2a50acb379
git worktree add --detach ../order-motion fbc7e35446eefda4749b030e1a9ef6f5bca12893
git worktree add --detach ../order-cue 3cc1eb0aa27a06dcd48ad5d36e18a2ca3a6b6884
git worktree add --detach ../order-parent 68b1b2a562dafff47cc44e65eba8400f7d283c33
J=../order-parent/experiments/donor-order/run.py
git worktree add --detach ../window-parent 0f1929d938bd5aa22841cbd60a18d57a36f93247
R=../window-parent/experiments/net-rise/run.py
git worktree add --detach ../steps-parent a0b5f1854d6e75f7c7c650ab13a922f078d225cb
S=../steps-parent/experiments/rise-steps/run.py
A=experiments/rise-alignment
C=../order-cue/experiments/cue-split/run.py
M=../order-motion/experiments/motion-donor/run.py
B=../order-fit/experiments/paired_rowreset.py
python3 -I "$A/test_alignment.py"
python3 -I "$A/run.py" "$S" "$R" "$J" "$C" "$M" "$B" "$D" ../alignment-output
diff -ru "$A/results" ../alignment-output
```

The [pinned loader](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired_context.py#L20-L62)
uses [S06](../../tools/s06.py) `faults` (interpolate with one second
of padding on each side) and `end` (truncate at tag loss). At 10 Hz,
mask depth outside these half-open intervals in seconds from tag start:
078a [0, 35538), 078c [0, 36143), 090a [0, 36851), 090b [0, 32423),
091a [0, 31504), 091b [5373, 29500). Also set zero-based samples
078c 163460 and 091a 64320 to NaN without shifting time.

Each of ten tables has 500 rows. Average IDs 2726–2729 in batch 02
to recover the primary differences in metres, about 0.00357222,
0.00312857, 0.00149516 and 0.00056195. Each fifth row (e.g. 2730)
is the mean across five seconds using five-way permutation. All
columns subtract the expected shuffled gain from the original gain.
Support is inherited from the corresponding parent ID.
