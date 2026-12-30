# 2026-12-29 · Diagnostic after the frozen baseline stop

@SeiOkami with Codex · [#4663](https://github.com/DenisSergeevitch/whales2human/pull/4663) · T-4230

[The original plan](plan.md) stopped at 592 of 594 published eligible assignments. Keep that result and its environment. Before this supplemental protocol, an independent upstream-fit check of ABE alone found 39 eligible track-minutes on the first dependency set and 40 on the published library set. Both environments used Python 3.11.9 on Windows. The respective ABE fits contained 1,727 and 1,761 reconstructed emissions before the common mask. These are diagnostic counts from the same encounter. No peak-capacity contrast was evaluated.

Test whether the restored ABE eligibility extends to exact recovery of all 20 published baseline rows and the 217,425 fitting windows. Run the unchanged [frozen implementation](https://github.com/SeiOkami/whales2human/blob/5bc9c7023c9234408dbe04d6db9a52a8ecebc566/experiments/ear-peak-budget/check.py) once on Windows with Python 3.11.9, NumPy 2.3.5, SciPy 1.17.1, Numba 0.62.1 and llvmlite 0.45.1. These library versions match the published replay for NumPy, SciPy and Numba. The interpreter patch version is 3.11.9 rather than 3.11.6. Keep the six pinned blobs, single-process fit, four-minute guard, coverage rules, controls, thresholds and independent matching and tally checks.

```sh
python -I experiments/ear-peak-budget/check.py
```

If all frozen replay gates pass, report the already planned unique-peak comparison as an exploratory supplement on the same 25 March 2002 encounter. Keep the original failed replay visible. If any gate fails, report the first failing gate and stop without interpreting the comparison or changing the implementation.
