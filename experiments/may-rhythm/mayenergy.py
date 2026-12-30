"""Which alternative high-energy centers can defeat the S04 duration exclusion?"""

import itertools
import sys
from fractions import Fraction as F
from math import prod, sqrt
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maydistance as md
from common import pinned, table

RATE = md.RATE
SITES = ("R1", "R2", "S1", "S2")
FLOORS = tuple(F(v) for v in (".1", "0", ".01", ".03", ".05", ".2", ".25", ".5", "1"))
ERRORS = tuple(F(v) for v in (".5", "0", "1", "1.5", "2"))
GAP = 20 * md.G


def eligible(folder, marks, peaks, k, line, pos, r):
    n = 2 * r + 1
    ref = (k, line, pos)
    b = int(marks[k, line, 1] * RATE)
    m = int(marks[ref] * RATE)
    q = int(peaks[ref] * RATE)
    lower = q - 7200 - r
    upper = m + 180
    assert m - 10800 <= lower < q - r <= q + r < upper
    with sf.SoundFile(pinned(folder, md.STEMS[k] + ".flac")) as s:

        def read(i, j):
            assert 0 <= i < j <= len(s)
            s.seek(i)
            x = s.read(j - i, dtype="int16").astype("int64")
            assert len(x) == j - i
            return x

        back = read(b - 10800, b - 1260)
        data = read(lower, upper)

    def energy(x):
        # n^2 * variance, including for the background. Max n=85 here.
        return n * (x * x).sum(axis=1) - x.sum(axis=1) ** 2

    assert abs(back).max() < 32767
    noise = sorted(map(int, energy(back[: len(back) // n * n].reshape(-1, n))))
    mid = len(noise) // 2
    twice = noise[mid] + noise[~mid]
    assert twice > 0
    frames = np.lib.stride_tricks.sliding_window_view(data, n)
    good = np.max(abs(frames), axis=1) < 32767
    powers = energy(frames)
    denom = int(powers[7200])
    assert good[7200] and denom > 0 and np.all(powers >= 0)
    # e / median >= 10^(6/10). Avoid logs, floating ties and int64 powers.
    rhs = 1000 * twice**5
    choices = [
        (j - 7200, F(int(p), denom))
        for j, p in enumerate(powers)
        if good[j] and (2 * int(p)) ** 5 >= rhs
    ]
    assert all(-7200 <= d <= m + 179 - r - q for d, _ in choices)
    return choices


def endpoint(choices, base, error, cut2):
    """Extrema are attained independently. A passing order can still be spurious."""
    ticks = [[d for d, p in seq if p >= cut2] for seq in choices]
    ans = {"combinations": prod(map(len, ticks))}
    for site, seq in zip(SITES, ticks, strict=True):
        ans[site + "_n"] = len(seq)
        for key, j in (("min", 0), ("max", -1)):
            ans[site + "_" + key + "_ticks"] = seq[j] if seq else ""
    for a in "RS":
        for name in ("limit_ms", "minus_needed_ms", "first"):
            ans[a + "_" + name] = ""
    if any(not seq for seq in ticks):
        return ans
    u, v, w, z = ticks
    x, y = base
    xmin, xmax = x + F(v[0] - u[-1], RATE), x + F(v[-1] - u[0], RATE)
    ymin, ymax = y + F(z[0] - w[-1], RATE), y + F(z[-1] - w[0], RATE)
    assert 0 < xmin <= xmax and 0 < ymin <= ymax
    e = 2 * error * md.MS
    rate = F(20, 10**6)
    for key, hi, lo in (("R", xmax, ymin), ("S", ymax, xmin)):
        limit = (hi + e) / (1 - rate) - (lo - e) / (1 + rate)
        args = (hi, lo) if key == "R" else (lo, hi)
        passed = int(limit >= GAP)
        assert md.bound(*args, ms=error)[key + "_first"] == passed
        ans[key + "_limit_ms"] = round(float(limit * 1000), 9)
        ans[key + "_minus_needed_ms"] = round(float((limit - GAP) * 1000), 9)
        ans[key + "_first"] = passed
    return ans


def threshold(sets, base, order):
    """All membership changes occur just above observed squared RMS ratios."""
    levels = sorted({p for seq in sets for _, p in seq})

    def test(t):
        return bool(endpoint(sets, base, ERRORS[0], t)[order + "_first"])

    assert levels and levels[0] > 0
    lo = -1
    hi = len(levels)
    while hi - lo > 1:
        m = (lo + hi) // 2
        if test(levels[m]):
            lo = m
        else:
            hi = m
    assert lo < 0 or test(levels[lo])
    assert hi == len(levels) or not test(levels[hi])
    left = levels[lo] if lo >= 0 else None
    right = levels[hi] if hi < len(levels) else None
    assert bool(left) == test(0)
    return {
        "order": order,
        "survives_at_zero": int(bool(left)),
        "max_squared": str(left) if left else "",
        "max_rms": round(sqrt(left), 11) if left else "",
        "next_squared": str(right) if right else "",
        "next_rms": round(sqrt(right), 11) if right else "",
    }


def main(folder, out):
    _, marks, ap = md.read(folder)
    peaks = ap[90]
    grid = []
    cuts = []
    for pos, r in itertools.product((3, 1, 2), (21, 10, 42)):
        observed = [
            eligible(folder, marks, peaks, k, line, pos, r) for k in (0, 1) for line in (2, 6)
        ]
        base = md.durations(peaks, pos)
        for scope in ("earlier", "extended"):
            sets = [
                [item for item in seq if scope == "extended" or item[0] <= 0] for seq in observed
            ]
            for f, e in itertools.product(FLOORS, ERRORS):
                row = dict(
                    position=pos,
                    radius=r,
                    scope=scope,
                    rms=float(f),
                    mark_ms=float(e),
                    **endpoint(sets, base, e, f * f),
                )
                grid.append(row)
                if (pos, r, f, e) == (3, 21, FLOORS[0], ERRORS[0]):
                    print("primary" if scope == "earlier" else "extended", *row.values())
            if pos == 3 and r == 21:
                for order in "RS":
                    cut = dict(scope=scope, **threshold(sets, base, order))
                    cuts.append(cut)
                    print("threshold", *cut.values())
    assert len(grid) == 810 and len(cuts) == 4
    table(out, "may-energy.tsv", grid)
    table(out, "may-energy-cuts.tsv", cuts)
    print(
        "Bounds for energy-supported centers. Same-emission, direct-path and clock assumptions required."
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
