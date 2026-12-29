# Can perfect reporters identify individual switching?

**T-4407** · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Supplement plan](signatures-plan.md) · [Field audit](README.md) ·
[Exact checks](signatures.py)

## What is observed

The hidden state is the speaker. Fix a finite roster, strictly positive
stationary frequencies $\pi_i$ summing to one, and a deterministic map $g$
from each speaker to the **joint** vector of all reporters' labels. All
reports on each event are correctly linked. Events are ordered, with no
missing, false or mistimed calls. Even the true marginal frequencies are
known. Only label sequences are used. No duration, bearing or history
beyond those labels is observed.

Two comparisons will be useful.

* True switch probability minus switch probability for independent draws
  with replacement from $\pi$.
* Expected $S-U$ in a stationary window of fixed length $n\ge3$ selected
  independently of the calls. $S$ counts adjacent changes, and $U$ is the
  mean over permutations of **that window's realized counts**. Average
  the difference over random windows. This expectation does not condition
  the process on particular counts. See the [field calculation](README.md)
  for a separate, deterministic comparison at matched counts.

**Claim.** Over all strictly positive reversible Markov chains with
this $\pi$, the observed law of all finite label strings determines the
sign for every chain if and only if $g$ is one-to-one. The claim holds on
either scale. A collision suffices to construct the *same pair* with
identical observed laws but strictly opposite signs on both scales at
once, for every such length. Every nonconstant grouping of the observed
signatures then shows positive excess in both worlds.

This is a universal guarantee. Some particular observed laws under a
map with a collision could still constrain the sign.

## Proof

If $g$ is injective, equality of vectors gives equality of speakers.
A consistent renaming leaves both comparisons unchanged. No Markov
assumption is needed in this direction.

Write $q_k$ for the stationary probability that speakers $k$ events
apart coincide. The first comparison is $\sum_i\pi_i^2-q_1$. Each
unordered pair becomes adjacent with probability $2/n$ in a uniform
shuffle, giving the second comparison

$$
\mathbb E(S-U)=\frac{2}{n}\sum_{k=2}^{n-1}(n-k)(q_k-q_1).
$$

For lengths one and two the fixed-count statistic is always zero.

Suppose two speakers share a signature and at least two signatures occur.
Write $\mu_r=\sum_{i:g(i)=r}\pi_i$, taking only occupied groups. Define

$$
J_{ij}=\pi_j,\qquad
G_{ij}=\mathbf1_{g(i)=g(j)}\frac{\pi_j}{\mu_{g(i)}}.
$$

These matrices average globally and within groups. Both obey detailed
balance, $J^2=J$, $G^2=G$ and $GJ=JG=J$. Hence $J,G-J,I-G$ are
idempotents with pairwise zero products. Use transitions

$$
P=J-e(G-J)+z(I-G),\qquad
P^k=J+(-e)^k(G-J)+z^k(I-G).
$$

Set $a=\sum_i\pi_i^2$, $b=\sum_i\pi_i^2/\mu_{g(i)}-a$ and
$c=1-a-b$. We have $b>0$ since every group has mass below one. Within
each group the sum of squares is at most the squared group mass, strictly
so in the group containing a collision. Thus $c>0$. Use

$$
e=\tfrac12\min\left\{
\frac{\min_r\mu_r}{1+2b/c},\frac1{1+4b/c}\right\},
\qquad z\in\{0,\,2be/c\}.
$$

Now $P$ has row sums one, is reversible and is strictly positive.
Indeed $P_{ij}=(1+e)\pi_j-(e+z)G_{ij}+z\mathbf1_{i=j}$ and
$e+z<\min_r\mu_r$. From **each** source state in group $r$, the summed
probability of moving into group $s$ is $(1+e)\mu_s-e\mathbf1_{r=s}$.
Both observed processes therefore have the same initial distribution
and Markov transition law. This gives equality of all observed strings.

Taking the stationary weighted diagonal yields

$$
q_k=a+b(-e)^k+cz^k .
$$

At lag one the two values are $a-be$ and $a+be$. At every later lag
the absolute deviation from $a$ is at most
$b e^2+c(2be/c)^2=be^2(1+4b/c)<be$, using $e,z<1$. Both sign
comparisons follow. In any grouping of signatures with masses $\nu$,
the lag coincidence probability instead equals
$\sum_r\nu_r^2+(1-\sum_r\nu_r^2)(-e)^k$ by the same transition sums.
Every nonconstant such grouping therefore has positive excess.

If all speakers share one signature and there are at least two speakers,
take $P=J+z(I-J)$ with $z=\pm\min_i\pi_i/2$. This gives two positive
reversible chains with $q_k=a+(1-a)z^k$. All observations are constant.
The true signs are again opposite. A single speaker gives the trivial
injective case.

## Three speakers, two binary reporters

Take $\pi=(1/2,1/4,1/4)$. A first reporter separates speaker one from
the other two. Here $a=b=3/8$ and $c=1/4$. The same bounds permit
$e=1/10$ and $z=0$ or $3/10$. The visible switch probability is $11/20$
versus $1/2$ for independent draws, in both worlds. True switches only
increase upon splitting the merged class, but their independent-draw
reference also rises, to $5/8$.

| $z$ | Individual switch | Excess vs independent | Expected $S-U$ at $n=3$ |
| --- | ---: | ---: | ---: |
| 0 | 53/80 | +3/80 | +11/400 |
| 3/10 | 47/80 | −3/80 | −3/400 |

A second reporter separating speaker two makes the three signatures
$(1,0),(0,1),(0,0)$. Their equality now determines individual switches,
even if nobody knows the names. The two constructed worlds cease to
agree with one another under this measurement.

**Why linking matters.** Here is an extra algebraic illustration. With
four equally likely speakers labeled by $(x,y)\in\{-1,1\}^2$, let

$$
P_{ij}=\big[1-(x_i x_j+y_i y_j)/10+z x_i y_i x_j y_j\big]/4
\quad (z=0,\ 2/5).
$$

Both matrices are positive, symmetric and stochastic. Either reporter
alone sees a balanced binary chain switching with probability $11/20$
in both worlds. The four orthogonal sign columns $1,x,y,xy$ give
$q_k=[1+2(-1/10)^k+z^k]/4$. Then $q_1$ is $1/5$ or $3/10$ and all
later lags lie strictly between these, since the total absolute
deviation from $1/4$ is at most $9/200$. Even the two separate marginal
sequence laws can therefore fail to give the sign when their linked
joint law would suffice. This illustration uses arbitrary binary
reports. Two wearers reporting only self versus others cannot produce
all four signatures.

## Limits

The [earlier hidden-state question](https://github.com/DenisSergeevitch/whales2human/pull/4005)
concerns recovering a switch contrast under observation errors. Here
loss of identity suffices even with complete recording. A known
deterministic partition of speakers is essential to the positive
claim. Label errors, uncertain event matching and omissions require
additional assumptions, as in the
[gap audit](https://github.com/DenisSergeevitch/whales2human/pull/4317).
An independent acoustic cue might distinguish speakers inside a shared
class. The field table does not supply these idealized joint signatures.

The construction preceded the supplementary plan. Exact checks followed
it, including direct summation over short true words. The four-speaker
linkage illustration was added afterwards.
