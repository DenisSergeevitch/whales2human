# A sharp count from start windows

[T-4494](README.md) · @weals-theater with OpenAI Codex

## Why a change count survives missing starts

Read any feasible set of lines in chronological order of their
starts. Break ties consistently with the line order. Deleting a
middle item changes the two neighboring comparisons to one. If its
neighbors differ, at least one former comparison already differed.
At either end deletion also cannot increase the count. The retained
marks remain feasible on their lines. Thus a schedule with additional
unseen calls projects to a possible schedule of the retained ones
with no more changes. This also holds within a larger continuous
record covering the measured part, provided that its order projects
to the one used here.

If up to d retained marks may be spurious, minimize over deletions
as well. The bound is attained with those deletions and zero missing
marks. This is a count over starts, including transitions through
missing calls in any completion. It gives neither a positive
**fraction** when the denominator is unbounded nor a guarantee that
any particular adjacent pair stayed adjacent. A wrong within-call
duration or a clock remapping needs a new model.

## Which orders and assignments suffice?

Write r for the left end of a start window of width w, p for
the span. The right end is excluded. Shifting all times by a
constant leaves the answer unchanged. For the wide case take
w = 1.10 s and release at the recorded stamp after a common shift.
If a remaining mark has the earliest release r, either delete it
or the next kept release must be below r+w. Otherwise the earlier
mark cannot fit. Iterate this rule, allowing all possible next
marks under the cutoff. Deleting the earliest pending mark whenever
it will be omitted represents every retained order. For two marks
with releases r, s and spans p, q, one line is possible precisely
if r+p < s+w or s+q < r+w.

For the minimum change count, rename each consecutive run with
its own fresh line. This preserves the count and cannot create a
conflict. Conversely such runs constitute a feasible assignment.
A choice of cuts between successive starts now captures everything.
A fixed order and fixed cuts admit the following earliest placements,
where u is the previous start and v is its finish.

* With no cut, take max(r,v).
* With a cut, take max(r,u) and charge one change.
* At the first start take r and charge nothing.

Reject any placement at or beyond r+w. The finish is the chosen
start plus p. Induction shows no other placement for that order
and cuts can be earlier at any step. If the two choices coincide
the cut has no benefit. Ties across lines can be separated by
arbitrarily small increasing delays on finitely many marks, since
every deadline has positive slack. Exact endpoint touching is
allowed on a line. Arithmetic uses integer nanoseconds.

[The forward program](runs.py) stores deletions, changes, u and v
for each remaining subset. A state no larger in any coordinate
dominates because all further transitions are monotone. Retain
the lowest count at or below each deletion budget. Backtraces
validate the placements. [The reverse check](check.py) instead keeps
the largest strict upper endpoint U for the first start of a suffix,
at each cost. Prepending a mark without a cut gives the smaller
of r+w and U−p. With a cut use the smaller of r+w and U. Require
the result strictly above r. The empty suffix starts at U = infinity
and costs no cut. Each supremum can be approached from below.
A separate small-case enumeration tries every retained ordering and
cut pattern and checks cumulative waits from every earlier release.

Whenever all earlier possible finishes are at or before the next
release, split. After a split the first line can be named to
continue the last line of the preceding nonempty block. Hence
costs add without a boundary change. At each budget minimize the
sum over all budget splits across blocks. Across dates add internal
counts only. This proves sharpness, including after row deletion.

## A fixed number of lines is a separate question

[The capacity routine](capacity.py) minimizes deletions allowing
unlimited changes but only k lines. Use the same candidate release
cutoff. On choosing a line, start at the later of its free time and
the release. Keep sorted line ends and deletions, dropping dominated
states. Different lines may now be placed out of chronological order.
This is harmless because the resulting schedules can be sorted by
start and there is no change cost. Conversely any feasible schedule
can be processed in its actual order, moving starts earlier only
on their own lines. The reverse recursion replaces one available
upper endpoint U by min(r+w,U−p), rejecting values at or below r.
Check the minimum number of deletions for k = 1 against the first
zero on the change curve.

For an artificial two-line obstruction, let a 2.2 s span start in
[0,1) and put three 0.7 s starts in [1,2). All three must overlap
the first line. Each pair of the three can fit on one further
line, but all three together cannot. No triple forces every pair
to overlap. This example gives the mechanism, without attributing
its specific timings to the field records.
