# Certificates for the selected samples

[T-4120](../../theories/current/selective-merges.md) · [results](README.md)
· [first plan](plan.md) · [mixture plan](mixture.md)

## 1. Choosing a pure sample without replacement

Write d(i,j) for the largest ratio of corresponding tail intervals,
always taking the larger divided by the smaller. On the diagonal
and for prohibited comparisons use infinity. For a selected sample
the statistic S is the median of the log nearest ratios. For size
2r this means exp(2S) is the product of the rth and (r+1)th nearest
ratios in sorted order. For size 2r+1 it is the square of the
(r+1)th. All decisions use integers and fractions before taking logs.

**Lemma.** For any symmetric distance table and 2 ≤ k ≤ pool size,
the best achievable S over arbitrary k-subsets equals the median of
the logs of the k smallest full-pool nearest ratios.

*Lower bound.* Removing candidates cannot improve anyone's nearest
ratio. Even before removing neighbours, no k picked values can beat
the first k sorted values at any rank.

*Construction.* Write h=floor(k/2)+1. Pick a pair attaining the
global minimum, ordering it first in any tie. Both attain the first
two ranks. Pick the next h−2 in the full-pool nearest order. Give
each of these one of its full-pool nearest neighbours as well. This
uses at most 2h−2 ≤ k distinct items. Fill to k arbitrarily. Each
of the first h has its original nearest value, enough to attain the
bound for both central ranks. This proof works with arbitrary ties
and without any triangle inequality.

[choose.py](choose.py) checks the result by exhaustive subset search
for every symmetric table with off-diagonal entries 1 and 2, on
two through five vertices, at all sample sizes. The count of 4,306
checks counts tables times admissible sizes.

**Scarce sources.** With a resource limit, forbid each comparison
that uses a shared component. The lemma gives a lower bound since
incompatible rows might still be selected together. In **these**
pools a direct check yields a complete certificate. The constructed
first h rows and their neighbours share no resource. Adding rows in
pool order while skipping conflicts succeeds to k, and recalculating
on the selected rows gives the lower bound. If either check failed,
the program would stop. These outcomes do not justify assuming
greedy selection works on another catalogue. Requiring date totals
makes every pure construction fail earlier on supply.

## 2. Selecting a mixture

Now some allowed items are the original observed targets. A cost
of one marks each original row, with zero cost for a constructed
merger. Keep the desired quotas, if any. In the comparison graph,
a selected vertex is **covered** at a threshold when a selected
neighbour is within it. Let W be the observed central product.

For an odd sample, cover at least (n+1)/2 vertices on edges of
squared ratio at most W. For an even sample of size 2r, try every
edge ratio l with l² ≤ W. Cover at least r at l, and r+1 at W/l.
These are necessary and sufficient. In the forward direction use
the actual rth ratio as l. In the reverse direction the two central
ratios are bounded by l and W/l. An isolated selected vertex counts
as infinite.

[mixture.py](mixture.py) branches on which eligible edges supply
the lower coverage. It can stop adding such edges on reaching r+1.
At exactly r for an even sample, try each higher-threshold edge
that adds at least one endpoint. A valid sample contains some such
witness. Complete the selected endpoints to quotas with the cheapest
remaining rows. If the completion has a resource conflict, branch
on forbidding each of the two conflicting items in turn, retaining
all mandatory endpoints. Every valid solution must forgo at least
one. Lower bounds from remaining positions, original costs and quota
excess only prune branches unable to improve the best witness.
All returned sets pass a direct check of cost, quotas, components
and the original median.

## 3. A second exclusion certificate

[verify.py](verify.py) works in the **larger** pool before the
2 ms filter. For each policy it tests every cheaper set of originals
that could meet the quotas even with unrestricted use of the
candidate stock up to one copy per entry. Fix such a set. Grant
every merger in a stratum with space left, simultaneously. Compute
each possible item's best neighbour, excluding conflicting pairs
from the comparisons. Within each stratum keep the requisite
number of smallest optimistic merger scores, plus all the fixed
original scores. The resulting median is a lower bound since a
legal subset cannot improve any nearest ratio and must meet those
same quotas. Scores with ratio above W can be replaced by infinity
when testing feasibility because every finite ratio is at least 1.

That optimistic median already exceeds the target for each cheaper
set. This independently certifies minimality for both pools because
the same minima are attained in the filtered one.

| Sample | No quota | Date | Date × seven or longer | Date × exact count |
| --- | ---: | ---: | ---: | ---: |
| S01 full | 4,526 | 1,574 | 4 | 256 |
| S19A full | 4,090 | 1,464 | 0 | 75 |
| Each reduced sample | 794 | 631 | 203 | 3 |

Entries count cheaper original sets tested. Zero means supply alone
proves the lower bound. The two S01 target filters yield the same
sets of sharp and mild hits. Rechecking them would count the same
evidence twice.

## 4. Two independent sources at arbitrary offset

On seven marked times there are 56 partitions with two or more
marks per side, counting each unordered partition once. For each,
compare successive differences **within** a side with the prefix
intervals of a donor. The first mark can shift freely. The two
assigned vectors need distinct donor components. This constrains
each gap separately and allows truncation. It need not describe
any two completed calls in the archive.

[parts.py](parts.py) indexes donors by opening gap. For a given
partition only the two closest distinct resources per side can be
needed, as one assignment on the other side can forbid at most
one resource. It rounds the required ratio **up** to integer
hundredths to compare against the six specified factors, so equality
is accepted and no tolerance is widened. [verify.py](verify.py)
instead fixes the final mark to break symmetry, intersects donor
sets separately for each needed gap with integer bounds and checks
for distinct resources. This includes arbitrary interleavings. It
does not reconstruct unobserved clicks or validate the assignments.
