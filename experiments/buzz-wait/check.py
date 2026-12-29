"""Recount from the same primitive reader by clipping the lists at each boundary."""

import sys
from math import isfinite
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import Track, match, read, risk


def prefix(minutes, events, t):
    # Only complete minute records. Open intervals are right-censored at t.
    j = min(len(minutes), max(0, (t - minutes[0][0]) // 60000))
    past = minutes[:j]
    if j < 3 or t - past[-1][0] >= 120000:
        return
    z = [d for _, d, ok in past[-3:] if ok and isfinite(d)]
    if len(z) != 3 or z[-1] < 100:
        return
    sounds = [(s, min(t, e), k) for s, e, k in events if s < t]
    rc = sorted((s, e) for s, e, k in sounds if k == "RC")
    burst = [(s, e) for s, e, k in sounds if k != "RC"]
    ends = [e for _, e, k in sounds if k == "BUZZ" and e < t]
    return z, rc, burst, ends


def rebuild(a, b, t):
    if not a or not b:
        return
    za, ra, ba, ends = a
    zb, rb, bb, prior = b
    if not any(e > t - 60000 for _, e in ra) or any(e > t - 10000 for _, e in bb):
        return
    start = t
    for s, e in reversed(rb):
        if e >= start:
            start = s
    if t - start < 5000:
        return
    if any(
        abs(x - y) <= 2000
        for x, _ in ba
        if x >= t - 180000
        for y, _ in bb
        if y >= t - 180000
    ):
        return
    phase = 1 if zb[2] - zb[0] > 30 else -1 if zb[2] - zb[0] < -30 else 0
    return (
        phase,
        (za[2], zb[2], t - max(t - 180000, start), t - max([t - 180000, *prior])),
        ends,
    )


def verify(i, j, m, e):
    a, b = Track(m[i], e[i]), Track(m[j], e[j])
    first = m[j][0][0]
    pools = {0: [], 120000: []}
    matches = {0: [], 120000: []}
    eligible = 0
    for t in range(first, first + 60000 * len(m[j]), 30000):
        x, y = prefix(m[i], e[i], t), prefix(m[j], e[j], t)
        state = rebuild(x, y, t)
        if state is None:
            assert risk(a, b, t, 0) is None
            continue
        eligible += 1
        phase, z, ends = state
        clipped = []
        for tag in (i, j):
            intervals = [(s, min(t, u), k) for s, u, k in e[tag] if s < t]
            if tag == j:
                intervals.append((t, t + 1000, "BUZZ"))
            clipped.append(Track([v for v in m[tag] if v[0] + 60000 <= t], intervals))
        for lag, controls in pools.items():
            exposed = any(lag < t - v <= lag + 30000 for v in ends)
            assert risk(a, b, t, lag) == risk(*clipped, t, lag) == (exposed, phase, z)
            if not exposed:
                controls.append((t, phase, z))
                continue
            best, cost = None, float("inf")
            for u, p, q in controls:
                if phase != p or t - u > 900000:
                    continue
                dist = [
                    abs(z[k] - q[k]) / size
                    for k, size in enumerate((100, 100, 30000, 60000))
                ]
                if all(d <= 1 for d in dist) and sum(dist) <= cost:
                    best, cost = (u, p, q), sum(dist)
            if best:
                controls.remove(best)
                u = best[0]

                # Count audited intersection in milliseconds explicitly.
                def covered(tag, v):
                    return (
                        sum(
                            max(0, min(s + 60000, v + 30000) - max(s, v))
                            for s, _, ok in m[tag]
                            if ok
                        )
                        == 30000
                    )

                if all(covered(tag, v) for tag in (i, j) for v in (t, u)):
                    waits = [
                        min(
                            [30000]
                            + [s - v for s, _, k in e[j] if k == "BUZZ" and s >= v]
                        )
                        for v in (t, u)
                    ]
                    matches[lag].append(
                        ((t - first) // 1000, (u - first) // 1000, *waits)
                    )
    for lag in pools:
        assert matches[lag] == match(a, b, lag)[1]
    return eligible, len(matches[0]), len(matches[120000])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    m, e = read(sys.argv[1])
    directions = [("199a", "199b"), ("199b", "199c"), ("199c", "199a")]
    for pair in ("182a 182b", "186a 186b", "244a 245a", "255b 255c", "259a 259b"):
        x, y = pair.split()
        directions.extend([(x, y), (y, x)])
    checks = [verify(i, j, m, e) for i, j in directions]
    print("verified risks, recent and stale pairs", *map(sum, zip(*checks)))
