# Exact loss of the hidden switching sign

[Question and checks](README.md) · [Plan before checks](plan.md)

## Statement

At every true start transition a fixed binary Markov model assigns
nonnegative matrices F for a miss and D0,D1 for retained marks.
Their sum P is irreducible and stochastic. Assume eventual detection.
The stationary sequence of retained marks is Markov with rows
(h,s) and (s,h), where h=1−s and 1/2<s<1. Write Q for this kernel.
A representative retained gap has ordered mark pair probabilities
G=Q/2. Its true adjacency X is one if no miss intervenes.

A blind set of gaps may depend on X and the pair. Any answers are
allowed there. **Off that set** assume the probability of a wrong
next answer is at most e<1/2 given X, the pair and previous answers.
This holds for each vote, with no requirement of independent votes.
A yes is a majority of m odd votes, or in the unlimited case a liminf
of the positive fraction above 1/2. Suppose the population probability
of pair ij and yes is p Gij, 0<p<1.

Put t=2s−1, c=1/(2s), with p different from c. The nominal second
eigenvalue is 1−2sp if the majority always tells the truth. Let b be
the probability of a majority of errors in m independent votes at e,
or zero in the unlimited case. Write

```text
l = max(0,(p−b)/(1−b))          u = min(1,p/(1−b))
[z]+ = max(z,0).
```

The **smallest fraction d of all retained gaps** that can be blind
while allowing a zero or opposite second eigenvalue is

```text
p < c, either role model       [t c − s u + h l]+
p > c, perfect retained roles  [l − c]+
p > c, uncertain roles         [t(l−c) − [2−3s]+ (u−l)/2]+.
```

Perfect means the mark identifies the destination role exactly.
Uncertain allows transition-dependent errors. In that larger class
the bound can be met even if each true role is reported correctly
more often than incorrectly among its retained occurrences.

At the bound a zero eigenvalue is possible. Any larger permitted
fraction allows strict reversal. Both match a whole **canonical
observation law** with independent Bernoulli(p) released majorities
given any reported string. In the unlimited case even all repeated
answers match, each gap repeating one apparent bit. This is a sharp
bound from the stated probabilities. Further observables in a
particular experiment may exclude these witnesses.

## What one cell costs

Condition on pair ij. Let x be the chance of X=1. On a nonblind gap
the error count is dominated by Binomial(m,e). Generate each error
by thresholding a fresh uniform at its conditional probability.
Increasing all thresholds to e dominates it pathwise. In the
unlimited case the strong law for these uniforms ensures the
limiting majority is correct.

A fraction z blind in this cell permits at most x+b(1−x)+(1−b)z
yes and at least (1−b)(x−z). Indeed the most useful blind gaps for
increasing yes are true negatives, each improving on the ceiling
by 1−b. The analogous statement holds for decreasing yes.
Consequently the minimum z is the distance from x to [l,u].

To attain it, if x<p take that distance in blind negatives and
always answer yes there. Among remaining negatives use a mixture
of perfect answers and independent errors at e to reach p. Such a
mixture still satisfies the conditional ceiling after any history.
Use the reverse rule on positives when x>p. For b=0 just flip the
specified blind bits. Thus for the four conditional probabilities
xij, d must cover the sum of these distances weighted by Gij.

## What the cells determine

