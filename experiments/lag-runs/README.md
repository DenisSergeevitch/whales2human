# Replay the T-3816 run control

[Plan](plan.md) · [Result](../../theories/failed/lag-runs.md) · [Scores](result.txt) · [Independent check](check.txt)

Use the [pinned tables and terms](../free-path/README.md#inputs). DSWP
recordings retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee
Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment), 2026).
Keep their CSV outside the repository as s.csv in a folder D. Save
@lemonleks' [T-3074](../../tools/coda-pairs.md) file there as pairs.csv
(the tracked tools/coda-pairs.csv at this revision matches). Both digests
are checked. No audio, notebook or original rows included.

With D set to that folder, from the project root in a POSIX shell,
Python 3.12.13, NumPy 2.5.5 and SciPy 1.18.1, assertions enabled:

```sh
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/lag-runs/run.py "$D" | diff -u experiments/lag-runs/result.txt -
python3 -IB experiments/lag-runs/check.py "$D" | diff -u experiments/lag-runs/check.txt -
```

Expect empty diffs apart from possible last digits. No manual matching.
[run.py](run.py) uses the [original windows and kernel](../lag-parity/score.py)
and recovers past roles by stepping back from the target. For each of
the original starts (`lag`) and alternative anchors (`other`), each triple
gives mean log density for Flexible, Mixture, then their difference G.
Local averages scores over all within-run orientations. Reverse-six
reverses all six historical readings once. Excess is original G minus
local G. Positive, tied and negative count targets by excess. The two
extremes show catalogue line numbers, both gains and excess. Omission
rows name the **excluded** day or block, then the remaining count and
the same three contrasts. Clock excludes both jump dates. Flags are
per direction, subject to the joint rule in the plan.

[check.py](check.py) uses the parent's [separate decimal reconstruction
and density relative to the first reading](../lag-parity/check.py).
It resolves labels from both clocks, enumerates runs recursively, checks
the actual histories including skips, and compares every primary score
and gain with absolute tolerance 1e−8. It adds 13 ms to the target
and checks identical prefix scores. Its 620 and 637 comparisons count
every orientation including identity plus one whole-history reversal
per target. They are numerical tests on overlapping data. Only the
primary lag has this independent numerical check.
