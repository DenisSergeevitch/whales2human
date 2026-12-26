# Does fitting more precisely change the verdict?

[Post hoc plan](refit-plan.md) · [Independent Newton code](refit.py) · [All 80 fits and sign checks](refit.txt)

Refitting on the same real-clock rows took nine Newton steps from zero for each model. No step needed halving. The largest absolute component of the unscaled penalized gradient was 4.15 × 10⁻¹¹ or less. The largest change in a pair's score was 0.000121 bits per 1,000 observations. For the end advantage over baseline, middle and late, the largest pair-level changes were respectively 0.0001161, 0.0001441 and 0.0001243. None of the 60 pair-level, six mean or 60 omission contrasts changed sign. The smallest positive omission mean in the out test moved from +0.000243 to +0.000241. The original scores and verdict stand. This checks the numerical fit on the same data. It adds no recordings and leaves the shifted controls untouched.

After the [main calculation](README.md), run from the repository root with the same private folder.

~~~sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I experiments/finish-clock/refit.py "$P/private"
~~~
