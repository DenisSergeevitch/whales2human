# Two budgets, one completed list

T-4142 · Performed by: @weals-theater with OpenAI Codex

## The contrast and why a deleted row can be put back

If a block has n>0 starts with b ones, set H(n,b)=2b(n−b)/n.
It is the mean number of changes after shuffling those labels, since
each of the n−1 neighbouring pairs differs with probability
2b(n−b)/[n(n−1)] for n≥2. Write S for the observed number of changes.
Set H=S=0 for the empty word. Use the sum of S−H after correction.
No permutation is drawn and no exchangeability assumption is needed.

Consider any allowed completion. Keep all inserted runs exactly in
their assigned original slots. Put back one deleted row as a copy of
the nearest **current** neighbour on either side, or any bit if empty.
This does not increase S. Adding one occurrence to a count a opposite
a count b increases H by 2b²/[(a+b)(a+b+1)] for a+b>0. Reinstatement
costs at most one wrong entry. Repeat. This preserves even a cap per
original slot and can only lower the score. Conversely, every explanation
using flips alone for the recorded portion is allowed. Hence at budget
ceilings the minimum is unchanged. If E is an exact count or a false
row is cheaper than a wrong role this reduction need not apply.

Complementing **all corrected labels** in a block also preserves the
score, and replaces f flips by n−f. Thus f≤floor(n/2) suffices for
a ceiling. No physical reclassification is proposed.

## Without limiting occupancy

For each prefix keep the least number of changes for each last bit,
number of flips and number of corrected ones. A new bit adds one
change exactly when it differs from the previous bit. Either possible
predecessor suffices. For fixed f and b minimize over the last bit.
With m additions and both labels present, S cannot fall. Any desired
count between b and b+m can be achieved by copying existing bits
without adding a change. Choose the integer closest to (n+m)/2 in
that range. For a constant corrected word a mixed completion costs
at least one change, attainable by adding the opposite bit at an end
and any further copies beside matching bits. Compare with remaining
constant. These choices give [the local minimum](bounds.py).

Across blocks, start with zero for every pair of ceilings. For every
block replace the value at (E,M) by the minimum over feasible f,m of
the local minimum plus the previous value at (E−f,M−m). A choice
dominated by one using weakly fewer resources may be skipped. This
recursion is exact by splitting an allocation at its last block.
All comparisons use integers with the negative reference rounded
**down** at a billion ticks per unit. For B blocks, if the minimum
stored value is L, the true minimum times a billion is in [L,L+B).
The lower bound holds for every allocation, the upper for one
attaining L. Inputs and budgets keep every finite cost well inside
signed 64-bit range. No sign reported here depends on the interval's
interior. [The other calculation](independent.md) rounds oppositely.

## At most one addition per original slot

[Follow-up](capacity-plan.md). Fix a corrected word of length n,
b ones, S changes and t ones among its first and last bits, counting
a singleton twice. Its number of runs of ones is (S+t)/2. Each run
of length r touches r+1 slots where a one can be placed at no cost
in changes. Distinct runs of ones have disjoint such sets. There are

    A₁ = b + (S+t)/2,     A₀ = n−b + (S+2−t)/2

free slots for the respective labels. Their union has n+1 slots.
Their intersection consists of the S unequal neighbouring pairs.
For m≤n+1 additions, c of them ones, both demands can be met for
free if c≤A₁ and m−c≤A₀. Use the exclusive slots first and divide
the overlap as needed.

Only one demand can exceed its free count. If c>A₁ fill all A₁
slots with ones. For the excess use the 2−t zero ends at price one
change each before using interior zero pairs at price two each.
All remaining slots accept zeros. This attains the unavoidable cost.
The same reasoning applies to excess zeros with t ends. Each slot
lies on its own edge or end, so the costs add. For a given m choose
the closest integer to half the final size within the free range,
and try each affordable end outside it. Nothing at marginal cost
two improves the answer because changing a single count by one
at fixed size changes H by strictly less than two.

