# After seeing the primary bounds, before refining them

26 December 2026. The common forward fit's first lower count (one
incompatible pair per family, mean 23.724 of 268.413) and the first
construction (mean 28.126) straddle the 10% threshold. This motivated
the following post hoc test. Preserve the initial rule and its outcome.

Each incompatible pair inside a family forces at least one cut on its
unique path. Require this simultaneously for every such pair, keeping
all same-recorder edges. Represent a path as the set of its intervening
between-recorder edges. Keep one copy of sets that coincide, and drop
supersets of any retained constraint. Find the exact smallest number
of edges meeting all sets by branching on each possible edge of a
shortest remaining path. Delete the constraints covered by that edge,
recurse and take one plus the smallest returned count. Empty systems
cost zero. Verify on every common-forward first-draw family with at most
14 candidate edges by exhaustive subsets, and check that earlier lower
≤ refined lower ≤ constructive upper on each forest. Reuse all four fits
and all draws at the primary parameters, no sensitivity re-selection.
A mean lower minus .10 times links exceeding twice its Monte Carlo
standard error would exclude 90% retention in this conditional model.
Failure to exclude does not demonstrate feasibility. No change to the
primary test or a biological claim.
