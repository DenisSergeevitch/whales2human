"""T-95 on a mended table. What do the 257 marks that S160W lacks change on our page?

python3 -I -O experiments/buzz_recency_marks.py PUBLISHED MENDED

PUBLISHED is the pinned R data file. MENDED is one of the two copies that
experiments/buzz-marks/plots.py of #2964 writes: "filled" with the marks put
back, "dropped" with the dives that lost five or more taken out of the baseline.
buzz_recency.py asserts the old result, so -O is needed. Its leave-one-out
lists are skipped: they name cases that open a direction, and both are open.
Then bound the gain that all four experiments can share in hindsight.
"""

from hashlib import sha256
from pathlib import Path
import sys
import warnings

import numpy as np
import rdata
from scipy.optimize import linprog
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I leaves this folder out
import buzz_recency as old  # noqa: E402

CHANGES = {(257, 0): "marks put back", (0, 487): "dives left out"}


def differences(published, mended):
    """Marks added and baseline minutes removed. Nothing else may differ."""
    if sha256(published.read_bytes()).hexdigest() != old.PIN:
        raise ValueError("The first file must be the pinned S160W table")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a, b = (rdata.read_rda(x) for x in (published, mended))
    one, two = a["mtab"], b["mtab"]
    for c in one.columns.drop("BUZZ_pres"):
        if not one[c].reset_index(drop=True).equals(two[c].reset_index(drop=True)):
            raise ValueError(f"Column {c} differs")
    y, z = (np.asarray(t["BUZZ_pres"], float) for t in (one, two))
    k, m = (np.asarray(t["fitBool_baseline"], bool) for t in (a, b))
    moved = ~((y == z) | (np.isnan(y) & np.isnan(z)))
    if (y[moved] != 0).any() or (z[moved] != 1).any() or (m & ~k).any():
        raise ValueError("Unexpected change")
    return int(moved.sum()), int((k & ~m).sum())


def primary(path):
    """The rounded paired forecast of the page, with its outcomes and contrasts."""
    rec = old.load(path)
    train = [(x, v[0]) for t in old.TRAIN for s, v in sorted(rec[t].items())
             if (x := old.b_features(rec[t], s)) is not None and v[0] in (0, 1)]
    tx, ty = map(np.array, zip(*train))
    keys, y, X, A, marks = old.sample(rec)
    g = np.array([k[0] for k in keys])
    p = old.paired(old.fit(tx, ty, 0, X), A, y, g)
    return y, logit(np.rint(old.P * p).clip(1, old.P - 1) / old.P), old.contrasts(marks) / old.L, g


def ceiling(y, eta, z, g):
    """Least gain over the four experiments, at its best: reached, and an upper bound.

    Each saving is concave in the weights, so every tangent lies above it.
    Weights run from 0 to 2. A best weight at 2 would make the bound void.
    """
    mean = lambda v: np.array([v[g == k].mean(axis=0) for k in old.PAIRS])  # noqa: E731
    w, best, low, planes, right = np.zeros(9), None, -np.inf, [], []
    for _ in range(400):
        gain = mean(old.loss(eta, y) - old.loss(eta + z @ w, y))
        slope = mean((y - expit(eta + z @ w))[:, None] * z)
        if gain.min() > low:
            low, best = gain.min(), w
        planes.append(np.column_stack([-1000 * slope, np.ones(4)]))
        right.append(1000 * (gain - slope @ w))
        lp = linprog([0] * 9 + [-1], A_ub=np.vstack(planes), b_ub=np.concatenate(right),
                     bounds=[(0, 2)] * 9 + [(None, None)])
        w, high = lp.x[:9], lp.x[9] / 1000
        if high - low < 1e-9:
            break
    if best.max() > 1.99:
        raise ArithmeticError("A weight stands at its limit")
    return low, high, best


if __name__ == "__main__":
    published, mended = map(Path, sys.argv[1:])
    print("Table:", CHANGES[differences(published, mended)])
    old.PIN = sha256(mended.read_bytes()).hexdigest()
    old.omissions = lambda *_: None
    old.run(mended)
    y, eta, z, g = primary(mended)
    for sign, name in ((1, "recent"), (-1, "old")):
        low, high, w = ceiling(y, eta, sign * z, g)
        print(f"Weights for {name} marks: all four gain at least {low:.8f}, never more than {high:.8f}, at", w.round(3))
