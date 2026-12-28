# What can a binary record identify?

[T-3803](../../theories/current/missing-roles.md) ·
[Protocol](plan.md) · [Checks](README.md)

Consider the **sequence of retained events**. Time below runs in
true events unless a step is explicitly called a retained step.
The state is binary, the next true state switches from 0 with
probability a and from 1 with probability b, both in (0,1].
All comparisons begin at a retained mark with the stationary
distribution at retained events. Define R as the reciprocal of
the finite mean number of true steps to the next retained event,
under stationarity at retained events. For an ergodic sequence of
waiting counts this is also the long-run retained fraction along
one trajectory, as in the attaining constructions. With a permanent
mixture of different rates one trajectory can have a different
limit. We do not identify a pathwise rate in such a mixture.

## A sign that survives some observation errors

Let the probability of keeping each candidate be p₀ or p₁ depending
only on its true state, both positive. Use fresh independent draws.
Write P for the original two-by-two transition matrix and D for the
diagonal of p. Summing over the number of rejections gives the next
accepted-state transition matrix

```text
Q = PD + P(I−D)PD + … = (I−P(I−D))⁻¹ PD.
Z = p₀p₁ + a(1−p₀)p₁ + b(1−p₁)p₀
A = Q₀₁ = a p₁/Z             B = Q₁₀ = b p₀/Z
λ = 1−A−B = (1−a−b) p₀p₁/Z.
```

The series converges since each step has positive probability bounded
away from zero of being accepted. The accepted fraction is
(b p₀ + a p₁)/(a+b). At retained steps the chance of state one is
m = A/(A+B). The centered state indicator is an eigenfunction of Q
with eigenvalue λ. Now flip labels independently with probabilities
e₀ and e₁ given the true state. The conditional mean of the recorded
bit is e₀ + (1−e₀−e₁) times the state indicator. At positive retained
lags k, the independent error terms have zero cross-product in
expectation after conditioning. Thus

```text
Cov(Yᵢ,Yᵢ₊ₖ) = m(1−m) (1−e₀−e₁)² λᵏ,   k ≥ 1.
```

At lag one the sign is preserved or erased. It vanishes for equal
emission probabilities or independent states. In particular, independent
state-specific omissions and errors cannot turn strict alternation into
positive population covariance under these assumptions. A large *raw
fraction of agreements* alone can come from an imbalanced label.
The noisy labels need not be Markov. For a nonconstant binary Markov
chain, lag two covariance equals lag one squared divided by variance.
Independent errors with positive conditional variance and nonzero
lag one violate that identity in the display above.

The conclusion concerns a stationary law at events. Finite samples,
selected runs, mixtures with different means, time cuts, changes in the
underlying process, correlated errors and a decision to detect based on
the previous event are outside that sign argument. A forecast score on
continuous delays is also outside it.

## A sharp limit when detection can depend on earlier events

Keep accepted labels accurate. At each candidate a gate may remember
all past information, see the current state and decide whether to
record it. The conditional law of the next true state given everything
known so far must still be P. A gate with access to future states, a
split mark or an invented extra event would change this problem.

Suppose the desired recorded chain has switch probabilities A,B in
(0,1]. Work conditional on the last retained label i. Set (x,y,u)
to (a,b,A) for i=0 and (b,a,B) for i=1. Let d and e be the expected
counts of rejected marks **equal to** and **different from** i before
the next acceptance. Use finite conditional mean waits. The first
candidate is opposite with probability x. Every rejection of the same
state generates an additional opposite candidate with probability x.
Every rejection of the opposite generates one with probability 1−y.
Counting all opposite candidates two ways gives

```text
u + e = x + xd + (1−y)e
u − x = xd − ye.
```

This includes rules with memory. The conditional expectation for
each transition applies *before* that candidate arrives, including
after a rejection. Nonnegative counts allow the sum over all visits.
In a stationary regime compute these means for an interval sampled
at a retained mark, not a randomly chosen instant inside it.

The least mean wait is mᵢ = 1 + max((u−x)/x,(x−u)/y).
Indeed d,e cannot be negative and the minimum makes at least one zero.
Hence the sharp retained fraction is

```text
Rmax = (A+B) / (B m₀ + A m₁).
```

For sufficiency, take any z ≥ mᵢ−1. Set
d = (u−x+yz)/(x+y) and e = (x−u+xz)/(x+y).
After retained label i, accept an equal candidate with probability
(1−u)/(1−u+d) and an opposite with u/(u+e). Use one for 0/0.
These choices give exactly the required absorption law. The expected
equal and opposite candidate counts (1−u+d, u+e) solve the flow
equations just used, with probabilities times counts equal to the
desired accepted masses. The solution is unique. The opposite state
is reachable with positive probability and has positive acceptance,
so absorption has a geometric tail in blocks of at most two steps.
Restart at each acceptance. This yields the full target Markov law,
not just its one-step average. Adding equal extra delay to both z
values realizes every smaller positive R.

For a=b=1 this reduces to Rmax = 1/(2−2AB/(A+B)). A retained
repetition needs an even positive number of true steps, a switch
an odd number. Using waits two and one attains the bound.
When A=a and B=b the bound is one.

## Three worlds with exactly the same observed labels

Start each world with an equiprobable retained bit. Take A=B=1/4.

| True switch a=b | Accept same as last | Accept opposite | R | Chance of waiting one step |
| ---: | ---: | ---: | ---: | ---: |
| 2/11 | 4/7 | 4/7 | 4/7 | 4/7 |
| 1/2 | 6/7 | 2/7 | 4/7 | 4/7 |
| 1 | 1 | 1/4 | 4/7 | 1/4 |

In the first world substitute in Q above. In the second, acceptance
per trial is 4/7, of which 1/7 is a switch. In the third, accept the
next step with probability 1/4, otherwise accept the one after.
Each retained sequence of length n with r adjacent agreements has
probability 3ʳ/(2 × 4ⁿ⁻¹). Even an arbitrarily long recorded string
and its average retention cannot separate these three mechanisms.
The wait laws do differ. The [stronger clock question](ticks.md)
asks what happens if every true wait is supplied as well.

[verify_flow.py](verify_flow.py) solves two linear systems per example
with rational arithmetic and checks the noise identity, endpoint
cases and every word through length eight. The displayed proof covers
all lengths. No claim that these models describe tag detection.
