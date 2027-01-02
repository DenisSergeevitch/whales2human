# Reproduce the step audit

[T-4046 plan](plan.md) · [Report](../../theories/failed/rise-steps.md) · [Tables](results/)

Use Python 3.13, NumPy and SciPy. Set D to the external directory of
[paired swing inputs](../README.md#paired-swing) with S19A CSV and six S06 v2
prh10 MAT files for 078a/c, 090a/b and 091a/b. From the repository root
use fresh sibling paths. The loaders verify code and table hashes.

```sh
git fetch https://github.com/loglapa/whales2human.git 0f1929d938bd5aa22841cbd60a18d57a36f93247 68b1b2a562dafff47cc44e65eba8400f7d283c33 82903f2430d199c79752d89995fdff2a50acb379 fbc7e35446eefda4749b030e1a9ef6f5bca12893 3cc1eb0aa27a06dcd48ad5d36e18a2ca3a6b6884
git worktree add --detach ../order-fit 82903f2430d199c79752d89995fdff2a50acb379
git worktree add --detach ../order-motion fbc7e35446eefda4749b030e1a9ef6f5bca12893
git worktree add --detach ../order-cue 3cc1eb0aa27a06dcd48ad5d36e18a2ca3a6b6884
git worktree add --detach ../order-parent 68b1b2a562dafff47cc44e65eba8400f7d283c33
J=../order-parent/experiments/donor-order/run.py
git worktree add --detach ../window-parent 0f1929d938bd5aa22841cbd60a18d57a36f93247
R=../window-parent/experiments/net-rise/run.py
A=experiments/rise-steps
C=../order-cue/experiments/cue-split/run.py
M=../order-motion/experiments/motion-donor/run.py
B=../order-fit/experiments/paired_rowreset.py
python3 -I "$A/test_steps.py"
python3 -I "$A/run.py" "$R" "$J" "$C" "$M" "$B" "$D" ../steps-output
diff -ru "$A/results" ../steps-output
```

Expect ten files of 500 rows. For model 137, average each gain column
over IDs 2726–2729 in batch 02. In metres expect 0.00596039, 0.00719910,
0.00251332 and 0.00148263. IDs refer to the parent cumulative ascent
components. Here each measures the step ending at that second. Support
is inherited from the parent model, not a check of acoustic exposure.
