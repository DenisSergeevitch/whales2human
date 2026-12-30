# T-4976 · Exact bounds for paired screens with missing labels

[Question and field illustration](../../theories/current/joint-errors.md) ·
[Initial plan](plan.md) · [Source log](../../SOURCES.md#s4976m)

Python 3.10+ standard library. Run from the repository root, without
optimization. No downloads or pre-existing data files.

```sh
python3 -IB experiments/joint-errors/examples.py
python3 -IB experiments/joint-errors/verify.py
```

Compare with [results.txt](results.txt) and [checks.txt](checks.txt).
The first command reproduces the example and two published aggregate
comparisons. The second scores all feasible assignments in 65,536
layouts with zero or one window in each of eight cells, 600 larger
layouts, and the 1,004 completions of the example. It checks attained
bounds, possible zero denominators, and a turn with a very large count.
The ninth cell cannot affect these four scores. Its total still matters
for coverage.

## How to apply this to another census

Choose windows before running either detector. Count windows where
both are silent, and keep a negative decision separate from a decision
to abstain. A bare list of peaks cannot supply these counts.

In [bounds.py](bounds.py), pass a list or tuple of nine integer triples
`(total, verified signals, verified backgrounds)` in row-major order:
00, 01, 02, 10, 11, 12, 20, 21, 22. The first index is A, the second B.
Each index is 0 for background, 1 for signal, 2 for abstention.
Use explicit (0, 0, 0) only for cells known to be empty. Every window
must have a common binary truth in principle. An ambiguous reference
can remain unverified. Unknown membership of the census is a different
problem. Ground-truth counts are assumed correct where verified.

* `gain(cells)` returns the smallest and largest **A minus B** error
  fractions among their respective answered sets. With `shared=True`
  both use only windows answered by both.
* `harm(cells, 1)` returns bounds on **B minus A** miss fractions
  among answered signals. `harm(cells, 0)` does the same for false alarms
  among answered backgrounds. Repeat within each relevant condition.
* Each endpoint gives an exact fraction and one feasible vector of nine
  signal counts attaining it. These witnesses can differ between scores.
  A result of `None` means some completion has a zero denominator.
  Abstentions count towards coverage accounting but incur no error here.

To certify several strict inequalities for **every** completion, check
each adverse endpoint and require every score to be defined. Failure to
certify leaves open whether the actual labels would pass. The separate
ranges do not in general describe which score vectors are jointly
attainable. These are finite-census statements, without sampling error,
group uncertainty or a guarantee on future recordings. They assume no
extra constraints on the unverified labels, e.g. a known total prevalence.
Known extra constraints could narrow the ranges.

## Why the bounds are sharp

For overall error let A and B have a and b answers. If a window is
relabeled from background to signal, its change in the difference in
error fractions is

```text
g(i)/a - g(j)/b,   g(0) = +1, g(1) = -1, g(2) = 0.
```

This is independent of every other label. In each cell take the smaller
or larger endpoint contribution. The width is the sum of each absolute
coefficient times the number of unverified cases in that cell. Checking
one more label there reduces this width by the absolute coefficient,
whichever label is found. If each check costs the same, checking in
descending absolute coefficient order minimizes the remaining width for
any fixed budget **for this score**. Equal answer counts cancel shared
decisions. Different abstentions can still matter. The same proof applies
on the common set after excluding all abstentions and resetting a and b.

For a class-specific error, count members of that class instead of
signals. In each cell the count ranges from verified members to total
minus verified nonmembers. Check the two minimum possible denominators
first. Off the diagonal, adding a member to a cell where B errs or A
is correct can only increase B minus A error. Other off-diagonal cells
can only decrease it. These changes do not oppose one another within
a cell. Choose the appropriate endpoints, reversing for the minimum.

Let x and y be the class counts where both err and both are correct.
Suppose the remaining cells contribute a wrong of A total and b wrong
of B total, respectively. Then the difference is

```text
D(x,y) = (b+x)/(B+x+y) - (a+x)/(A+x+y).
```

For any fixed integer x+y this is affine in x. Each end of that feasible
integer segment lies on one of the four rectangle edges. It suffices to
search the edges, including interior points on them.

On a fixed-x edge D has form p/(P+u) − q/(Q+u) with nonnegative
numerators. On a fixed-y edge write each fraction as one minus its
correct fraction to get the same form. The sign of D(u+1) − D(u) is
the sign of

```text
q (P+u)(P+u+1) - p (Q+u)(Q+u+1).
```

The ratio of the two positive products is monotone. Both factors
(P+u)/(Q+u) and (P+u+1)/(Q+u+1) move the same way. Hence at most one
turn, with an adjacent tie possible. The code checks the endpoints and
uses binary search for that turn. All comparisons use exact rational
arithmetic. Each selected count vector is feasible by construction.
