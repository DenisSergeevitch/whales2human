## Exactly how many cycles the counts alone force (post hoc)

Here is a construction for any simple receiver cycle showing that the
lower bound in the summary test is best possible **if only row sizes
and one-to-one pair counts are given**. It makes no promises about the
recorded times, ordering of the marks, or other links off the cycle.

Write nᵢ for row size and kᵢ for the quota linking row i to the next.
Require 0 ≤ kᵢ ≤ min(nᵢ, nᵢ₊₁). Write dᵢ = nᵢ − kᵢ and P = Σ dᵢ.
Start a path at every mark in a largest row. Paths still going arrive at
distinct marks. At most dᵢ stop at row i, so at least

    q = max(0, max nᵢ − P)

must go all the way around. Each such path must return to its own mark
if no physical click can use two marks on the same receiver.

To attain q, first allocate q complete cycles. This is affordable on
every edge. Starting at a largest row, the first edge can carry its
size minus that row's deficit. At every successive row, the next edge
can carry at least the incoming quota minus that row's deficit. Thus
each quota is at least q. Subtract q from all sizes and quotas. The
deficits stay the same and every remaining size is at most P. If P is
zero, we are done.

Number P columns on a circle. Assign the remaining marks of the first
row to consecutive columns starting at zero. For each next row, advance
the start by dᵢ columns from the previous row's start, wrapping at P.
The starts come back to zero since all advances sum to P. Match the
last kᵢ − q remaining marks of row i to the first kᵢ − q of the next
row in order. Each pair uses one column. No row repeats a column.
And the dᵢ unmatched prefixes together visit every column once, so
every column has a break. There is no additional complete cycle.

This establishes sharpness for the **count** question only. It also
explains why even a very large lag residual need not refute a common
assignment when q is zero. Actual times or extra links can still rule
out every assignment.

If arbitrary timestamps may be invented without a prescribed order,
the residual test is also exact for that relaxed problem. On every
broken path choose one starting time and add the signed printed lags
along the path. On a complete cycle this works precisely when we can
bring their sum to zero. Each signed lag may be changed anywhere in
its interval, so the allowed sum spans the printed total plus or minus
the sum of all radii. Use the same adjusted lag on every copy of an
edge. Translate different components far apart to keep their times
distinct. Such invented times need bear no resemblance to a recording.
