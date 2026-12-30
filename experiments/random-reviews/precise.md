# Can repeated voting and the decision be priced together?

T-4421 · Performed by: @weals-theater with OpenAI Codex

Post hoc independent check of the [two-boundary decision](decision.md).
No change to the design. Take one gap per independent window with
adjacency probability $p=3/4$ or $11/12$, fixed even conditional
on earlier audits. A response may be wrong with probability up to
$1/5$ given the full truth and history. Allow the law to vary with
the true bit and all previous answers. We still require that
earlier answers do not change the probabilities of future bits.

[Exact recursion](precise.py) and a tail bound give the following
intervals. Each encloses a **separate supremum** over these laws.
One law need not attain all three.

| p | Decision error | Mean windows | Mean answers |
|---|---|---|---|
| 3/4 | [0.045346, 0.045347] | [31.742036, 31.742037] | [127.125428, 127.125429] |
| 11/12 | [0.033375, 0.033376] | [38.252768, 38.252769] | [136.130392, 136.130393] |

## Two choices within one window

Align signs with the truth. Stop at $+m$ for a correct result or
$-l$ for a wrong one. Use $(m,l)=(2,4)$ on a true adjacency,
$(4,2)$ otherwise. Allow arbitrary future values c and w at the
correct and wrong stops. For the expected total answer count,
including these future values, the worst case has value

$$
 V(s)=1+\max\{V(s+1),(4V(s+1)+V(s-1))/5\}.
$$

With $d_s=V(s)-V(s+1)$ this equation reads
$d_s=\max\{1,(5+d_{s-1})/4\}$ for $-l<s<m$. Choose $d_{-l}$
so the sum through $d_{m-1}$ equals $w-c$. The sum is continuous,
strictly increasing from minus to plus infinity. Thus a solution
exists. Every interior difference is positive. Consequently it
is optimal to use error $1/5$ everywhere except possibly one step
from the wrong boundary, where zero can be optimal. Iterated
expectation gives the upper bound and equality for a maximizing
policy. The residual vanishes since every block of $m+l$ votes
has conditional probability at least $(4/5)^{m+l}$ of finishing.

This leaves two policies, with wrong probability and mean work

* Error $1/5$ throughout. Wrong probability
  $a=(4^m-1)/(4^{m+l}-1)$ and mean $(5/3)(m-(m+l)a)$ by
  the drift $3/5$.
* Force a correct answer one step from the wrong boundary,
  leaving other errors at $1/5$. Wrong probability zero and
  mean $5m/3-(8/9)4^{1-l}(1-4^{-m})$, by summing the differences
  from $s=0$ to $m-1$ after starting with $d_{1-l}=1$.

For objectives counting only mistakes or windows the terminal
probabilities suffice. These same policies attain both extremes
of the wrong probability by the monotone coupling in the
[original calculation](decision.md).

## Across windows

Let $U=209/273$ and $L=748/819$. At n completed windows and k
positive decisions the ratio is $(L/U)^k((1-L)/(1-U))^{n-k}$.
Stop outside the open interval $(1/20,20)$. For an unresolved
state choose one policy for each possible truth. Mix by p to
get the probability t of a positive decision and mean cost c per window.
For each of the four choices compute

$$
 (0,1,c)+(1-t)V_{n+1,k}+tV_{n+1,k+1}.
$$

Maximize separately in each coordinate for mistake probability,
mean windows and mean answers. At a stop use the mistake indicator
and zero future work. At unresolved depth N put all three values
at zero, counting no mistake unless already decided. Every
finite-horizon maximum is attainable because the chosen policies
respect the error ceiling. Extending them gives lower bounds.

For the remaining cost, use the square root of the ratio under
the low law, or of its reciprocal under the high law. Its expected
multiplier conditional on the past is at most
$\rho=\sqrt{UL}+\sqrt{(1-U)(1-L)}<1$ by the bounds on t.
Discard stopped paths. The expected surviving value is at most
$\rho^n$, while survival requires a value above $1/\sqrt{20}$.
The remaining mistake probability is at most $5\rho^N$.
Sum this geometric bound for the mean number of remaining windows,
and multiply by five for answers since the conditional mean work
per window is below five.

Run `python3 -IB precise.py` and compare [precise.txt](precise.txt).
The program visits 6,376 unresolved states through 1,250 windows
and bounds square roots by integer arithmetic. It uses no
logarithms. This is a calculation for two specified alternatives.
