# What is proved, independent of movement?

The [plan](plan.md) gives a necessary and sufficient test for a
positive margin in terms of weighted sums of allowed shapes. Here
are checks added after the planned search. The first
covers whole intervals around the strongest example. The second
limits what any larger set on these records could do. None sets
the weights in the movement test.

## Three work where every pair fails

Shift the origin to three seconds after the first click. Let $H[a,b]$
be the vector of lengths that the interval shares with the 61
one-second windows. A response can have width 1–3 s and center
within .15 s of the duration $d$. Each row must score every own
response positively, vanish on its own pace prediction $p$ at width
two, vanish on every onset shape centered at zero, and remove a
constant and a slope. The rows sum to zero at each time.

The example works anywhere in these closed ranges.

| Call | Duration $d$ | Pace $p$ |
| --- | --- | --- |
| A | .68–.69 | .90–1.00 |
| B | 1.12–1.13 | 1.60–1.70 |
| C | 1.55–1.56 | 2.90–3.00 |

**A with B, or A with C.** Take $t=.6$ or $.9$ respectively.

$$
H[-t,t+1.2] - H[-t,t] = H[t,t+1.2].
$$

The first interval has center .6, allowed for A. The second is
a protected onset. The right side has center 1.2 or 1.5, allowed
for B or C. All widths fit. Thus A must score the right side
positively. Its partner must do so too, impossible for opposite rows.

**B with C.** A two-second pulse at B's pace is allowed for C.
B gives it zero, so the opposite row cannot give it positive gain.
This also explains why asking *each* of three rows to cancel *all*
three pace predictions would lose this example.

**A, B and C.** Use the two lists A and B in [small.py](small.py)
and their negative sum for C, all divided by 142. Only 17 time
points are needed. Each unscaled absolute sum is at most 142.
The total weight and its time moment vanish on every row. Onset
radii .5, .6, …, 1.5 and both pace endpoints give zero. Between
these grid points the overlaps are affine, so the entire ranges
give zero.

For each duration range take the union of allowed centers. Overlap
is affine between lines where either pulse endpoint touches a window
edge. The remaining boundaries fix endpoint sums or differences.
In centiseconds, window edges are integers and boundary sums and
differences are even integers. Every vertex is integral, including
where a sum meets a difference. The script checks all integer endpoint
pairs inside each polygon, a superset of the vertices. The smallest
weighted overlaps are 4, 6 and 6 centiseconds. Dividing by 100 and
142 yields gains **at least 1/3550** throughout. The ranges and
a sparse grid were tried after seeing the fitted example. A mixed
integer search produced the weights. Verification needs only Python.
No optimality claim for these small integers.

## Why more calls cannot supply five groups

Consider any set of two or more of the 551 calls with a common tag
and click count. Even drop the start separation requirement. A single
impossible call still rules out the whole set. Remove those calls
using step 1 of the plan, then check entire tag and click count
classes. We only need a certificate for every subset of each class.

* When the longest and shortest durations differ by at most .30 s,
  one common two-second pulse is allowed for all. Its scores sum to
  zero.
* For some classes there is a short cluster allowing center $L$
  and a long cluster allowing center $t+L$, with $t,L$ and $t+L$
  between .5 and 1.5. Each short row scores
  $H[-t,t+2L]-H[-t,t]=H[t,t+2L]$ positively. Each long row must
  score the same last interval positively. This contradicts a zero
  row sum for **any subset**, even one lying in a single cluster.

Across groups 14_106, 14_114, 14_119, 16_103 and 16_115 only nine
classes contain at least two remaining calls. Seven share a pulse.
Two admit the second identity, sw091a and sw100b with five clicks.
[The exact check](triples.py) prints the witnesses in units of
10⁻¹⁶ s. This leaves at most two groups, 15_061 and 15_078.
Even perfectly aligned positive effects could give a one-sided
group sign tail no smaller than 1/4. The bound applies only to
these 551 calls and these linear controls.

