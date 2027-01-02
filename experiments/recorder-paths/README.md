# Can one caller move between the reported recorders?

[Plan before the new scores](plan.md) · [All-path refinement after seeing them](refinement.md) · [Two later challenges](challenges.md)

## Input and credit

Reuse [S2761K](../../SOURCES.md#s2761k-right-whale-up-calls), North Atlantic right whale up-calls analysed by Bokgyeong Kang, Erin M. Schliep, Alan E. Gelfand, Tina M. Yack, Christopher W. Clark and Robert S. Schick, [Journal of the American Statistical Association, 2025](https://doi.org/10.1080/01621459.2025.2501711). Credit the Cape Cod Bay recording and call annotation teams. Use [their data](https://github.com/bokgyeong/WhaleCallHawkes/blob/cabeef2fea3b6882718c9fe282a90cab0926e610/real/data/ccb.RData) only for local analysis. No separate licence found in that repository. Keep all input and individual traces outside the public tree.

[The release documentation](https://github.com/bokgyeong/WhaleCallHawkes/blob/cabeef2fea3b6882718c9fe282a90cab0926e610/README.md) identifies these as detected call times in minutes since 00:30 on 2 April 2010. Latitude and longitude belong to recorders. We treat the marked recorder as first and nearest for the geometry. This is an assumption. Neither caller locations nor the errors in the times are supplied. The 2,750 detections over nine consecutive days are the **same one encounter** as [#2761](../../theories/current/right-whale-replies.md) by @NikitaZhidkov. No pair in the release is less than 8.5 s apart. We do not reconstruct potentially missed calls.

We reuse the [reader](../right-whale-replies/rdata.py), [reviewer's model](../right-whale-replies/review_check.py) and nine-start recipe of [held.py](../right-whale-replies/held.py) from #2761. Our [family draws](families.py) check the model and reader digests before importing them. No external R code is run.

## Reproduce from the repository root

Python 3.12.16 with NumPy 2.3.5 and SciPy 1.17.0. Let DATA be a writable directory outside the repository.

```sh
curl -fL https://raw.githubusercontent.com/bokgyeong/WhaleCallHawkes/cabeef2fea3b6882718c9fe282a90cab0926e610/real/data/ccb.RData -o "$DATA/ccb.RData"
echo "2f2b92328cc8224da2acd6e920f9bcb4f1c1ae98fca679f584727bfa6b24ba63  $DATA/ccb.RData" | shasum -a 256 -c -
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -u experiments/recorder-paths/run.py "$DATA/ccb.RData" "$DATA/check-local"
```

Omit the second argument to print only the aggregate results. If supplied, it must name a new directory. Expect the [recorded aggregates](expected.txt). The Monte Carlo draws depend on the fit, so small changes in the optimizer or random number implementation can change individual assignments. Fitted link totals are expectations. Simulated means need not equal them exactly.

## What to check

The [geometry](geometry.py) uses 360 projection directions and validates the bounds against linear programming. For 10 recorder sites, nominal cell boundaries and two shifts this is 10,800 support problems. It flags no simulated straight paths among 1,000. For 1,000 simulated response walks it flags 988, or 928 if one mark may be wrong. Even though each walk links several callers, alternating between just two neighbouring sites triggers **none** of the 1,000. This check uses known links. It does not measure the accuracy of fitting a forest.

[Tree calculation](trees.py). On each connected family choose a common boundary point if possible. The cost of each admissible anchor at a node is a sum over its children. A child can use the same anchor or start a separate family at cost one and choose its own. Only a link across recorders may be cut. The root takes the cheapest option. Both anchor tables pass 300 exhaustive small-tree comparisons. The alternative with at most two labels restricts how many recorders one component can use.

[Path calculation](refine.py), post hoc. If events at two recorders require more travel than allowed, at least one between-recorder link along their unique tree path must be cut. Meet every such constraint together by exact branching. This is a lower bound since satisfying all pair distances may still leave no joint path. Validate the first sampled forest of each fit against exhaustive edge subsets on all mixed families with at most 14 between-recorder edges. [Finite reach](reach.py) checks the third-nearest recorder with rational arithmetic on the decimal planar coordinates.

In the 100 m expansion, a label may differ from the nearest recorder. The 2 s allowance is the total error relative to the first direct arrival at the nearest site. It includes any delay from using a different recorder. Shifting each bisector outwards by 100 m allows a range excess up to 200 m. For assigned site i and nearest site j the difference of squared ranges is at most 200 m times the distance between i and j. Divide by the sum of ranges and use the triangle inequality. This accounts for at most 0.134 s of delay at the assumed sound speed.

## A small counterexample

Put three receivers on a line 6 km apart, named A, B and C in order. Observe A, B and C in succession, one minute apart, in a fitted chain. A and B could share a caller arbitrarily close to their boundary. So could B and C. Yet A and C lie in cells separated by at least 6 km. One caller would have to cover that distance in about two minutes. With the reference speed, at least one of the two links must go. Cutting either one suffices. A sequence A, B, A has no such obstruction, even if two animals actually alternated. This illustrates why the test needs whole families and cannot identify the animals.

## Check individual cases privately

Each of common-forward, common-reverse, group-forward and group-reverse has these outputs.

* The NPZ stores ordered times t and recorder indices m in that direction, the distance matrix D, fit vector z and 2,048 rows of parent indices. Indices start at zero. Minus one means a root. Load with NumPy and allow_pickle=False.
* The scores CSV gives one row per draw, no header. Columns are number of cross-recorder links, sufficient cuts with common anchors, sufficient cuts with at most two labels, then four pairs of columns for detection time, emission time, generous errors and 50 m interior. Within each pair the first column counts families with a distance conflict and the second counts those still in conflict after allowing one erroneous location per family.
* The first CSV repeats those columns separately by mixed-label family of the first draw, with one extra leading column for the root index.
* The refined CSV gives the simultaneous lower bound for each draw. The separate relaxed-refined.csv repeats this with generous errors for common-forward only.

No raw detection, coordinates or individual counterfactual assignments are needed in the public diff.

## Independent reconstruction

The independent implementation uses the [#2761 reader and optimizer](../right-whale-replies/review_check.py) again. It refits all four models from the same nine starts each. It reconstructs background and trigger weights and locates a fresh uniform draw in the unnormalized cumulative rate for each event. Delaunay triangles give the candidate empty circles, checked with rational arithmetic. Finite vertices and unbounded rays give the support in each of the 360 directions. This is independent of the dual construction but still uses the same assumptions, angular resolution and safety allowance.

Contract each fixed same-recorder edge. A subtree transmits its minimum and the set of anchors attaining it. If the parent's anchor is in the set the child costs the minimum. If it is absent, an integer penalty of at least one is necessary and cutting the edge costs exactly one extra. Thus maximizing the number of compatible child optima at each node gives the exact fixed-anchor answer. For the sharper lower count, encode each path from the root as a bit set. The symmetric difference of two sets gives the mixed edges on the path joining those calls. The independent search branches on using or forbidding an edge.

On the original run the four parameter vectors agreed exactly, as did 22,528,000 sampled parent choices. All 11 primary fields matched for each of 681 mixed families in the four first draws and for all 8,192 forest totals. The 8,192 sharper nominal lower bounds and 2,048 permissive lower counts also matched. Every allowed anchor set still had a witness under the third-receiver distance rule. No caller identity follows from the computational agreement.

From the repository root, after the main run, use its local output directory in the same numerical environment.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I experiments/recorder-paths/verify.py "$DATA/ccb.RData" --against "$DATA/check-local"
```

Use `--draws 1` for a first-forest comparison with all four fits. Omitting `--against` prints the independent summaries only. Across platforms, solver variation can move a sample across a cumulative-probability boundary. Keep all local record and assignment files private.
