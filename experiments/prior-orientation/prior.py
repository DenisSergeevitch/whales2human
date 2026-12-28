"""Forward-only orientation estimates from raw tag-frame acceleration and depth.

Use Prior(A, p, fs).at(cut). cut is a sample count (exclusive index).
No deployment limits, repair tables or published posture enter this file.
The regression and angle conventions are from #2647, @sergey-nechaev.
"""
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'nose-axis'))
from axis import axis, between, blocks  # noqa: E402


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


@dataclass
class Estimate:
    start: int
    end: int
    release: int
    latest: np.ndarray
    mean: np.ndarray
    since: int


class Prior:
    def __init__(self, A, p, fs):
        p = np.asarray(p, float).ravel()
        A = np.asarray(A, float)
        self.size = len(p)
        assert A.shape == (self.size, 3)
        s = self.s = round(5 * fs)
        self.fs = fs
        valid = np.isfinite(p) & (p >= -5) & (p <= 2000)
        z = blocks(np.where(valid, p, np.nan), s)
        with np.errstate(invalid='ignore', divide='ignore'):
            G = self.G = unit(blocks(A, s))
        u = np.full(len(z), np.nan)
        u[1:-1] = (z[:-2] - z[2:]) * fs / (2 * s)
        good = np.isfinite(u) & np.isfinite(z) & np.isfinite(G).all(1)
        self.calm = good & (z < 3) & (abs(u) < 0.15)
        self.readable = []
        edges = np.flatnonzero(np.diff(np.r_[False, p > 10, False]))
        for a, b in edges.reshape(-1, 2):
            if not a or b == len(p) or b - a <= 300 * fs:
                continue
            if not valid[a-1:b+1].all() or p[a:b].max() <= 200:
                continue
            # The last complete block ends at (b // s)*s. Its gradient
            # needs the NEXT complete block, even if it extends past b.
            release = max(b + 1, (b // s + 1) * s)
            if release > len(p):
                continue
            k = np.arange(-(-a // s), b // s)
            k = k[good[k]]
            if len(k) < 100:
                continue
            odd = ((k - k[0]) * (s / fs) // 120).astype(int) % 2 == 1
            if min(odd.sum(), (~odd).sum()) < 4:
                continue
            with np.errstate(invalid='ignore', divide='ignore'):
                v, _, r2 = axis(G[k], u[k])
                gap = between(*[axis(G[j], u[j])[0] for j in (k[odd], k[~odd])])
            if not (r2 >= .8 and gap <= 10 and np.isfinite(v).all()):
                continue
            if not self.readable or between(self.readable[-1].mean, v) >= 10:
                total, since = v, a
            else:
                total = total + v
            self.readable.append(Estimate(a, b, release, v, unit(total), since))

    def at(self, cut):
        """Return (most recent estimate, perpendicular up), None if absent."""
        if not 0 <= cut <= self.size:
            raise ValueError("outside trace")
        state = next((x for x in reversed(self.readable) if x.release <= cut), None)
        if state is None:
            return None, None
        # Release block k only when (k+2)*s samples have been read.
        k = np.flatnonzero(self.calm[:max(0, cut // self.s - 1)])
        k = k[k * self.s + self.s // 2 >= state.since - 180 * self.fs]
        if len(k) < 12:
            return state, None
        up = np.median(self.G[k], axis=0)
        z = up - state.mean.dot(up) * state.mean
        return state, unit(z) if np.linalg.norm(z) > 1e-12 else None


def forward(nose, up, degrees=5.6):
    """The 5.6 degree pitch convention is inherited, not learned online."""
    a = np.deg2rad(degrees)
    return np.cos(a) * nose - np.sin(a) * up
