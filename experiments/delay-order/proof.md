# Why the delay limits are sharp

T-4283 · [Models and inputs](plan.md) · [Results](README.md) ·
[Strict-order follow-up](strict-plan.md)

Write t for a listed time, d for its unknown delay, e=t−d for
the corrected time. Let x be the increasing times of ones and y
those of zeros, within one fixed block. Every calculation uses
exact rational arithmetic or integer ticks of 1/1,490,000 s.
The input TsTo values are all multiples of 149 ticks. Thus both
their differences and the motion allowance below are integral.

## Independent delays

In A the possible times fill [t−D,t]. In P the ones have singleton
intervals. In each original label both endpoints increase. If two
rows with the same original label are placed out of order, exchanging
their times is feasible by those endpoint inequalities. In the joint
test exchange their final labels along with the times. This preserves
the final word and the number of errors. Repeating leaves each stream
in original order, also for strict interleavings.

After consuming a prefix of each stream, take either next row provided
its left endpoint is no larger than the other stream's first remaining
right endpoint. A larger value would leave a predecessor behind.
For sufficiency, set each chosen time to its earliest possible value
no earlier than its predecessor. This is the running maximum of left
endpoints, bounded by the current right endpoint because every earlier
choice passed the test. The optimum over prefixes and last label thus
gives the exact minimum. [bounds.py](bounds.py) also checks an
attaining order this way.

The only order changes as D increases occur at opposite-label time
differences (absolute in A, nonnegative y−x in P). In strict time
require all earlier left endpoints strictly below later right endpoints.
For each i < j choose a common positive ε with (j−i)ε no larger than
the available slack. The same earliest placement forcing ε between
neighbors then fits. Thus at a positive integer threshold
in ticks the strict version uses the same comparisons as one tick
below under weak ordering. A common time for all clocks would shift
every row equally and leave the order unchanged.

## One moving source or one constant delay

In M the allowed delay change between successive zeros is at most
R=2Δy/149. Set R=0 in C. Both preserve the strict internal order of
zeros. A bin k for the j-th zero means exactly k ones precede it.
With ones numbered from 1 to a, intersect [0,D] with

    y_j − x_(k+1) ≤ d_j ≤ y_j − x_k.

Omit the lower bound above when k=a and the upper when k=0. For a
fixed bin sequence, the possible current delays form the preceding
interval enlarged by R on each side and intersected with these new
bounds. This is exact in both directions. Retain the union of such
intervals for each last bin and switch cost, merging only overlaps.
Bins are nondecreasing. Each distinct occupied bin forms one run of
zeros, worth two changes except for one deduction at each end
occupied by zeros. A constant-label block gives zero. Backtracking
through the retained intervals reconstructs an admissible sequence.

For a feasible bin sequence, let L be the largest of zero and its
lower bounds. Clipping every delay to at most L keeps all bin
inequalities and cannot increase a difference. Thus this same
sequence is feasible at D=L. The panel needs only the largest L
across its blocks. Searching the finite list of nonnegative y−x
differences therefore suffices, including isolated feasible ties.
For each model the best attainable count is nonincreasing in D.
We check the first failure and preceding candidate, including
an independent solver at both candidates and the planned test scale.

## Strict endpoints and a separate check

For bin lower bounds lᵢ (including zero), put

    mⱼ = maxᵢ (lᵢ − distance(i,j)),

where distance is the sum of motion allowances between the two
indices. Every feasible vector dominates m. The vector m satisfies
all lower bounds and motion constraints by the triangle inequality.
Thus check it against each upper bound. [check.py](check.py) uses
this observation in reverse. For each row try all values of mⱼ
obtainable from *any* candidate lower bound, including zero. A
shortest path among these values and compatible bins gives a second
solver for the weak problem. An A/P check instead enumerates bins
between ones using the corresponding pairwise time limits.

Equivalently each lower bound at i must be at most each upper
bound at j plus the distance. For strict order the comparison is
strict if either bin endpoint is open. The delay bounds 0 and D
remain closed. At a candidate D or half a tick above it all finite
positive slacks are at least half a tick. Moving every open endpoint
inward by a quarter tick therefore gives an equivalent closed
problem. Conversely these closed bounds imply the strict ones.
This explains the factor four and gap of one in the code. A choice
of bins feasible under strict ordering stays feasible at every D
strictly above its largest lower bound, since the only comparison
that changes uses D as an upper bound. Test half a tick to the right
of each candidate for the infimum. A strictly ordered finite solution
at positive D also survives a sufficiently small reduction of D by
clipping. Thus a positive strict infimum cannot itself be attained.

## Simultaneous role errors

For A, [mixed.py](mixed.py) tries both corrected labels at each
admissible prefix extension. Store the least changes and a witness
indexed by lengths of the two prefixes, last corrected label, count
of corrected ones and error count. At a fixed state any suffix
gives equal future costs. Subtract the new reference for the final
counts and minimize by error budget. Combine block tables by adding
errors and excesses, retaining the best value at each useful budget.
The original counts give the zero-error option. Setting every label
to zero always gives a finite upper limit.

For an independent lower bound at budget B, choose any λ ≥ 0.
Minimize S−U+λe in each block with no budget and subtract λB from
the sum. This is a lower bound because every correction with e total
errors ≤ B pays at most λB. [duality.py](duality.py) computes these
minima independently. A prefix is allowed when each selected row's
earliest time precedes or equals every unselected latest time.
Within each stream this follows from its order. Across streams just
compare the last included row with the first excluded row each way.
Use this condition on every prefix. We chose the prices after seeing
the thresholds, solely to certify them. The 54/25 price at 0 and
0.02 s, and 7/3 at 0.2 s, give positive lower bounds with one
fewer error in every case. The witnesses certify the other side.

## Ten-second cuts

For a common delay on a permanent run, the order or the ten-second
cuts can change only at y−x or y−x ± 10 s. Evaluate 0, D, every
interior breakpoint and one midpoint per open interval. With
D < 10 s the order cannot cross an original long gap. A split
or join may still change the groups on either side. At any tie
there is one row of each label. Minimize changes over both orders
by retaining the last label. Ties cannot affect the membership of
a rebuilt block. [rebuild.py](rebuild.py) recomputes both references
and, for equal minima, reports a solution with the fewest changed
boundaries and then the fewest joins.