## Where clipping defeats the guarantee

In the planned arbitrary-loss diagnostic, a negative weight wherever
a dip can occur permits a negative gain. Just retain that coordinate
and clip away the rest. Thus each row must be nonnegative at distances
strictly below 2.15 s from its nominal center. For a duration range at
most 1.30 s, a one-second dip on the shortest call shifted +.15 s
has support entirely inside all three regions. Their weights must
sum to zero there. Each therefore vanishes on that dip, violating
the required strictly positive unclipped margin. Every qualifying
triple in the original sample meets this bound.

### A separate proof for partial loss

One [supplemental](extension.md) triple using S19A lines 644, 838
and 845 survives a milder challenge. Each of the three pairs still
fails before clipping.

* The duration intervals for lines 838 and 845 intersect after the
  allowed ±.15 s, so they share a pulse.
* The pace prediction for 838 is 2.1183 s. This lies within .15 s
  of the duration on line 644, 2.2608 s. Opposite rows would have
  to give the same pulse zero on one side and positive gain on
  the other.
* The two-second pace pulses of lines 644 and 845 are centered at
  2.0492 and 2.4378 s relative to the reference. Exchanging their
  right endpoints preserves their sum. The resulting widths are
  1.6114 and 2.3886 s. Both centers are 2.2435 s, permitted on
  line 644. A pair would have to score the sum both zero and
  strictly positively on that line. All numbers here are rounded.
  The [pair check](triples.py) uses exact endpoints.

For any fixed pulse pattern
with nonnegative entries, the worst case keeps half on positive
weights and everything on negative weights. Thus we can reuse the
vertex argument with twice those worst-case weights, replacing each
integer weight $w$ by $\min(w,2w)$ for scoring a dip. We keep the
original weights for nuisance and budget checks. The two tests ask
different things. No claim is made for clipping of the nuisance
shapes themselves.

[half.py](half.py) gives a second, independent choice of weights
for these three lines. This proof was added **after** inspecting
the supplement. We rounded the duration ranges **out** to
2.26–2.27, 1.26–1.27 and 1.17–1.18 seconds, fitted weights on
those ranges, kept nonzero positions above 10⁻⁸ in absolute value,
rounded nine free coordinates to three decimals and solved the
equalities exactly. Rounding to one and two decimals failed.
After a common rescaling, all three minima exceed .0022. The script
checks integer centisecond endpoints as in the first example and
the exact pace predictions from the original printed gaps. Unlike
the first example, the pace is fixed. Requiring cancellation over a
pace interval gave no positive witness in exploratory attempts
using enclosing grids of .01, .001, .0001 and .00001 s for both
duration and pace. These searches do not prove impossibility.
The proof supplies a lower bound. It changes neither selection nor
the diagnostic scores.

## Certifying a whole count at the practical floor

The [supplement](extension.md) asks for an exact check of each
primary program. For a pass, [extension.py](extension.py) reconstructs
rational weights satisfying all equalities and absolute budgets. It
requires measured gain at least .00010001 at **every** vertex. The
lower bound therefore survives the subtraction of 10⁻⁸.

For a rejection, assign nonnegative weights $z_{iv}$ to the vertices
with total $Z>0$. Use a common vector $b$ and coefficients $u_i$ for
the nuisance columns $N_i$. Form the vectors

$$
r_i = \sum_v z_{iv}v + b + N_i u_i.
$$

For any three admissible rows, their minimum gain cannot exceed

$$
\frac{\sum_i w_i\cdot r_i}{Z}
\ \leq\ \frac{\sum_i \max_j |r_{ij}|}{Z}.
$$

The first ratio is a weighted average of gains because the extra terms
cancel. The last inequality uses each row's absolute budget. **Any**
choice of these multipliers works. The solver suggests values. We
take their exact binary fractions, clear the denominators and compute
the last ratio using integer overlaps. A bound strictly below .0001
rules out a pass. Only a bound of exactly zero rules out *every*
positive gain by this argument.
