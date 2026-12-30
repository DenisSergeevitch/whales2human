# Bounding the cost and calculating the risk

T-4911 · [Result](README.md) · [Plan](plan.md)

## How much can extra omissions change?

Let $M(k)$ denote the minimum total excess under the **original**
limits through $k$ defective packets, including all permitted orders
and deletions. Suppose at most $E>0$ additional hidden starts are
allowed across the fixed blocks in total, in any combination of
internal gaps. Removing the excess starts returns a completion under
the original limits. This operation preserves the listed survivors,
their order and all their times. It cannot add a defective packet.
It uses the assumption that removing hidden starts imposes no new
constraint elsewhere.

Removing a bit cannot increase the number of switches. For an
interior bit this follows from the triangle inequality for unequal
roles. At an edge at most one transition is lost. For a block with
$a$ zeros and $b$ ones *after* removing a one, the loss in the shuffle
expectation is

$$
\frac{2a(b+1)}{a+b+1}-\frac{2ab}{a+b}
=\frac{2a^2}{(a+b)(a+b+1)} < 2.
$$

It is zero for an empty remainder. Interchange the two counts for
a removed zero. Thus the new excess at budget $k$ must exceed
$M(k)-2E$, even if fewer than $E$ extra starts were used. The first
$k$ with $M(k)<2E$ is a lower bound on the new erasure cost. If the
old minimum through one fewer than the original cost is at least
$2E$, the cost stays fixed. For a smaller margin a construction or
a stronger bound may be needed. For a conservative audit one may
calibrate to the positive lower bound, leaving the result unresolved
when this bound is zero.

[check.py](check.py) tests the inequality for 8,194 one-bit
deletions from all binary words of lengths 1 through 9. It calls
the [original roster](../audit-packets/roster.py) and
[block frontier](../audit-packets/packets.py) with their
[original reduction](../audit-packets/packets.md). At each total
packet count it minimizes the sum across blocks and retains one
allocation. With $E=1$, the lower bounds are 77 and 45.

For the upper bounds a separate search uses the chosen allocation.
Each listed row stays in place. Its output is the unchanged role, or
the opposite role followed by one missed bit of either value. Only
the first choice applies at the end of a block. For each number of
paid rows, count of ones and last bit retain the path with fewest
switches. Both initial last bits have cost zero. At the end, length
and count of ones determine the shuffle expectation. This restricted
search reaches the original minimum at 77 or 45. For 77, append one
additional hidden bit in a paid gap, trying both roles in each such
gap and keeping the greatest improvement. The block with 30 zeros
and four ones changes its expectation by
$300/35-240/34=180/119$ without changing its switches. The code
recounts all switches and charges and checks strictly ordered times.
The first hidden bit lies halfway across a gap and the second, if
present, three quarters of the way. All listed times stay fixed.
These witnesses establish the **cost**, without requiring a global
minimum score under the relaxed limit.

## Why the full stopping risk is sharp

For roster size $N$ and design cost $D$, let $q_k(t,f)$ be the
probability of one particular ordered prefix with $f$ flags in $t$
draws, given $k$ defective packets, independent 80% sensitivity
and no false positives. The [original rule](../audit-packets/risk.md)
certifies when

$$
q_0(t,f)+q_{\lfloor D/4\rfloor}(t,f) \ge 40 q_D(t,f)
$$

on the reference support. Larger flag counts outside that support
cannot pass. Keep $D=78$ when testing the old rule on the full
rosters. Use $D=77$ for their revised rule. Both reduced rosters
use $D=45$ throughout.

At fixed time, fewer flags preserve crossing by the
[downward closure proof](../audit-packets/risk.md). Under a fixed
nonpositive completion, designate any $K$ defective packets where
$K$ is the true minimum cost. Couple each actual review to an independent
uniform draw. On designated defects every draw below 4/5 also causes
an actual flag by conditional sensitivity. Ignore all other flags
for the reference. The actual process can only be less likely to
cross, even when $D$ differs from $K$. The construction at $K$
attains equality with independent 80% detection and no false positives.

[risk.py](risk.py) chooses which $k$ of the $N$ positions hold
defects. All $f$ flagged positions must be defective. Let $j$ count
undetected defects among the remaining prefix positions. Then

$$
q_k(t,f)=\frac{4^f}{5^k\binom Nk}
\sum_{j=0}^{k-f}
\binom{t-f}{j}\binom{N-t}{k-f-j}5^{k-f-j}.
$$

Use zero for $f>k$. At a fixed flag count the likelihood ratio cannot
fall when the next answer is clean. The current ratio is a weighted
average of the two possible successor ratios and the clean successor
has the larger or equal ratio by the same monotonicity in flags.
This permits binary search for the first crossing time at each count.

At those times in order, count the still eligible answer words by
flag total. When the next time is $d$ steps later, each word with
$i$ flags has $\binom d{j-i}$ extensions with $j$ flags. Record
and remove the newly crossing words. Multiply their counts by
$q_K(t,f)$ and sum. Independently, [T-4420's code](../audit-packets/decision.py)
recurses backwards from complete words for the boundary, counts
survivors at **every** draw and averages over a binomial total of
flags. The code requires exact equality of every boundary and full
risk across both implementations. Both use integers and fractions
until display. The risk concerns sampling and detection on a fixed
list of packets. It is conditional on the stated coverage, error
model and blinded order.
