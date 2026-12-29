# Why the priority bounds are attainable

T-4501 · Performed by: @weals-theater with OpenAI Codex

## Center the score before optimizing

Write I for a set of candidate centers covering an outside time.
Within each stretch split possible positions at every window edge,
each center and the endpoints. Use intervals open on the left,
closed on the right, with an extra cell for the first tick. Within
a cell J, I is fixed and so is the signed weight s(J,k) for center
k in I. Let N be the observed number of outside times there and E
the expected number under the specified common rotation. Set
d(J) = N−E. For any one order, if k is highest in I the contribution
is exactly d(J)s(J,k). The same k wins under **every** placement.

This identity concerns expectations of **sums**. It needs no
independence between different outside times. A uniform random
order gives each of the |I| centers chance 1/|I|, so its expected
contribution uses their mean signed weight.

For continuous shifts on a circle of width W, E equals the mobile
count times the length in the circle divided by W. The fixed-end
comparison uses integer microseconds as ticks and the number of
landings in the cell over all legal shifts divided by their count.
Moving bounds are closed on their last included tick. A single
point can matter under this law.

Every active stretch in every reported selection has one scored
wearer group. [The program](audit.py) checks this before using
integer priorities. With u diving and v comparison centers for the
group, multiply its contributions by a common positive constant
to use v and −u as weights. Also multiply through by W or the
number of legal shifts. All priority comparisons then use integers.
Restore the denominators and group weights after optimizing. Square
roots and final sums use floating point. The extreme values are
attained in the finite order class. Their displayed decimals are
rounded. We make no claim that every intermediate value is attained.

## Search one consistent order per stretch

The candidate sets are contiguous subarrays of centers in temporal
order. For A, a time x is covered by centers t in [x−4,x). For B
it is covered by those in [x−10,x+10), switching time sign at x.
A center on an edge follows the same convention as in the plan.

Let F(i,j) maximize contributions from all cells whose **entire**
nonempty candidate interval lies in [i,j). Let G(i,j,k) be the sum
of their centered contributions with winner k for the cells that
contain k. With F(i,i) = 0,

    F(i,j) = max over i ≤ k < j of
             F(i,k) + G(i,j,k) + F(k+1,j).

Indeed a strict order has a highest center k. Its cells are assigned
immediately. A remaining cell's candidate set lies wholly on one
side. The two sides can be ordered independently with k before
both. This proves equality by induction and recovers an attaining
order. For a minimum negate the payoffs first. Break ties with the
earlier k and list the left part before the right. Search each
score separately, then replay both scores under each winning order.
[Implementation](credit.py) uses the right ends of intervals to
accumulate G as j advances.

## Which integer shifts are legal?

[shifts.py](shifts.py) puts the first raw time at zero, the last at
b and the gap cap at g. Keep the fixed times and shift the mobile
list modulo W = b+4 seconds. If an endpoint is mobile, some shifted
time must hit it exactly. Try all such shifts and check the whole
union. Otherwise both endpoints are fixed. Block any shift putting
a mobile time after b or exactly on a fixed time.

For a remaining shift a gap longer than g must start at either a
fixed or a mobile time. Take neighboring fixed positions x,z with
z−x > g. Only consecutive **circular** mobile positions u and u+d
with d > g can participate in failure. In lifted coordinates let
y be u after adding the shift, allowing multiples of W.

1. The fixed position x has no mobile successor in (x,x+g] exactly
   when a consecutive mobile pair straddles the interval with
   y ≤ x and y+d > x+g. Block y in [x+g−d+1,x].
2. A mobile position between x and z lacks a successor within g
   exactly when its next mobile position is also too distant and
   y < z−g. Block [x,z−g−1]. Equality at x is already a collision.

Subtract u and reduce modulo W for these two blocked shift intervals.
The wrap cannot hide a valid short successor. At the end of the
list the fixed final endpoint intervenes before any wrapped mobile
successor. Taking the complement of the union gives exactly the
permitted shifts. Translate these ranges by each mobile time and
sum their interval counts to evaluate E.

## A bounded number of changes

For A only, [missing.py](missing.py) uses another recursion on
the nonoverlapping blocks of candidate intervals and verifies the
unedited minimum against the full search. After a lost mark splits
a stretch, sub-stretches have no common candidates. Their extrema
can be added. In both treatments all center denominators are
unchanged. For each original stretch compute the greatest decrease
in minimum score over all its possible single edits, including
the option to do nothing. Different stretches have disjoint edits,
independent rankings and additive expectations. Thus taking the k
largest positive decreases gives the exact worst loss for at most
k edits with at most one per original stretch. This argument would
not justify adding multiple losses calculated separately within a
single stretch.
