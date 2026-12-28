"""Count timing shapes in the two development periods. Python 3.12 and NumPy."""
import csv
import hashlib
import io
import sys
from collections import Counter, defaultdict, namedtuple
from datetime import date
from fractions import Fraction as F
from pathlib import Path

import numpy as np

# Audit hashes for the original annotation bytes and the original order of MTT.
# Last two fields pin its cached code sums and run outcomes (CSV with LF).
PINS = {
    "01": ("6e110349f0a0ce8eca73e4308e66727e64bc61897ef103efc47e24e39901d103",
           "baa922d0a2e4a2f7c0047c0819b048bd616569119664a9595ee8e3cf0985810a",
           "52cb9ae88e67fa254d939133c481a552641e487bcd0eeb5104d2c555d9b222f3",
           "fd7fba095c11453128122f051c618992ce7d328e229295066627baeda3fce875"),
    "02": ("e3ad2577a39c042d3c12631f96d3029937bd0582cdc97acac6064afd6ce8b4ac",
           "0b924a4d4e5eb0cc1315e0750e29dd619952f96d9578b4dd22a9630d85ab995e",
           "971d5197223dcbe87746664e2d10cebfb4987fba4c764be3f03484f814db7127",
           "732162955f31af2e84243451b1ba3527799e5fb9bdc8186e138b7041d5c22ae2")
}
# Stored days have spacing 2**-33. A difference times 86400 seconds is
# exactly representable in these units. Use integer inequalities throughout.
U = 2**26
Run = namedtuple("Run", "period day group n bin flags main strict stable")


