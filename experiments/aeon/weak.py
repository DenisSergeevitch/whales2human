"""Do two whales agree less in course only because their drift is badly measured? Exploratory, after the scores.

    python3 weak.py inner-tracks.csv.gz course-tracks.csv.gz

z is a drift divided by its error. If a whale's z is small, the sign of its drift may be wrong, with probability P(-|z|). So a likeness that is the same
for all pairs shows less in pairs with a small z. The likeness is taken from the pairs in which both |z| are 2 or more, and foretold for the others."""
import sys
from math import erf, sqrt

import numpy as np

import aeon as A
import far as F

sure = np.vectorize(lambda z: erf(abs(z) / sqrt(2)))       # 1 - 2 P(wrong sign)

if __name__ == "__main__":
    files = {}
    for path in sys.argv[1:]:
        files.update(F.read(path)[0])
    day, x = F.pairs(files)
    c, a, b = x[:, 0], x[:, 1], x[:, 2]
    s, w, e, low = np.sign(c * a * b), abs(c), sure(a) * sure(b), np.minimum(abs(a), abs(b))
    like = None
    for name, k in (("both |z| 2 or more", low >= 2), ("the smaller |z| 1 to 2", (low >= 1) & (low < 2)), ("the smaller |z| below 1", low < 1)):
        u, i = np.unique(day[k], return_inverse=True)
        (lo, hi), _ = A.interval(u, np.bincount(i, (w * s)[k]), np.bincount(i, w[k]))
        seen, clear = np.average(s[k], weights=w[k]), np.average(e[k], weights=w[k])
        like = seen / clear if like is None else like
        print(f"{name:24s} {k.sum():4d} pairs: drifts agree {seen:+.2f} ({lo:+.2f} to {hi:+.2f}), by the error alone {like * clear:+.2f}")
