# Counting feasible insertions

T-4286 · [Initial plan](plan.md) · [Ends](edges-plan.md) ·
[Later concentration test](concentration-plan.md) · [Results](README.md)

## Room in a gap

The unit is the arrival time at one recorder. Positions on different
permanent runs are independent in these calculations. After an
original start let f be the time until **all** listed tails seen so
far in that run end, plus 2 ms. In the additional-voice version,
a zero's tail counts as zero, still keeping 2 ms after each start.
Write w = d + 2 ms for the time occupied by a new call and its
clearance. For a gap G, packing m positive additions between its
endpoints needs

    f + m w ≤ G.

Thus room is max(0, floor((G−f)/w)). To connect the endpoints into
one block also require m ≥ ceil(G/10)−1. These conditions suffice.
The m+1 spacings have lower bounds f,w,…,w and upper bounds 10 s.
All the lower bounds here are below 10. Distribute the slack up to
these upper bounds. With m=0 only the ten-second test applies.

An unjoined gap can leave room on each side under Ends. Each reserve
has width R ≤ (G−10)/2. At the end of a block take room as
max(0,floor((R−f)/w)), at the beginning as floor(R/w).
No start from the left-hand reserve can reach its right edge since
its whole padded interval has to fit. The break therefore remains
strictly over ten seconds. All tails are shorter than 10 s here, so
a left-side listed call cannot block a reserve on the other side.
At an outer edge of a permanent run R=10 s. These reserves are
model choices. Nothing in the table certifies their coverage.
[geometry.py](geometry.py) computes the capacities. [witness.py](witness.py)
constructs actual times, checks preceding obstacles and following
marks directly, rebuilds blocks and recomputes unrounded scores.

## From capacities to switch costs

Group consecutive original blocks of a permanent run. Each internal
slot has minimum h and maximum c as above. An end has h=0. Between
equal listed labels b, all additions may have label b for no extra
change. Allowing the other label costs two changes if used. Place
the other label in a single run to attain that price. At an end
with adjacent label b the corresponding price is one. Between
opposite labels any composition has no *extra* cost by ordering
the additions from one label to the other.

Call a slot locked at b until this price is paid. Denote the sums
of h and c over the locked slots by H₀,C₀,H₁,C₁, and the sums over
the flexible slots by Hf,Cf. When total m is between the sums of
all minima and all maxima, the possible number y of added ones is
the integer interval

    max(H₁, m−C₀−Cf) ≤ y ≤ min(m−H₀, C₁+Cf).

Necessity follows by counting. To attain such a y, first satisfy
every minimum. Allocate extras to locked slots up to the target
totals and their room. If the flexible slots cannot take the rest,
either the total exceeds capacity or one label exceeds its available
capacity, both excluded by the bounds. Assign the remaining labels
to the flexible slots. If a release was unnecessary, the same word
is also available for its actual lower price.

Releasing a zero slot raises only the upper bound. Releasing a one
slot lowers only the lower bound. For y above the initial interval
it suffices to release zeros, and for y below it suffices to release
ones. For each side [solver.py](solver.py) tracks release price and
sums of released minima and capacities. A state with at least the
same two sums and no larger price dominates another. At each price
try the feasible corrected count nearest half the corrected total,
which maximizes 2ab/(a+b).

For each suffix of a run and each remaining budget, try every first
group and every admissible local number of insertions, then add
the best suffix score. Concatenating runs keeps their mandatory
breaks. Skipping the pieces of a date gives the deletion test.
Budgets are ceilings. Round each local score up in units of 10⁻⁹
by exact integer division. Every path has at most as many groups
as original blocks, so a rounded minimum at least that many units
above zero certifies positivity. A rounded nonpositive value
certifies failure. No sign was unresolved. We also rescore selected
solutions with fractions. Clipping any capacity at the total budget
has no effect. All score products fit signed 64-bit integers here.

## A necessary run of one opposite label

The following two lower bounds apply to **all** corrections in
[#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238),
including arbitrary placement, infinite capacity and wholly hidden
blocks. The only new constraint is this one.

If one corrected block contains the entire visible part of one
permanent run, all its visible labels are equal and it has exactly
one switch, allow at most K inserted labels of the opposite kind
there. With exactly one switch all those opposite labels have to be
contiguous, on a single side of the visible span. Nothing is capped
in other blocks. We minimize under this constraint. If even a
relaxation has strictly positive minimum, every failing correction
requires such a run of at least K+1 opposite labels.

### First bound from the required bridges

[concentration.py](concentration.py) uses no finite-slot optimizer.
For each candidate group, count switches in the concatenated
visible labels. A compulsory bridge of h additions between identical
endpoints forces h of that label unless two extra switches are
paid. With 2j extra switches, at most j such bridges are released.
To relax an upper or lower bound on y, subtract the j largest
requirements on the obstructing side. Try the corrected balance
nearest half in every resulting interval.

A group with only one visible label requires separate treatment.
With zero switches all added labels are the same. With one switch
all mandatory bridges keep the original label. Only additional
positions can take the opposite label, limited to K if the group
spans the entire visible run. At two or more switches use the
bridge bound above without a cap. Even if there are no mandatory
bridges, grant every composition for two switches. These categories
include every possible correction, occasionally granting more.

Wholly hidden blocks with m total additions can earn no less than

    min(0, 1−2 floor(m/2) ceil(m/2)/m)

for m>0. A mixed block costs at least one switch. Pooling the
counts cannot lower the reference, by Cauchy–Schwarz applied to
2ab/(a+b) = (a+b)/2 − (a−b)²/(2(a+b)). If all blocks are constant
the score is zero. This bound from #4238 is nonincreasing in m.
Allow that value for every residual budget before combining runs.
Compute over prefixes with local scores rounded **down** in units
of 10⁻⁹. A positive value is a lower certificate.

### Second bound by moving the additions

[relocate.py](relocate.py) reads the original CSV and register
separately. Use unlimited internal capacities, unlimited ends at
unjoined long gaps, but **cap all additions at each outer edge**
of a permanent run at K. Give even a lone visible row an imaginary
internal slot between two copies of its own label, charging two
switches for using the opposite label. This extra slot affects
only the allocation of additions. The one visible row still enters
the count exactly once.

At first sight this caps too many corrections. The following
relocations show that every correction respecting the proposition
admits a relaxed allocation with the same counts and no higher cost.

* If the visible group contains both labels, remove its end
  additions and place each next to a visible copy of the same
  label in an internal slot. This does not add a switch.
* For a constant visible group covering only part of a run,
  at least one end at an unjoined long gap is unlimited. Combine
  both end sequences there, placing matching labels against the
  visible label. This costs at most one switch and only if a switch
  at an end was already present.
* For a whole constant visible run, if the corrected block has
  zero or one switch, move all matching end additions to internal
  slots. At most K opposite additions remain, all at the same end.
  If there are at least two switches, remove both end sequences.
  If the opposite label already occurs internally, put opposite
  additions next to it and matching ones next to the original label.
  Otherwise put all opposite additions together inside a single
  slot for at most two switches, covered by the original cost.
  The imaginary internal slot handles a singleton.

The moves never remove an obligatory bridge start. This is a
count relaxation, with no claim that the imaginary slot is real.
Apply the finite-slot recurrence to these capacities, deduct its
maximum rounding error and grant every unused addition a score of
−1/2, even more generous than the first bound for wholly hidden
blocks. The two positive certificates agree on the necessity of
the prefix or suffix. Actual timed schedules establish attainability
at the next K, checked by counting those opposite runs directly.
Neither bound requires identifying the edge in advance.
