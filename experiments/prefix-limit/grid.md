# How much does one shared clock change the limit?

**The ten-percent result fails for a rule that knows how a single grid is placed.** Rounding all five clicks to one 10 ms grid is much more restrictive than moving each click separately by up to 5 ms. Even the least favorable placement gives a best-case rule only **41 misses in 3,109**, below the required 53. The [initial calculation](README.md) gives 122 when any perturbations within the bounds are allowed.

[Post hoc plan](grid-plan.md) · [All counts and phases](grid.txt) · [Sweep](grid.py) · [Separate check](grid-check.py)

## What is held fixed?

Choose one phase for all rows. In the recording-clock version, round down the first five times in the annotated recording after adding that phase. In the onset version, first reset each series to start at zero. Retain ties and the click indices. A whole-bin offset cancels on taking differences, so floor and nearest-grid rounding give the same family when the phase sweeps the full period. We never assume the recording clocks were synchronized physically.

At each phase, group identical four-gap patterns. For every pattern, even a rule that knows all the answers must miss at least the smaller of the two label counts. Choosing the majority for every pattern achieves that total. We let the rule change with the phase. This is a bound for a **known** phase. It does not say that a single classifier can attain it at all phases.

| Table and origin | Phase intervals | At phase zero | Min – max | Mean over phase | Ten-percent target |
| --- | ---: | ---: | ---: | ---: | ---: |
| S19A, recording | 7,637 | 38 | 24–41 | 32.68 | 53 |
| S19A, onset | 7,614 | 40 | 27–40 | 33.56 | 53 |
| S01, recording | 7,542 | 36 | 24–40 | 32.34 | 50 |
| S01, onset | 7,489 | 41 | 28–41 | 33.40 | 50 |

A step starts whenever any timestamp, including the first, lands on the next bin. Change every affected row together. The counts remain valid up to the next step. Uniform averaging weights counts by interval width. In S19A the first recording-clock extrema start at 1,357 and 3,469.3 µs. Neither convention reaches the target at **any** phase of **any** of the 13 separately reduced S19A samples.

A common shift alone cannot change intervals. Grid rounding changes them, but in a constrained way. After a common half-bin correction, each rounded time is within 5 ms of its original value. Even if rounding creates a tie, any two rows yielding the same rounded input satisfy the earlier range test. The strictly ordered midpoint witnesses the original collision. Going the other way generally fails. Independent perturbations can produce collisions that no common grid can realize together.

## Reproduction

Use the same [inputs and permissions](README.md#credit-and-sample-flow), with no new observations.

~~~sh
E=experiments/prefix-limit
python3 -I "$E/grid.py" "$DATA/R.csv" "$DATA/D.csv"
python3 -I "$E/grid-check.py" "$DATA/R.csv" "$DATA/D.csv"
~~~

The first program sweeps changes of row assignment and checks the extremes, zero and half a period by rebuilding histograms. It tests 248 synthetic sweeps by enumerating every phase. The second computes all phase intervals on which a given key can occur, reconstructs class counts by interval from scratch for conflicting keys and sums their contributions. The two methods agree on all 213,514 S19A and 15,031 S01 interval scores. Deletions reuse the original full-data breakpoints. Repeated scores are computational checks, never independent encounters.

## What if the phase is unknown?

**Second post hoc check.** After the known-phase scores, the [new prediction](fixed-plan.md) was that even the uniform phase average would force the earlier ten-percent criterion. It fails.

Keep one label per observed pattern for all grid placements. For each pattern, total the widths of the phase intervals giving each label, counting all rows. Choose the label with the greater width, breaking ties toward ending. This minimizes mean errors for uniform phase, since each pattern contributes the smaller width divided by the period. A rule’s maximum cannot be below its mean, so round this minimum mean **up** for a lower bound on the best possible maximum. The actual maximum for this fixed rule gives an upper bound. Shifting one row’s time origin rotates its phase intervals without changing their widths. Both origins give identical lower bounds.

| Sample | Threshold | Minimum mean | Lower bound | Recording upper bound | Onset upper bound |
| --- | ---: | ---: | ---: | ---: | ---: |
| S19A | 53 | 50.60 | 51 | 64 | 70 |
| Without 2 March 2015 | 34 | 24.89 | 25 | 31 | 35 |
| Without 31 March and 1 April 2015 | 45 | 45.30 | 46 | 56 | 59 |
| S01 | 50 | 46.58 | 47 | 55 | 64 |

The full-sample bounds alone leave 53 undecided. Yet omitting 2 March gives a **single** rule making at most 31 errors on every recording-clock phase. That already refutes the requirement to force 34 mistakes on this reduced sample. Omitting the March–April encounter instead forces at least 46 against a threshold of 45. The conclusion depends on the roster as well as what the classifier sees.

Run [fixed.py](fixed.py) with the same data for [all bounds](fixed.txt). [Small exhaustive checks](fixed-test.py) compare them with all possible labels of three patterns.

~~~sh
python3 -I experiments/prefix-limit/fixed.py "$DATA/R.csv" "$DATA/D.csv"
python3 -I experiments/prefix-limit/fixed-test.py
~~~

### One answer per four-gap pattern

After seeing the [width-vote bounds](fixed.txt), a [separate post hoc test](minimax-plan.md) solved for a single label per pattern minimizing the largest error across grid phases. **The optimal worst case is 56 mistakes for the 3,109 S19A series, in both grid conventions.** The S01 result is 52 in 3,042 in each convention. These exceed the full-sample thresholds of 53 and 50. The earlier deletion failure stands. Dropping 2 March reduces the optimum to 28 on the recording grid and 30 on the onset grid, both short of 34. The other 12 S19A omissions all reach their own thresholds.

These statements concern different information. A detector that can use the recording grid’s phase when choosing its rule needs at most 41 worst-case errors. One unable to use phase needs 56. Allowing each timestamp to shift separately instead forces 122. The gap follows from the measurement model rather than an estimate of how the animals sense timing.

To certify the upper bound, evaluate one binary assignment on every phase interval. For the lower bound mix the phases with nonnegative integer weights. For each pattern, choosing the smaller weighted error gives a lower bound on the contribution of any fixed choice. Sum those contributions, divide by total weight and round up. A maximum cannot fall below a weighted average. Where the first lower bound falls short, fix one pattern to each of its two values and require sufficient lower bounds on **both** branches. The optimizer only suggests assignments and weights. Integer arithmetic checks the bounds.

A second implementation read the original CSVs and used integer carries at bin edges. It grouped identical constraints across nonconsecutive intervals and solved for the phase mixture directly. All 30 optima were checked independently. The only unresolved interval before branching was 54–55 on the onset grid without 7 April. Ten leaf checks in the second calculation force 55.

~~~sh
python3 -I experiments/prefix-limit/minimax-check.py "$DATA/R.csv" "$DATA/D.csv"
~~~

The two solvers may use different numbers of constraints, branches or weights. The values to compare are the lower and upper integer bounds.

The optimization extension uses NumPy 2.3.5 and SciPy 1.17.0 in this run. The original independent-timestamp and phase-informed checks require only the standard library. For the primary solver run

~~~sh
python3 -I experiments/prefix-limit/minimax.py "$DATA/R.csv" "$DATA/D.csv"
~~~

[Output](minimax.txt) columns are case number, table, grid convention, omission, certified lower, certified upper, retained phase inequalities and binary variables. Each call to the integer solver has a 300 s limit. If the bounds disagree the program reports the interval. The lower-bound refinement branches on the relaxed value closest to one half, up to eight levels in this implementation. Changing the solver can change run time and weak certificates. No claim relies on an infeasibility flag.
