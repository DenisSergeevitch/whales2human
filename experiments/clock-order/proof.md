# Which pairs can a common clock produce?

This proof expands the [plan](plan.md) to answer the converse as
well. It applies to **two repetitions at a time**, with complete
strictly ordered marks within each voice. The existence of a clock for
every pair need not give one set of templates for three repetitions.

For overlap p the latent times are

```
A_i = a_p + r_p x_i      B_j = b_p + s_p y_j
```

with x and y strictly increasing and r and s positive. In q keep the
templates and change the onsets. In the rigid model all scales are 1.
In the other model change each scale at will. In either case transform
the combined times by one strictly increasing function per overlap.
On finite lists this permits any assigned times with exactly the same
order, by piecewise linear interpolation and positive slopes outside
the data range. We allow each mark an absolute error δ.

## The test

A cell (i,j) is **plus** when A comes before B in p and after B in q.
It is **minus** when the reverse holds. Require both observed
separations strictly above 2δ. Look for two opposite signs on a
chain of increasing i and increasing j. For the second model require
three alternating signs on such a chain.

**Necessity.** Any two opposite signs have strictly ordered indices
in the same direction. Indeed, for a plus (i,j) and minus (k,l) with
i ≤ k, in p we have B_l before A_k and A_i before B_j. In q we have
B_j before A_i ≤ A_k before B_l, forcing j < l. Equality i = k
is impossible by p. Thus the A span contains the B span strictly in
p, and B contains A strictly in q. All four inequalities survive the
allowed errors. With increasing clocks these strict containments must
hold in latent time too.

For rigid templates this requires two opposite length inequalities.
With separate rates it requires

```
r_p / s_p > (y_l − y_j) / (x_k − x_i) > r_q / s_q .
```

A minus followed by a plus requires the reverse ordering of rate
ratios. Three alternating signs demand both at once.

## Converse for one direction

First suppose that all changes in order are of one sign, say B moves
later from p to q. Start with complete orders. For each j, place two
ends, start B_j in p and finish B_j in q, among **one** list of A's.
The finish is in the same or a later gap between A's. Include exterior
gaps. Within each gap put all starts in j order before all finishes
in j order. This interleaving respects both given orders.

We can give every resulting interval length one, retaining this whole
order. Place starts in turn. Each new start should follow the last
start and all previous finishes prescribed to precede it. It must
precede each previous finish prescribed to follow it. This open
interval is nonempty because the previous start already precedes
all those latter finishes. The new finish one unit later follows all
earlier finishes. Finally insert A's in the remaining gaps. This is a
rigid solution with only B translated. Swap p and q for the other
sign. When nothing changes, either construction works.

**Allowing error.** For this direction a forbidden cell would have
A definitely earlier than B in p but definitely later in q. Put all
A marks δ later and B marks δ earlier in p, breaking ties with B
first. In q move A earlier and B later, breaking ties with A first.
This minimizes the number of A's before each B in p and maximizes it
in q. With no forbidden cell the resulting complete orders have only
the allowed direction. Each order is attainable within δ plus an
arbitrarily small positive amount.

## Converse for two directions

Suppose both signs occur but there is no alternating triple.
Every plus precedes every minus on the index grid, or the reverse.
Indeed, each pair of unlike signs is strictly comparable as proved
above. If both orderings occur, reading the signs by increasing i
gives at least three alternating runs, hence a triple. Exchange p and
q if needed so the plus signs come first.

Let I be the greatest A index in a plus cell and J the greatest B
index in a plus cell. Cut off a common prefix of the first I A marks
and the first J B marks. No forced order in either observation
requires a suffix mark before a prefix mark. To check the boundary,
B_J is definitely earlier in q than some A with index at most I.
If any later A were definitely before B_J in p that would give a
larger plus. And A_I is definitely earlier in p than some B with
index at most J. If any later B were definitely before A_I in q
that too would give a larger plus. Within each role order is fixed.

Thus B moves earlier in the prefix and later in the suffix, with
unforced comparisons completed as in the one-direction construction.
Reverse both prefix orders. On each piece separately B can now move
one unit later with A fixed. Apply the function t ↦ 2ᵗ to these
latent coordinates. Reflect the prefix through zero to restore its
order. In both pieces A is fixed and B positions in q are twice
their positions in p. The prefix is negative and the suffix positive.
This gives **one** increasing template per role with B scaled by two.

We used only the absence of forced comparisons in the wrong direction
when joining the pieces. To see why this suffices, take any proposed
complete order of marks with observed times z₁,…,zₙ. If no earlier
entry exceeds a later one by more than 2δ, the running maximum of
zₖ − δ through position k lies within that entry's allowed interval.
Add strictly increasing positive offsets below any ε to obtain the
desired strict order within δ + ε. Use the interpolating clocks above.

## Consequence

For a chain take half the smallest absolute separation at its cells
in either repetition. The largest such value for a forbidden chain
(zero if none) is **exactly the infimum per-mark error** permitting
the corresponding two-overlap model. Below it the obstruction is
strict. Above it the constructions give a solution. Whether equality
itself suffices can depend on ties. The planned test counts only
strict obstructions. The infimum says nothing about their cause.
