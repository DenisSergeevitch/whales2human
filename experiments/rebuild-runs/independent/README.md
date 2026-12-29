# Independent threshold check and the effect of deleting rows

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[First plan](../plan.md) · [Later plan](../mixed-plan.md) · [Output](verified.txt)

**With up to 28 bad listed rows, 116 omissions preserve the sign and
117 can overturn it.** Without the largest date, at 16 bad rows the
corresponding numbers are 72 and 73. Both claims allow the partition
to change and the bad rows to include spurious reports.

| List | Rows allowed bad | Omissions | Best attained score | Lower bound with at least one actual deletion |
| --- | ---: | ---: | ---: | ---: |
| Full | 28 | 116 | +0.962816 | +1.824885 |
| Full | 28 | 117 | −0.119637 | +0.742432 |
| Reduced | 16 | 72 | +0.810215 | +1.365771 |
| Reduced | 16 | 73 | −0.248608 | +0.306947 |

Numbers displayed to six decimals. The lower bounds are calculated
before display rounding. At all four budgets the minimum of the bounds
over *all possible counts of deletions* is attained at zero deletions,
within the rounding enclosure below. Thus an actual deletion cannot
help at these four boundaries. This conclusion need not hold on
other rosters. Both full-list constructions join 20 gaps at a cost
of 21 mandatory starts. Both reduced-list constructions join six
gaps at a cost of six. The code reconstructs labels internally and
checks the sums as exact fractions.

## How to repeat

Use the original Assayag, Gero, Paradise and Diamant
[S19A](../../../SOURCES.md#s19a-retagged-deployment) CSV from
Dominica Sperm Whale Project recordings and the same register as
the first plan. From the repository root with Python 3.12.14 and
NumPy 2.3.5 set `csv` to the external file.

```sh
python3 -I -B experiments/rebuild-runs/independent "$csv" tools/encounters.csv
```

About 12 seconds on the test computer. No manual assignment, private
input, random seed or previous numerical output required. No lists of
individual starts are written. A separate Codex agent worked directly
from the plans. Both implementations reuse the observations.

## Pure omissions

[independent.py](independent.py) tries each possible final consecutive
group at every prefix. Each internal gap being joined has its own
minimum cost h. For each number of insertions above the sum of those
costs, minimize the local score. Then combine with the best prefix
at the remaining budget. A separate two-state calculation limits the
entire panel to at most one join. Never cross a permanent boundary.

At a gap with unequal end labels any mixture of the h mandatory
labels can be ordered with one switch, already counted when the two
listed pieces are concatenated. Equal ends force all h labels to
agree with them if there are no extra switches. Changing any positive
number of these labels costs at least two switches, and grouping the
opposite labels together attains two. To change a given total of
forced labels, use the longest eligible gaps first. This minimizes
the number charged. Additional labels can repeat available neighbors.
If an unavailable role must be added, a run at one end costs one
switch. Under a one-per-joined-gap cap, a singleton surrounded by
two such joins offers no spare position to repeat its label. The
calculation explicitly checks access. The diagnostic relaxation
waives the cost of changing mandatory labels, retaining the group
cost of placing free labels.

[examples.py](examples.py) independently recomputes the bridge costs
by assigning all possible numbers of ones to every compulsory gap.
It checks both sides of each pure threshold in the physical models.
With ordinary costs the pure omission thresholds are **195 and 115**,
versus 211 and 120 on the original partition. Waiving the label cost
can give spurious failures at 178 and 113.

A separate block of hidden starts can be moved to an endpoint of a
block containing a listed start. Retain its role counts, place the
role agreeing with that endpoint first if present and put the other
one last. This adds at most one switch if both roles are present.
For a constant hidden block use only the endpoint's role instead.
Its score then stays zero before merging. The shuffled expectation
`2ab/(a+b)` is superadditive in the count pair. For two blocks of
sizes n and m with fractions p and q of ones, its increase on joining
is `2nm(p-q)²/(n+m)`. Hence absorbing the hidden block need never
increase the score. Unjoined gaps have positive slack beyond ten
seconds, so any finite endpoint additions can fit without an
unwanted join. There is no minimum spacing requirement. The
correction cannot cross a permanent file boundary.

## Flips and omissions

[flips.py](flips.py) uses a second calculation. First place exactly
the compulsory count of unrestricted binary placeholders in each
joined gap. Sweep this expanded word. The state retains exact flips,
number of ones and terminal role. Changing the terminal role costs
one switch. A placeholder can take either role at zero flip cost.
A listed position costs one flip if its role changes. Keeping the
least switch count suffices at each state.

With no cap and f further insertions, a mixed expanded word can
repeat either existing role freely. For original absolute count
imbalance d on length n, the least possible final imbalance is

    max(d − f, (n + f) mod 2).

For a constant expanded word, compare remaining constant to gaining
both roles at the price of one switch. Conversely, removing all
insertions beyond the mandatory count cannot increase switches.
If this removal leaves a constant word but the final word is mixed,
there had to be at least one switch. Thus the local optimization is
sharp. This argument is specific to unlimited capacity.

Combine consecutive groups by the two upper budgets, discarding a
local option only if one with no higher cost on either budget has
no larger rounded score. With zero flips this reproduces every
computed pure-omission score at ordinary gap costs.

## Why deletions are covered

Let F(e,M) be the optimum for up to e flips and M omissions without
deletions. Reclassify any deleted row replaced at its exact time as a
retained or flipped row. This costs no more and uses one less omission.
If d actual deletions remain, restore those rows with their original
labels. Each restoration adds at most two switches, including where
it joins previously separate blocks. It never splits a surviving
block or reduces the total shuffled expectation, by superadditivity.
Thus a completion with up to E bad rows has score at least

    min over 0 ≤ d ≤ E of F(E−d,M) − 2d.

At d = 0, F itself is attainable. If the bound stays positive up to
the omission just before the first feasible failure by flips, we
know the threshold for the larger class exactly. That is what
happened on both lists.

## Numerical guarantee and adversarial checks

Each local score is rounded **up** to multiples of 10⁻¹² by integer
division on the subtracted term. For B original blocks any final
path has at most B groups. Therefore its error and the error on
the minimum are less than B × 10⁻¹², at most 2.21 × 10⁻¹⁰ here.
The same enclosure applies after subtracting the integer 2d and
minimizing over d. The score signs used above are outside this
enclosure. All nominal thresholds are first failures under upper
budgets. The selected paths check the negative direction directly.

Small tests enumerate 366,210 pure allocations and 318,100 with
role changes, and compare the restoration inequality on 16,306
deletion patterns, including 728 where the number of blocks
increases. Results concern sensitivity to hypothetical edits of
one recorded roster. They estimate neither error frequency nor
the number of animals.
