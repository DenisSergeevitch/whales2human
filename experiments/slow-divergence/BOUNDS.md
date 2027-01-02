# Secondary check after the negative forecast

The independently rotated ceiling in the primary output is +0.0160238,
below 1/60. This bound allows different rotations of the same direction
for different partners. A single physical train cannot do that. The
rotation tail of 94/2000 also ignores that dependence. The three-click
sensitivity had a positive interval but worse forecast error. None
of these observations revises the vote.

For both activity thresholds, hold the roster, histories, controls and
each real target count fixed. Compute the largest possible D over one
circular shift per direction per file. Enumerate distinct rolls, fixing
the first by rotational symmetry. Also relax order completely and bound
the overlap of two sets of size a and b on six slots below by
max(0,a+b−6). Sum the resulting pairwise upper bounds, allowing partner
inconsistency. If this looser bound is below 1/60, even arbitrary
redistribution in time at those counts cannot reach the target.

Independently reselect the files and pairs and check the weekly scores
using exact integer counts. Rotate each direction once at each target
for all its partners together, 2000 times with Random(5721), in season,
file, real then control, listener CSV order (including unpaired rows).
Compare the observed statistic and both related tails. Compare mean
prevalence of active bins at real and control, in history and target,
with the same weights. Include the same histories, thresholds 2 and 3,
no new claims about animals or preregistered tests. This is a feasibility
check after seeing results.

## After the relaxed bound

The relaxed bound +0.0169401 is above 1/60. Resolve the remaining
gap by finding the exact maximum over arbitrary slot permutations
consistent across all partners. Minimize summed intersection on the
graph of qualifying pairs. Six slots can be relabeled in common so
fix one train to its first possible arrangement. Prune a partial
assignment only if its current excess above the pairwise minimum
already meets the best complete excess. Compare with exhaustive
enumeration on small graphs. Also count files under each threshold
where even the optimum cannot attain all the pair minima together.
This does not modify either forecast.