def verify(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Unexpected input. Rebuild the pinned two-period cache.")


def hit(g):
    """Grow a prefix until a qualifying ending or the first failed gap."""
    for i in range(len(g)-4):
        a, b, c = g[i], g[i+1], g[i+2]
        if not (2*U <= 25*a <= 5*U and 23*a <= 25*b <= 27*a):
            continue
        if not 23*(a+b) <= 50*c <= 27*(a+b):
            continue
        s = a+b+c
        if not 6*U <= 25*s <= 15*U:
            continue
        for j in range(i+3, min(len(g), i+11)):
            x = g[j]
            if not (93*g[j-1] <= 100*x <= 190*g[j-1] and 20*x <= 9*U):
                break
            if j >= i+4 and 5*x >= 2*s:
                return 1
    return 0


def recount(g):
    """Independently try each window length, comparing deviations to sums."""
    for first in range(len(g)-4):
        if not 80*U <= 1000*g[first] <= 200*U:
            continue
        for length in range(5, min(11, len(g)-first)+1):
            v = g[first:first+length]
            total = sum(v[:3])
            if not 240*U <= 1000*total <= 600*U or 10*v[-1] < 4*total:
                continue
            if any(100*abs(j*v[j]-sum(v[:j])) > 8*sum(v[:j]) for j in (1, 2)):
                continue
            if all(1000*y <= 450*U and 93*x <= 100*y <= 190*x
                   for x, y in zip(v[2:], v[3:])):
                return 1
    return 0


def timing(root, period):
    t = np.load(root/f"mtt{period}.npy", allow_pickle=False)
    order = np.load(root/f"rows{period}.npy", allow_pickle=False)
    assert np.array_equal(np.sort(order), np.arange(len(t)))
    verify(t[np.argsort(order)].astype("<f8").tobytes(), PINS[period][1])
    assert np.isfinite(t).all() and np.all(np.diff(t) > 0)
    starts = np.r_[0, np.flatnonzero(np.diff(t)*86400 > 1.5)+1]
    ends = np.r_[starts[1:], len(t)]
    index = np.repeat(starts, ends-starts)
    ticks = (t-t[index])*86400*U
    assert np.array_equal(ticks, ticks.astype(np.int64))
    # Link consecutive dates crossed by any run, including excluded runs.
    days = t.astype(np.int64)
    cuts = set(starts.tolist())
    group = {int(days[0]): int(days[0])}
    for j in np.flatnonzero(np.diff(days))+1:
        group[int(days[j])] = int(days[j]) if j in cuts else group[int(days[j-1])]
    flags = {}
    totals = Counter()
    for i, j in zip(starts, ends):
        n = int(j-i)
        if n < 6:
            continue
        g = np.diff(ticks[i:j]).astype(np.int64).tolist()
        ordered = sorted(g)
        # Twice the median of n-1 gaps.
        med2 = ordered[(n-2)//2] + ordered[(n-1)//2]
        views = [g, g[::-1]]
        if n >= 8:
            v = ticks[i:j].astype(np.int64).tolist()
            for left, right in ((n//3, 2*n//3), (n//2-1, n//2)):
                kept = v[:left] + v[left+1:right] + v[right+1:]
                views.append([b-a for a, b in zip(kept, kept[1:])])
        result = tuple(map(hit, views))
        assert result == tuple(map(recount, views))
        flags[i] = (int(j), med2*10//U, result)
        totals.update(dict(enumerate(result)))
    print(period, "all runs", len(starts), "at least 6", len(flags), "at least 8", int(sum(ends-starts >= 8)),
          "all hits F R separated block", *(totals[k] for k in range(4)))
    return t, starts, ends, group, flags


def attach(root, period, timed):
    t, starts, ends, groups, flags = timed
    pin = PINS[period]
    verify((root/f"annot{period}.mat").read_bytes(), pin[0])
    y = np.load(root/f"labels{period}.npy", allow_pickle=False)
    verify(y.tobytes(), pin[2])
    raw = (root/f"runs{period}.csv").read_bytes().replace(b"\r\n", b"\n")
    verify(raw, pin[3])
    rows = {int(r["start"]): r for r in csv.DictReader(io.StringIO(raw.decode()))}
    assert y.shape == t.shape and not np.intersect1d(t, t[y > 0]+1).size
    one, three, mixed, double = [np.add.reduceat(y == code, starts) for code in (1, 3, 4, 6)]
    keep = (ends-starts >= 3) & ((one+three+mixed+double) > 0)
    assert set(rows) == set(starts[keep])
    runs = []
    for k in np.flatnonzero(keep):
        i, j = int(starts[k]), int(ends[k])
        r = rows[i]
        n, d = j-i, int(t[i])
        a, b, c, e = one[k], three[k], mixed[k], double[k]
        policies = [(a, b+e), (a, b), (a+c, b+e), (a, b+e+c)]
        decisions = [1 if z == 0 and x >= 3 and 5*x >= 4*n else
                     3 if x == 0 and z >= 3 and 5*z >= 4*n else 0 for x, z in policies]
        stable = decisions[0] if len(set(decisions)) == 1 else 0
        assert decisions + [stable] == [int(r[f]) for f in ("main", "strict", "as1", "as3", "stable")]
        assert int(r["stop"]) == j and str(date.fromordinal(d-366)) == r["day"]
        assert str(date.fromordinal(groups[d]-366)) == r["group"]
        if n >= 6:
            stop, bucket, bits = flags[i]
            assert stop == j
            runs.append(Run(period, r["day"], (period, r["group"]), n, bucket, bits,
                            decisions[0], decisions[1], stable))
    print(period, "annotated runs >=3 and >=6", len(rows), len(runs))
    return runs


def rates(rows, width):
    return [F(sum(r.flags[i] for r in rows), len(rows)) for i in range(width)] if rows else []


def support(rows, width):
    cells = defaultdict(lambda: {1: [], 3: []})
    for r in rows:
        cells[r.period, r.n, r.bin][r.stable].append(r)
    paired = [x for x in cells.values() if x[1] and x[3]]
    weights = [min(len(v[1]), len(v[3])) for v in paired]
    total = sum(weights)
    counts = [sum(len(v[c]) for v in paired) for c in (1, 3)]
    result = []
    if total:
        for c in (1, 3):
            per_cell = [rates(cell[c], width) for cell in paired]
            result.extend(sum(w*v for w, v in zip(weights, col))/total for col in zip(*per_cell))
        p, q = result[0]-result[1], result[width]-result[width+1]
        result.extend([p, q, p-q])
    return len(paired), total, counts, result


def fmt(x):
    return f"{100*float(x):.5f}"


def report(all_rows, minimum):
    width = 2 if minimum == 6 else 4
    rows = [r for r in all_rows if r.n >= minimum]
    print("n >=", minimum, "order F R" + (" separated block" if width == 4 else ""))
    for p in ("01", "02", "both"):
        selected = [r for r in rows if p == "both" or r.period == p]
        for policy in ("stable", "main", "strict"):
            for c in (1, 3):
                v = [r for r in selected if getattr(r, policy) == c]
                stats = rates(v, width)
                print(p, policy, c, "runs", len(v), "hits",
                      *(sum(r.flags[j] for r in v) for j in range(width)),
                      "per100", *([fmt(x) for x in stats] or ["NA"]),
                      "F-R", fmt(stats[0]-stats[1]) if stats else "NA")
        fixed = [r for r in selected if r.stable]
        m, w, counts, result = support(fixed, width)
        totals = Counter(r.stable for r in fixed)
        omitted = [fmt(1-F(k, totals[c])) if totals[c] else "NA" for c, k in zip((1, 3), counts)]
        print(p, "shared cells weight kept1 kept3 omitted_pct1 omitted_pct3", m, w, *counts, *omitted)
        print(p, "weighted per100 1 then 3 then F-R1 F-R3 difference",
              *([fmt(x) for x in result] or ["NA"]))
    stable = [r for r in rows if r.stable]
    daily = defaultdict(list)
    for r in stable:
        daily[r.period, r.day, r.stable].append(r)
    print("stable first days with any hit: period day species runs counts per100")
    for key, values in sorted(daily.items()):
        stats = rates(values, width)
        if any(stats):
            print(*key, len(values), *(sum(r.flags[i] for r in values) for i in range(width)),
                  *(fmt(v) for v in stats))
    print("stable contributing days", len({(r.period, r.day) for r in stable}))
    groups = sorted({r.group for r in stable})
    weighted, raw, absent = [], [], []
    for g in groups:
        subset = [r for r in stable if r.group != g]
        _, _, _, comp = support(subset, width)
        if comp:
            weighted.append(comp)
        else:
            absent.append(g)
        one, three = [rates([r for r in subset if r.stable == c], width) for c in (1, 3)]
        if one and three:
            p, q = one[0]-one[1], three[0]-three[1]
            raw.append(one+three+[p, q, p-q])
    print("linked groups", len(groups), "lost support", len(absent), *absent)
    for name, seq in [("raw", raw), ("weighted", weighted)]:
        print("drop-group", name, "per100 ranges 1 then 3 then F-R1 F-R3 difference",
              *([fmt(min(z))+".."+fmt(max(z)) for z in zip(*seq)] or ["NA"]))
    if minimum == 6:
        print("positive 1 and positive difference on full support and every omission",
              bool(result) and not absent and all(q[-3] > 0 and q[-1] > 0 for q in weighted+[result]))


def main(root):
    if not __debug__:
        raise RuntimeError("Use assertions")
    timed = {p: timing(root, p) for p in PINS}
    records = [r for p in PINS for r in attach(root, p, timed[p])]
    for minimum in (6, 8):
        report(records, minimum)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
