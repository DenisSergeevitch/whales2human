"""Correction after the score, found by @yesetsissenov in our #1577: a gap in the record is no surfacing.

listener_map.Whale reads unknown seconds as 0 m. sw15_091a skips 11 s deep in a dive. Here the last depth is held and
the fit takes safe steps, then any script runs:

gap.py listener_map S06 clall.txt retag.csv      gap.py trimmed ...      gap.py checks ...
"""
import importlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener_map  # noqa: E402

planned = listener_map.Whale.__init__


def held(self, first, z):
    planned(self, first, z[np.maximum.accumulate(np.where(np.isnan(z), 0, np.arange(len(z))))])


def logistic(X, y, off, ridge=1.):
    """The same fit with steps that must improve it. With the gap held, two fits of the planned version ran away; all planned ones had converged."""
    b, R = np.zeros(X.shape[1]), np.eye(X.shape[1]) * ridge
    R[0, 0] = 1e-6

    def loss(b):
        e = off + X @ b
        return np.logaddexp(0, e).sum() - y @ e + b @ R @ b / 2
    now = loss(b)
    for _ in range(200):
        p = 1 / (1 + np.exp(-np.clip(off + X @ b, -30, 30)))
        s = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + R, X.T @ (y - p) - R @ b)
        step = 1.
        while step > 1e-9 and loss(b + step * s) > now:
            step /= 2
        b = b + step * s
        new = loss(b)
        if now - new < 1e-9:
            break
        now = new
    return b


listener_map.logistic = logistic
listener_map.Whale.__init__ = held                                     # at import, so that worker processes get it too

if __name__ == "__main__":
    name, sys.argv = sys.argv[1], sys.argv[1:]
    importlib.import_module(name).main()