Let Mj=(I−F)⁻¹ Dj, so the post-detection states have kernel
M=M0+M1. With w stationary there, put rows 2 w Mi in R and
columns Mj 1 in K. Both are stochastic. R gives the true
posteriors after the marks, K the distribution of the next mark
given the hidden state. Write Lij=Qij xij. As in the
[operator proof in #4031](https://github.com/weals-theater/whales2human/blob/31e184958feed6918a23d621c24dd7a426d284a4/experiments/switch-audit/model/operators.md),

```text
Q = R K        Q² = R M K        L = R (I−F) K.
```

The middle identity uses the probability of the first and third
reported marks. Since det Q=−t, both factors are invertible. From
P=I−(I−F)(I−M), its representation in the basis K is
I−Q⁻¹ L(I−Q). Taking the trace minus one gives

```text
H = (s(x01+x10) − h(x00+x11))/2
lambda = 1 − 2s H/t.
```

Zero means H=tc. In the nominal case xij=p, H=tp. For a stationary
true block of length n≥3 chosen independently of its roles, the
expected change count minus its within-block shuffle expectation is

```text
−(4 pi0 pi1/n) sum over j=2,...,n−1 of (n−j)(lambda − lambda^j),
```

where pi is the true stationary distribution. Indeed the probability
of different roles j steps apart is 2 pi0 pi1(1−lambda^j). A shuffle
averages over all pairs. The contrast therefore has sign opposite
to lambda, as in [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031).
The absolute percentage of true changes need not be identified.

## Lower bounds

For p<c we need H≥tc, but H≤s u−h l+d by the cell distances.

For p>c we need H≤tc. With perfect retained roles R=I, so
L=(I−F)Q. Each off-diagonal x is at least the diagonal x in its
row because their difference is (s/h−h/s) times the off-diagonal
miss probability. Thus H≥t times the overall probability of
adjacency, which is at least l−d.

For p>c with uncertain roles the hidden matrices still impose a
restriction. Permute true roles so det R>0. Put k=h/s and
r=R01/R11. From K=R⁻¹Q nonnegative we get 0≤r≤k<1.
Since F=I−R⁻¹ L Q⁻¹ R, nonnegativity of F01 gives

```text
x00 ≤ (1−r/k)/(1−k r) x01 + (r/k) x10 − r(k−r)/(1−k r) x11.
```

To see this, multiply L on the left by (1,−r) and on the right
by (1−kr,r−k) transposed. The result must be nonpositive.
The same inequality applies with indices interchanged and
r=R10/R00. The three unsigned coefficients are between zero
and one. With signs they sum to one, so one can subtract l
from all four x entries.

Let A be the sum of positive excesses above l of the two
off-diagonal x entries, B their summed shortfall below l and
C the summed diagonal excess above u. Then

```text
x00+x11−2l ≤ min(2A, 2(u−l)+C).
```

For the first bound, if both diagonals are above l, the inequality
for each gives an excess at most A. If only one is above, its
excess is at most A plus the other's shortfall. The second bound
is immediate. With W=u−l this yields

```text
2H ≥ 2t l + sA − h min(2A,2W) − sB − hC
   ≥ 2t l − [2−3s]+ W − 2d.
```

The middle two terms involving A are minimized at A=0 or A=W.
Also sB+hC≤2d by the cell costs. This proves the last bound.

## Attainment for whole strings

Choose stochastic R,K with RK=Q, a miss matrix F with row sums
below one, and nonnegative (I−F)K. Use

```text
Dj = column j of (I−F)K times row j of R.
```

After a reported j the hidden state resets to row j of R, even
given the previous state and number of misses. Hence the reported
process has kernel Q. Conditional on the entire reported string,
the adjacency bits are independent with probabilities Lij/Qij.
Apply the cell policies independently. This gives the canonical
observation law for strings of every length. A nominal model
with no blind fraction uses R=I, K=Q, F=(1−p)I and perfect answers.

For a tie use q=c below. Move q slightly above c in the low-p case
or below c in the high-p case for a strict reversal. Every construction
has H=tq. All the displayed choices give nonnegative matrices,
eventual detection and irreducible P for small enough displacements.

* **Low p.** Take R=I, K=Q and symmetric F with diagonal
  1−s q−h l and off-diagonal h(q−l). The diagonal x entries are l.
  The others are (t q+h l)/s, between l and q. At q=c the blind cost
  is exactly [t c−s u+h l]+. Both true directions switch with
  probability s q.
* **High p with perfect roles, or whenever l≤c.** Use R=I, K=Q and
  F=(1−q)I. All x entries are q. At equality the blind cost is
  [l−c]+, zero if l≤c. Both true directions switch with probability
  s q.
* **High p with uncertain roles and l>c.** Take v=l if 3s≥2 and
  v=u otherwise. Use

```text
R = [ t/s  h/s ]     K = [ 0  1 ]     F = diag(1−v+2s(v−q), 1−v).
    [  0    1  ]         [ s  h ]
```

  The first miss probability at q=c is tv<1. True switching
  probabilities in the two directions are 1−F00 and tv, both
  positive. Three x entries equal v. Only x01 differs, taking
  v−2t(v−q)/s. At equality the blind cost is
  [t(v−c)−s(v−l)/2]+, as required. Among retained occurrences
  the two true roles have correct reporting probabilities 1 and s
  by the columns of R. This does not impose accuracy on each
  individual transition.

Costs are continuous in q. Some zero-cost ties already permit
strict reversal at zero cost. For unlimited reviews all nonblind
answers in these constructions are correct and each blind gap
repeats the wrong bit. Even choosing the order of revisits
adaptively cannot separate their histories.

## Additional observation after the planned argument

What if every one of the m votes survives? A specific transcript
law can help. For example, with m≥2, if answers never disagree,
a nonblind first error is impossible. Conditional on such an error,
the second answer would be wrong with certainty. Thus this special
case has the unlimited-review bound.

But no larger *uniform* bound follows from knowing only the
majority table and promising to save the transcripts. For any
budget strictly above the displayed minimum there are models of
opposite sign with the same full transcript law. Start from the
tie construction, move q slightly in either direction and keep
the tie law of votes. Within each reported pair couple the old
and new Bernoulli truths by one uniform threshold, independently
over gaps given the marks. Sample the old blindness and votes
conditional on the old truth and pair. Declare every changed
truth blind as well. The remaining nonblind vote law is unchanged
given truth and pair. The extra cost is at most the weighted sum
of absolute changes in x, tending to zero. This argument allows the
transcript law to depend on the pair. Neither perturbed model has
to be the perfect-vote nominal model.
