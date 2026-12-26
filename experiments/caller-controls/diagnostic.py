"""Post-score checks in diagnostic.md. This program does not choose new forecasts."""

import csv
import itertools
import sys
from bisect import bisect_left, bisect_right
from math import exp, log
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

EPS = 1e-7


def contrasts(rows):
    def avg(key):
        return mean(float(x[key]) for x in rows)

    d = avg("D") - avg("cD")
    return [len(rows), *[round(x, 4) for x in (d, d - avg("P") + avg("cP"), avg("gain"), avg("cgain"))]]


def selection(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    p, q = [[r for r in rows if r["mode"] == mode and r["rank"]] for mode in ("primary", "search")]
    keep = {r["run"] for r in p}
    print("n, raw, adjusted, gain, control gain")
    print("search", *contrasts(q))
    print("search on primary trains", *contrasts([r for r in q if r["run"] in keep]))
    print("primary", *contrasts(p))
    print("primary without 2 and 7", *contrasts([r for r in p if r["run"] not in ("2", "7")]))
    old = {r["run"]: r["control_k"] for r in q}
    print("rematched targets", *[r["run"] for r in p if old[r["run"]] != r["control_k"]])
    return {int(r["run"]): r for r in p}


def nearby(x, lo, hi):
    return x[bisect_left(x, lo) : bisect_right(x, hi)]


def pieces(low, high, b, blocked, rb, d, threshold):
    # Include every possible change in the screens and in the slope of marked seconds.
    cuts = {low, high}
    for seq, shifts in [
        (b, (0, threshold)),
        (blocked, (-120, 120)),
        (rb.lo, (-d, 3, 63)),
        (rb.hi, (-d, 3, 63)),
    ]:
        for delta in shifts:
            cuts.update(z + delta for z in nearby(seq, low - delta, high - delta))
    x = sorted(cuts)
    if len(x) == 1:
        yield low, high
    yield from itertools.pairwise(x)


def admitted(x, y, d, blocked, rb, r):
    if bisect_left(blocked, y - 120 + EPS) < bisect_right(blocked, x + 120 - EPS):
        return False
    m = bisect_right(rb.lo, x + d - EPS) - 1
    if m >= 0 and rb.hi[m] > y + d + EPS:
        return False
    dx, dy = [rb.before(t - 3) - rb.before(t - 63) for t in (x, y)]
    return max(dx, dy) >= r.rc - 15 - EPS and min(dx, dy) <= r.rc + 15 + EPS


def common_time(x, y, d, b, left, right, threshold, blocked, rb, r):
    # An upper bound within each possible previous B gap separately.
    for j in range(left, right + 1):
        lo = max(x, b[j] - EPS)
        hi = min(y, b[j + 1] + EPS) if j + 1 < len(b) else y
        if r.g > 0:
            lo = max(lo, b[j] + threshold - EPS)
        else:
            hi = min(hi, b[j] + threshold + EPS)
        if lo <= hi and admitted(lo, hi, d, blocked, rb, r):
            return True
    return False


def ceiling(c, r, marks, series, veto, rc, starts):
    """For this real train, return a verified anchor rank or an upper-bound flag."""
    s = c["sender"]
    a, b = marks[s], marks[1 - s]
    A, B = series[s], series[1 - s]
    ta, _, _, ma, _, _ = A
    tb, z, _, mb, _, _ = B
    blocked, rb = veto[1 - s], rc[1 - s]
    assert not r.on_b
    wait = max(ts[j] for ts, j in zip(marks, c["last"])) + 10 - r.t
    possible = refined = False
    for h in range(1, len(tb) - (r.k - r.h)):
        k = h + r.k - r.h
        H, K = tb[h], tb[k]
        j = bisect_right(ta, H) - 1
        if j < 0 or H - ta[j] >= 60 or (mb[h] and mb[h - 1] and ma[j]) != r.base:
            continue
        change = z[h] - z[h - 1]
        if abs(z[h] - r.z) > 100 or abs(change - r.v) > 20:
            continue
        if (change > 0) - (change < 0) != (r.v > 0) - (r.v < 0):
            continue
        lo = max(H + 63, K - 60 - wait, r.t - 3600) - EPS
        hi = min(H + 123, K - wait, r.t + 3600) + EPS
        if hi < lo:
            continue
        for u, i, p in nearby(starts[s], (lo - 3,), (hi + 3, len(a))):
            d = a[i + 2] - u
            low, high = max(u - 3, lo), min(u + 3, hi, K - d + EPS)
            if high < low or a[i + 11] >= K:
                continue
            threshold = p * exp(0.2 if r.g > 0 else -0.2)
            for x, y in pieces(low, high, b, blocked, rb, d, threshold):
                # Each rejection excludes the entire closed piece, with extra slack.
                left = max(0, bisect_left(b, x - EPS) - 1)
                right = bisect_right(b, y + EPS) - 1
                if right < 0 or (r.g > 0 and y - b[left] < threshold - EPS):
                    continue
                if r.g < 0 and x - b[right] > threshold + EPS:
                    continue
                if not admitted(x, y, d, blocked, rb, r):
                    continue
                possible = True
                refined |= common_time(x, y, d, b, left, right, threshold, blocked, rb, r)
                dx, dy = [rb.before(t - 3) - rb.before(t - 63) for t in (x, y)]
                probes = [(x + y) / 2, x, y, (3 * x + y) / 4, (x + 3 * y) / 4]
                if dy != dx:
                    centre = (max(min(dx, dy), r.rc - 15) + min(max(dx, dy), r.rc + 15)) / 2
                    probes.append(x + (y - x) * (centre - dx) / (dy - dx))
                for v in probes:
                    j = bisect_left(b, v) - 1
                    if j < 0 or abs(v - u) > 3 or abs(v - r.t) > 3600:
                        continue
                    g = log((v - b[j]) / p)
                    if abs(g) <= 0.2 or g * r.g <= 0 or nearby(blocked, v - 120, v + 120):
                        continue
                    q = score.history(A, B, rc[s], rb, v, p, g, a[i + 2], v + d, wait, 0)
                    if q and (q.h, q.k) == (h, k) and not q.on_b and abs(q.rc - r.rc) <= 15:
                        assert refined
                        return i + 1, True, True
    return None, possible, refined


def main(clicks, minutes, archive, path):
    primary = selection(path)
    cases, marks, series, veto = score.real_cases(clicks, minutes)
    rc = score.annotations(archive)
    starts = [list(score.anchors(a)) for a in marks]
    lower, upper, tight, labels = [], [], [], []
    for c in cases:
        n, s = c["run"], c["sender"]
        mode, r, i, q, rows, _ = next(score.match(c, marks, series, rc, veto, starts))
        assert mode == "primary" and (n in primary) == bool(rows)
        if rows:
            assert int(primary[n]["rank"]) == i + 1
            surface = series[1 - s][5]
            for all_minutes in (True, False):

                def clear(h, k, labels=surface, whole=all_minutes):
                    return not (any(labels[h - 1 : k + 1]) if whole else labels[h] or labels[k])

                labels.append(
                    (
                        all_minutes,
                        n,
                        c["first"],
                        clear(r.h, r.k),
                        clear(q.h, q.k),
                        any(clear(h, k) for h, k in rows),
                    )
                )
        rank, possible, refined = ceiling(c, r, marks, series, veto, rc, starts)
        assert not rows or rank
        if rank:
            lower.append((n, rank))
        if possible:
            upper.append(n)
        if refined:
            tight.append(n)
    for all_minutes in (True, False):
        subset = [v for v in labels if v[0] == all_minutes]
        print("clear", "h-1 through k" if all_minutes else "h and k")
        for label, test in [
            ("actual", lambda a, b, c: a),
            ("chosen control", lambda a, b, c: b),
            ("both chosen", lambda a, b, c: a and b),
            ("both possible", lambda a, b, c: a and c),
        ]:
            keep = [(n, first) for _, n, first, a, b, c in subset if test(a, b, c)]
            print(label, "A-first", sum(f for _, f in keep), "runs", *(n for n, _ in keep))
    print("free control delay witnesses (run, A rank)", lower)
    print("support lower and upper", len(lower), len(upper), "possible runs", *upper)
    print("refined upper", len(tight), "possible runs", *tight)


if __name__ == "__main__":
    main(*sys.argv[1:])
