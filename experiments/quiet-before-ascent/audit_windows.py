"""Alternate dynamic program over cutoff witnesses, using rank minima.
The two-state compression is specific to ordered window endpoints.
"""

from bisect import bisect_right, bisect_left
from pathlib import Path
import sys
import json
import numpy as np

MAX = 10**15


def witnesses(x, slots, L):
    n = len(slots)
    left = [a for a, b in slots]
    right = [b for a, b in slots]
    assert left == sorted(left) and right == sorted(right)
    assert all(a <= b for a, b in slots)
    pts = set(left)
    for a, b in slots:
        pts.update(x[i] + L for i in range(bisect_left(x, a - L), bisect_right(x, b - L)))
    # state (j,k): j slots have opened by the last witness, k slots covered.
    # cheapest = min total, against = min(total − count of points through last).
    cheapest = np.full((n + 1, n + 1), MAX, dtype=np.int64)
    against = cheapest.copy()
    cheapest[0, 0] = against[0, 0] = 0
    for t in sorted(pts):
        r = bisect_right(left, t)
        lft = bisect_left(right, t)
        if r <= lft:
            continue
        tick = bisect_right(x, t)
        bound = bisect_right(x, t - L)
        # Ignore a move that adds no new window. It cannot lower the union cost.
        opt = np.minimum(against[:r], cheapest[:r] - bound) + tick
        row = np.full(r + 1, MAX, dtype=np.int64)
        row[r - lft :] = opt[: lft + 1, : lft + 1].min(axis=0)
        for j in range(lft + 1, r):
            row[r - j :] = np.minimum(row[r - j :], opt[j, : j + 1])
        good = row < MAX // 2
        part = cheapest[r, : r + 1]
        part[good] = np.minimum(row[good], part[good])
        other = against[r, : r + 1]
        other[good] = np.minimum(other[good], row[good] - tick)
    return np.minimum.accumulate(cheapest.min(axis=0)[::-1])[::-1].tolist()


def achievable(x, slots, L, delete=()):
    """Directly count slots with a quiet stretch after removing the designated points."""
    keep = set(delete)
    assert len(keep) == len(delete) and all(0 <= i < len(x) for i in keep)
    flags = set()
    start = -MAX * 100
    for idx, v in enumerate(x + [MAX * 100]):
        if idx in keep:
            continue
        if start + L < v:
            for i, (a, b) in enumerate(slots):
                if a < v and b >= start + L:
                    flags.add(i)
        start = v
    return len(flags)


def audit(repo, folder, root):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from audit_raw import read, M

    streams = {x.name: x for g in read(repo, folder) for x in g}
    answer = json.loads((root / "windows.json").read_text())
    trace = json.loads((root / "exclusions-private.json").read_text())
    goals = {
        v["A"]: v for g in json.loads((root / "events/base-private.json").read_text()) for v in g
    }
    checked = 0
    for name, r in answer.items():
        low, high, duration = r["timing"]
        length = duration * M
        costs = [0]
        after = 0
        for row in r["directions"]:
            a = streams[row["name"]]
            g = goals[a.name]
            b = streams[g["B"]]
            shifted = [y // 4 - a.offset + b.offset for y in g["targets"]]
            slots = []
            for t in shifted:
                u = max(a.on * M + length, t - high * M)
                v = min(t - low * M, a.off * M - 1)
                if u <= v:
                    slots.append((u, v))
            assert len(slots) == row["finite"]
            w = witnesses(a.x, slots, length)
            assert w == row["costs"][: len(slots) + 1], (name, a.name, w, row["costs"])
            checked += len(w)
            assert achievable(a.x, slots, length) == sum(q == 0 for q in w[1:]) == row["hits"]
            if trace[name]:
                after += achievable(a.x, slots, length, trace[name][a.name])
            costs = [
                min(
                    costs[i] + w[k - i]
                    for i in range(max(0, k - len(w) + 1), min(len(costs), k + 1))
                )
                for k in range(len(costs) + len(w) - 1)
            ]
        assert costs == [x for x in r["budgets"] if x is not None]
        if trace[name]:
            assert after >= 115 and sum(map(len, trace[name].values())) == costs[115]
        print(name, "verified", len(costs) - 1, "slots; hits after half-cost exclusions", after)
    print("directional costs compared", checked)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    audit(*map(Path, sys.argv[1:]))
