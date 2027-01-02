"""How far down the likeness of other whales can go if only the number of returns in each class of spacing
difference is known, not which pairs they are. Asked by @abarsegov. After the score.

In every class the pairs that pull the likeness up most are called returns, up to the class's share (classes.txt).
Pairs may be split in parts, and labels need not agree between pairs, so this is a limit and not a sorting of whales."""
import numpy as np

from score import NEAR, Trains

T = Trains()
z = T.usual(T.y)
i, j = T.pairs(NEAR)
both = np.bincount(np.r_[i, j], minlength=len(z))
w = 1 / np.sqrt(both[i] * both[j])
x, d = w * z[i] * z[j], w * (z[i] ** 2 + z[j] ** 2) / 2
gap = abs(T.sp[i] - T.sp[j])
c = np.digitize(gap, [0.04, 0.15, 0.3, 1.0], right=True)
A = gap >= 0.15
print(f"A: {A.sum()} pairs, likeness {x[A].sum() / d[A].sum():+.3f}")
# shares of returns in the three classes of A, from classes.txt
for name, share in (("trains in turn", (0.30, 0.11, 0.06)), ("overlapping trains", (0.31, 0.18, 0.11))):
    for side, sign in (("lowest", 1), ("highest", -1)):
        O = x[A].sum() / d[A].sum()
        for _ in range(50):                          # Dinkelbach steps for the best ratio
            out = np.zeros(len(x), bool)
            for k, q in zip((2, 3, 4), share):
                p = np.flatnonzero(A & (c == k))
                out[p[np.argsort(-sign * (x[p] - O * d[p]))[:round(q * len(p))]]] = True
            O = x[A & ~out].sum() / d[A & ~out].sum()
        print(f"one whale sampled by {name}: {side} likeness left {O:+.3f}")
