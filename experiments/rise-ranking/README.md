# T-5480 · Ranking rises within a tag

[PR #5587](https://github.com/DenisSergeevitch/whales2human/pull/5587)
· @AlexandrYZ with OpenAI Codex · [Result](../../theories/failed/rise-ranking.md)
· [Plan](plan.md) · [All scores](results.txt)

[First commit](https://github.com/AlexandrYZ/whales2human/commit/430c885f75842640da122dd1260505bd7eb82a4f)
and [path correction](https://github.com/AlexandrYZ/whales2human/commit/f951d344cee46e944bd3819049d463db7f34d866)
both preceded scoring. The original directory name collided with an
earlier study. Its plan was restored unchanged. No scientific rule changed.
Codex designed, implemented and checked this exploratory audit of
[@khakhulin #5480](../rise-clock/README.md). [#5568](https://github.com/DenisSergeevitch/whales2human/pull/5568)
separately tests probability reductions after repeated codas.

## Replay from the repository root

Set D to the external directory with all eleven files at the relative
paths in [inputs.sha256](../rise-clock/inputs.sha256). Both programs
verify those hashes and [repository inputs](../rise-clock/repo.sha256).
Tested with Python 3.12.13, NumPy 2.3.5 and SciPy 1.16.3. No manual
event selection. Run at this PR revision to keep the parent code fixed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/rise-clock/test.py
python3 -IB experiments/rise-ranking/test.py
python3 -IB experiments/rise-ranking/score.py "$D" | diff -u experiments/rise-ranking/results.txt -
python3 -IB experiments/rise-ranking/check.py "$D"
```

Expect five parent and three new tests, an empty diff, then 194 ticks
and 513 rankings across five dates. B (history), C (recent), L (older)
and M (recent masked) score 0.683956, 0.703848, 0.718045 and 0.686519.
[score.py](score.py) uses the parent Newton solver and tests both inputs
in a single C fit per fold. [check.py](check.py) uses the parent's
[independent reader and BFGS solver](../rise-clock/audit.py), reconstructs
C and M, and crosses rises with non-rises using the [published B,C,L
probabilities](../rise-clock/results.txt) and reconstructed M. It checks
every pair and recomputes the means with explicit pair weights.

[Parent exclusions](../rise-clock/README.md#accounting) reproduced.
Of 37,560 ticks, 194 survived on nine tags with 103 marked and 81 rises.
Neither class lost follow-up. Of 3,012 same-tag pairs, 2,749 had
disjoint outcomes, 1,051 also differed in mark, and 513 also differed
in rise status. Seven tags contribute. On 078b only one tick qualified,
078c had none, and all 13 ticks on 100b were marked.

In results, raw columns total correct rankings. Fix and break count
changes to correct and incorrect when using C instead of the named
column. Each pair gives the tag, rise and non-rise ticks in units of ten
seconds from tag zero, whether the rise tick was marked, and four scores
(1 correct, 0 wrong, 0.5 tie). No primary ties. Grids use tick modulo 3.
The two comparisons sharing tick 875 were identified after scoring.

## Credit

See [full credits, releases and terms](../rise-clock/README.md#credits-and-terms).
Dominica Sperm Whale Project recordings, reannotated by Maor Assayag,
Shane Gero, Orr Paradise and Roee Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment),
2026, linked CSV only, separate terms unclear). Pressure and acceleration
from Ellen Jacobs and coauthors ([S06](../../SOURCES.md#s06-depth-and-posture),
2024 v2, CC BY 4.0). [S5064R](../../SOURCES.md#s5064r-s19a-repair-list)
exclusions by @sergey-nechaev. Same deployment limits, pressure repairs,
shared marks and duplicate views as #5480. Only derived scores and
locators here.
