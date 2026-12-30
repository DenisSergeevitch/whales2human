# Why stopping and reviewer dependence matter

T-4420 · [Results](README.md) · [Plan](plan.md) · [Supplement plan](marginal-plan.md)

Write $N$ for listed packets and $K$ for the least bad count permitting
nonpositive corrected excess. The completion, hence every packet's
true status, is fixed before sampling. The target risk is the probability
of **ever** certifying positive excess when the fixed completion actually
has nonpositive excess. This risk concerns audit randomization and
review failures on that roster.

## Conditional sensitivity

At each step draw the next packet uniformly from those remaining. For
each bad packet and each prior audit history leading to it assume
probability of a flag at least $s>0$. Allow arbitrary false positives.
Stop when a rule fires or leave the verdict unresolved.

Use a reference experiment with $k$ bad packets, independent sensitivity
$s$ and zero false positives. A specific ordered prefix of $t$ answers
with $f$ flags has probability

$$
q_k(t,f)=\sum_{\ell=0}^k \binom{k}{\ell}s^\ell (1-s)^{k-\ell}
\frac{\binom{N-t}{\ell-f}}{\binom{N}{\ell}},
$$

where impossible binomial coefficients are zero. Given $\ell$ flags the
locations are uniform among all complete words with that count. The
fixed-look lower tail sums $\binom{t}{j}q_K(t,j)$ over $j\le f$.
Repeating it uses cutoff $1/20$ at every $t$. The proposed sequential
rule uses $u=\lfloor K/4\rfloor$ and certifies when

$$
q_0(t,f)+q_u(t,f)\ \ge\ 40q_K(t,f)
$$

within the reference support. Counts below the support certify, those
above never do.

**Downward closure.** At a fixed time, fewer flags preserve certification
for either rule. For the sequential rule write $w(\ell,f)$ for the
fraction in the sum. In its common positive support,

$$
\frac{w(\ell,f+1)}{w(\ell,f)}
=\frac{\ell-f}{N-\ell-t+f+1},
$$

increasing in $\ell$, with both support endpoints shifting up as $f$
increases. The reference posterior weight of total $\ell$ given $f+1$
therefore gains relative to the weight given $f$ as $\ell$ increases.
After normalization the two weights cross at most once from smaller
to larger. Thus the mean of any decreasing function of $\ell$ can
only fall. For $0<s<1$ and $k<K$, the alternative-to-reference
binomial probability ratio at $\ell$ is decreasing, with successive
ratio $(k-\ell)/(K-\ell)$ until the numerator vanishes. Its posterior
mean is $q_k/q_K$. At $s=1$ the totals are fixed, and the same displayed
ratio comparing $\ell=k$ with $\ell=K$ proves the assertion directly.
A positive mixture preserves monotonicity.

**Worst case.** Under any null completion designate any fixed $K$
defective packets. Draw the same random packet order for the actual
and reference audits. At each step generate the actual binary response
from its probability conditional on history and packet using a fresh
uniform variate. Any other recorded details can be drawn conditionally
on that response. On a designated packet use that same variate with
threshold $s$ for the reference, with zero elsewhere. Every reference
flag is then a real flag. The order must remain uniform among remaining
packets given history. Future positions cannot be revealed to reviewers.
By downward closure, a first crossing in the actual audit implies a
crossing by then in the reference. One can stop earlier and leave the
result unresolved. Requiring a crossing to certify still controls risk.
The bound is attained by the [completion with exactly K bad packets](packets.md)
and independent reference responses.

For the sequential rule distinct first-crossing prefixes specify
disjoint events. On each, the reference probability is at most
$1/20$ of its probability under the equal mixture of the two alternative
experiments. Summing proves the guarantee for all looks together.
The repeated ordinary tail has no such argument.

**Exact evaluation.** [decision.py](decision.py) starts at complete
words and uses $q_k(t,f)=q_k(t+1,f)+q_k(t+1,f+1)$ with a common
integer scale. For a given rule, propagate counts of words still below
the stopping criterion by adding the two possible predecessor counts
and zeroing each certifying cell. Denote the number surviving to the
end at total $\ell$ by $V_\ell$. Conditional on a fixed uniformly
placed total the probability of ever certifying is

$$
\alpha_\ell=1-\frac{V_\ell}{\binom{N}{\ell}}.
$$

A binomial mixture gives the reference risk. With independent false
positives, the total number of flags at a fixed deadline instead mixes
over the hypergeometric count of bad packets by that deadline. For
each possible count add independent binomials on bad and good packets.
Within the deadline every word of a given total remains equally likely.

[verify.py](verify.py) separately places the $k$ bad packets among the
$f$ flagged, $t-f$ unflagged and $N-t$ later positions. It checks each
record threshold and its preceding look at $s=4/5$. For a flag count
$f$ only the earliest certifying time $t_f$ can be a first crossing.
A later candidate with the same count would already have satisfied
the rule at $t_f$. The number of first-crossing words there is

$$
A_f=\binom{t_f}{f}-\sum_{j<f}A_j\binom{t_f-t_j}{f-j}.
$$

Multiply by one ordered prefix probability and sum. This route also
checks the 1% false-positive calculations. The [full schedule](schedule.txt)
includes the first-crossing probabilities under three fixed bad counts.

## Marginal sensitivity before the random order

Suppose every potential response is fixed before the permutation by
a random mechanism independent of the order. The responses may be
dependent. Each bad packet must be flagged with marginal probability
at least $s$. Ignore all flags outside any designated $K$ bad packets.
This can only increase certification. The remaining flag total $L$
has mean at least $sK$. Given that total the order remains uniform.
The numbers $\alpha_\ell$ are decreasing because a uniformly placed
set of $\ell+1$ flags contains a uniform subset of $\ell$ flags.

For the resulting scalar maximization one may reduce the mean to $sK$
by thinning. The sharp upper bound is the upper concave envelope of
$\alpha_\ell$ at $sK$ for $\ell=0,\dots,K$. Indeed, total probability
and mean are the two constraints, and linear interpolation between
two totals attains the upper hull. For *each* chosen total, select
that many of the $K$ defects uniformly and flag only those. Each individual
defect has marginal flag probability exactly $s$. Use the attaining null
completion as before. [The code](decision.py) checks this hull against
direct enumeration of the two totals.

With $s=4/5$, the single common failure that returns no flags with
probability $1/5$ and detects every defect otherwise already defeats
a deterministic 5% rule guaranteed to certify a clean transcript. It
need not be the maximizing distribution. Under the still weaker
constraint of sensitivity averaged over positions in a full potential
audit, suppress all flags through the clean stopping time $t_0$ and
flag all bad packets thereafter. The average is $1-t_0/N$. Actual
reviews stop at $t_0$ without a flag. This last construction imposes
no lower bound at reached positions.

## Two independent panels with preassigned responses

Each panel checks an independent permutation of the same roster.
It certifies with no flags in its first $t$ reviews or at most one
by $H=\lfloor N/3\rfloor$. For a fixed number $\ell$ of flags this gives

$$
\alpha_\ell(t)=
\frac{\binom{N-t}{\ell}+t\binom{N-H}{\ell-1}}{\binom{N}{\ell}}.
$$

The second term requires one flag in the first $t$ and all others
after $H$. This probability is nonincreasing in $t\le H$. Require
both panels to certify. Independent response vectors and permutations
given the fixed completion yield the square of the one-panel envelope
as the sharp risk. Independent copies of the single-panel extremizer
attain it. Searching the first feasible $t$ and checking the preceding
integer establishes the threshold within this family. An independent
permutation alone does not ensure independent response vectors.
