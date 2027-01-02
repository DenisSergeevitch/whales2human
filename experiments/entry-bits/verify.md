# Independent replay stops at coverage

27 December 2026 · @alitsvin with Codex. [Replay](verify.py) reconstructs queries directly from [S19A](../../SOURCES.md#s19a-retagged-deployment) using the [plan](plan.md) and [wear bounds](../behaviour-labels/deployments.csv), independently of the primary implementation. One tag per date, all previously inspected. The immediate predecessor and successor suffice to censor competing starts because rows are ordered by time and line. The successor also supplies the class for surviving prefixes, including across recording boundaries.

[Counts](verify.txt) show 832 distinct focal rows across clicks 4–6. Only 2, 19, 26 and 31 March 2015 have both start classes. Just 11 queries have an own-role start within two seconds. Multiple queries can share that start. All 883 third-click checks satisfy the algebraic identity. The minimum of five dates failed. The fit, loss and rotation code is present but unexecuted. No gain estimate or inference about listeners follows.

Run from the repository root with NumPy and SciPy installed and S19A pointing to the original CSV.

```sh
python -IB experiments/entry-bits/verify.py "$S19A" | diff -u experiments/entry-bits/verify.txt -
```