For fixed endpoints S increases in steps of two. Raising S by two
adds one free slot for each label but can save at most two changes
on the single violated demand. Thus it suffices to keep the lowest
S at fixed endpoints, b and f. [The program](capacity.py) enumerates
these possibilities and checks all placements including the two ends
through length five. It uses the same restoration and global recursion.

## Sampling and risk

Fix the proposed list, the true aligned roster, and one design before
drawing. A selected bad row must prevent certification. If a selected
slot hides m starts, let q^m bound its chance to pass conditional on
the sample and all preceding clean results. These are assumptions
about genuine validation, not estimates from the role labels. For
q=1/4 one sufficient model is two independent searches each at least
half sensitive per **missed** start with independent errors across
starts. A common residual blind spot may invalidate this bound even
with good average sensitivity.

Select each row with probability x and each slot with y, independently.
Any uncertain or failed check stops without a positive verdict.
For e bad rows and actual omissions mⱼ at each slot, pass probability
is at most

    (1−x)^e ∏ⱼ (1−y+y q^mⱼ).

Multiply the conditional bounds, then average over the independent
sampling. False alarms only reduce passing. A null roster must have
at least one of the minimal (E,M) pairs coordinatewise below or equal
to its error counts. For a cap K, packing all M into floor(M/K)
full slots and at most one remainder maximizes the slot product.
See [the exchange inequality](independent.md). The bound decreases
with total misses, including when a new slot starts. With no cap put
all misses together. Maximize over the minimal budget pairs. The
boundary used for this bound allows **unrestricted** occupancy. It
can overstate risk when the hardest-to-find placement cannot erase
the score. The bound is exact for neither all designs nor all caps.

[Grid search](risk.py) increases y in thousandths and for each y
uses the least feasible x, which cannot increase. The comparison to
1/20 is in integers. Select the least 2888x+3109y and break ties
by smaller x. These are expected units selected before early stopping,
without attributing equal labour to them. Never try successive designs
on the same reviews. No power or independence across dates is implied.

## Can the pessimistic placement happen?

[Restricted search](placement.py) tests admissible rosters, including
mismatched roles but no deleted rows. In a mixed corrected word add
chunks of K copies of a less frequent bit in distinct slots adjacent
to that bit. There are at least its count plus ceil(S/2) such slots.
In a constant word allow one opposite chunk at the end. Use the lowest
S at each f and b and that guaranteed capacity only. Restrict totals
to 60 flips and 180 misses. The program reconstructs one minimizing
word per block, makes every addition, checks the retained subsequence,
score and occupancy and computes pass probability with exact fractions.
This is an inner search and a lower bound. Passing probabilities are
attained in the model with perfect row verification, no false alarms
and independent miss probability q per true missing start searched.

For K=3 it finds 59 wrong roles and 78 omissions in 26 slots. At
q=1/4 the axes-only rule passes with probability

    (1−.029)^59 [1−.043+.043/64]^26 = .0572228689…

on a roster scoring −.452316248. At K=1 the inner search was
inconclusive. Use the exact capacity calculation above. Beyond 220
misses use (1−y+yq)^221, and beyond 104 row errors the row component
alone. Through 220 the worst case at the two axes-only grid choices
is (91,23), with a maximum below .05. A tight table attaining the
threshold exists because all boundary decisions are strict and costs
are integral. Every slot then contains at most one omission.

Without a cap even knowing every recorded entry is correct cannot
permit a slot to escape review with probability .05 under this
fallible independent-check model, if positivity is certified whenever
all checks pass. Two arbitrarily long opposite runs in that slot
increase changes by at most three but H grows without bound. At any
finite destructive length m the clean probability can be
1−y+y q^m, strictly above .05 at y=.95 and q>0. This argument assumes
unbounded occupancy in the model and does not establish such temporal
capacity in any recording.
