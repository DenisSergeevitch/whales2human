"""Anchor selection, prefix-only measurement, later pressure checks. Samples are PCM16."""

from dataclasses import dataclass

import numpy as np
import xlrd


def anchors(path, k, excluded=()):
    page = xlrd.open_workbook(path).sheet_by_index(0)
    may = path.name.startswith("sw")
    column = 4 if may else 0
    kept = []
    for i in range(int(may), page.nrows):
        if (path.stem, i + 1) in excluded:
            yield i + 1, "repeated", None
            continue
        a, c = (page.cell_value(i, j) for j in (column, column + 2))
        if not (isinstance(a, float) and isinstance(c, float)):
            yield i + 1, "missing", None
            continue
        a, c = round(a * (1000 * k)), round(c * (1000 * k))
        if any(abs(a - x) <= 15 * k and abs(c - z) <= 15 * k for x, z in kept):
            yield i + 1, "same_anchors", None
            continue
        kept.append((a, c))
        yield i + 1, "", (a, c)


def coverage(a, c, k, n):
    if not (0 <= a < n and 0 <= c < n):
        return "outside"
    if not 50 * k <= c - a <= 1000 * k:
        return "span"
    if a < 510 * k:
        return "past"
    if n - c < 510 * k:
        return "future"
    return ""


def energy(pcm, k, lo, hi):
    """Integer sums over k first differences centred at each sample in [lo,hi]."""
    assert 0 < lo - k // 2 <= hi - k // 2 and hi + k // 2 <= len(pcm)
    v = np.diff(pcm[lo - k // 2 - 1 : hi + k // 2].astype(np.int64))
    s = np.empty(len(v) + 1, dtype=np.int64)
    s[0] = 0
    np.cumsum(v * v, out=s[1:])
    e = s[k:] - s[:-k]
    assert len(e) == hi - lo + 1
    return e


@dataclass(frozen=True)
class Opening:
    x: int
    y: int
    z: int
    noise: float
    weakest: int

    @property
    def threshold(self):
        return max(10 * self.noise, self.weakest / 16)


def opening(prefix, a, c, k):
    assert len(prefix) == c + 4 * k
    start = a - 120 * k
    e = energy(prefix, k, start, c + 3 * k)

    def peak(l, r):
        return l + int(np.argmax(e[l - start : r - start + 1]))

    x = peak(a - 3 * k, a + 3 * k)
    z = peak(c - 3 * k, c + 3 * k)
    y = peak(x + 20 * k, z - 20 * k)
    weakest = int(min(e[t - start] for t in (x, y, z)))
    noise = max(1.0, float(np.median(e[: 100 * k : k])))
    p = Opening(x, y, z, noise, weakest)
    if min(y - x, z - y) < 25 * k or max(y - x, z - y) > 500 * k:
        return "gap", p
    if weakest < 4 * noise:
        return "weak", p
    return "", p


def saturated(pcm, p, k):
    return int(
        any(
            np.abs(pcm[t - 3 * k : t + 3 * k + 1].astype(np.int32)).max() >= 32760
            for t in (p.x, p.y, p.z)
        )
    )


def scan(pcm, p, k):
    """Future and earlier binary fields, indexed by integer-ms forecast centre."""

    def field(t, sign):
        y = (
            energy(pcm, k, t + 8 * k, t + 492 * k)
            if sign > 0
            else (energy(pcm, k, t - 492 * k, t - 8 * k)[::-1])
        )
        above = np.flatnonzero(y >= p.threshold)
        left = np.arange(461, dtype=np.int64) * k
        return np.searchsorted(above, left) != np.searchsorted(above, left + 24 * k, side="right")

    return field(p.z, 1), field(p.x, -1)


def outcome(field, d):
    # field index 0 is centred at 20 ms, index 460 at 480 ms.
    i = d - 20
    return tuple(int(field[j]) for j in (i, i - 30, i + 30))
