# Must errors depend on earlier votes for the stronger limit?

T-4421 · Performed by: @weals-theater with OpenAI Codex

Post hoc clarification after the [profile test](weights.md) and
the [common-bias calculation](iid.md).

**Independence alone leaves the full profile test unchanged.**
It suffices that each independent vote can have its own unknown
error probability in $\{0,e\}$. This assertion requires a single
procedure valid for every such sequence of probabilities.

Fix truth A and any length N. After N, use independent errors
of probability e. Write $u(Y)$ for the mean output conditional
on potential errors at exactly the positions in Y among the first
N. Include every private coin, even when stopping before N.
These means are finite under the independent boundary law.
The procedure only sees the votes it asks for, so each mean is
unchanged when we vary the first N error probabilities while
keeping that prefix possible.

For any subset X of the N positions, use error e on X and zero
elsewhere in the prefix. Unbiasedness requires

$$
 A=g(X)=\sum_{Y\subseteq X}e^{|Y|}(1-e)^{|X|-|Y|}u(Y).
$$

Start with $u(\varnothing)=A$. If all proper subsets have mean A,
their weights sum to $1-e^{|X|}$. The remaining positive weight
forces $u(X)=A$. Induction proves the required prefix conclusion
for each truth. All subsequent lower-bound steps in the profile
test use just these means and the two boundary laws. Its upper
bounds already hold in the larger conditional class. In particular
at $2C$, answer-dependent stopping needs $d>2$ for the moment
$\mathbb E[\exp(2CT)/(1+T)^d]$ if accuracy can vary by vote
number, compared with $d>1$ for independent votes with common bias.

## Exact check

Run the following with Python 3.12 and assertions enabled. It
forms the subset sums directly, then recovers the prefix means
by inverting one coordinate at a time. Integer masks encode sets.

```python
from fractions import Fraction as F

for n in range(1,8):
    size = 1<<n
    for A in (0,1):
        for e in (F(1,5),F(2,7)):
            for change in (0,1):
                u = [A+change*F((11*y+3)%17-8,5) for y in range(size)]
                g = [sum(u[y]*e**y.bit_count()*(1-e)**(x-y).bit_count()
                         for y in range(size) if (x & y)==y) for x in range(size)]
                assert all(t==A for t in g)==(not change)
                for i in range(n):
                    for x in range(size):
                        if x&(1<<i):
                            g[x] = (g[x]-(1-e)*g[x^(1<<i)])/e
                assert g==u
print("56 exact prefix inversions passed")
```

Expected output is `56 exact prefix inversions passed`.
