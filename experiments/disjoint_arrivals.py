"""Can extra sounds rule out either wearer in #774? Same seven excerpts."""
import argparse
import runpy
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, combinations, product
from pathlib import Path

import numpy as np

base = runpy.run_path(str(Path(__file__).with_name("one_sided_range.py")))
Event, solve, models = (base[k] for k in ("Event", "solve", "MODELS"))
EPS = Decimal(".002")
TOL = 1e-6


def collect(root, blocks):
    sides = [[r for r in base["marks"](root / base["MARKS"]) if r.tag == tag]
             for tag in ("sw090a", "sw090b")]
    # All rows on these two tags have a complete prefix and at least four clicks.
    assert [len(s) for s in sides] == [333, 295]
    assert all(r.gaps and min(r.gaps) > 0 for side in sides for r in side)
    times = {r.line: tuple(accumulate(r.gaps, initial=r.t)) for side in sides for r in side}
    rec = {r.line: r.rec for side in sides for r in side}
    conflict = set()
    for side in sides:
        clicks = sorted((t, r.line) for r in side for t in times[r.line])
        for k, (t, i) in enumerate(clicks):
            for u, j in clicks[k+1:]:
                if u-t > EPS:
                    break
                if i != j:
                    conflict.update([i, j])
    edges = [(a.line, b.line) for a, b in product(*sides)
             if len(a.gaps) == len(b.gaps)
             and all(abs(x-y) <= EPS for x, y in zip(a.gaps, b.gaps))]
    count = Counter(i for pair in edges for i in pair)
    links = {(i, j) for i, j in edges if count[i] == count[j] == 1}
    original = {(t.i, t.j) for block in blocks for t in block}
    assert len(original) == 32 and original <= links
    others = sorted(links-original)
    allowed = [(i, j) for i, j in others if not conflict.intersection((i, j))
               and times[j][0] < 32455]
    print("edges unique other eligible", len(edges), len(links), len(others), len(allowed))
    print("collisions on originals", sorted((i, j) for i, j in original
                                            if conflict.intersection((i, j))))
    return allowed, original, rec, times, links


def overlap(pair, other, times):
    return any(max(times[i][0], times[j][0]) <= min(times[i][-1], times[j][-1])
               for i, j in zip(pair, other))


def components(rows, times):
    groups = []
    for row in rows:
        hits = [g for g in groups if any(overlap(row, r, times) for r in g)]
        groups = [g for g in groups if g not in hits] + [set([row]).union(*hits)]
    return groups


def select(k, pool, rec, times, peer):
    def near(u, v):
        return all(rec[i] == rec[j] and abs(times[i][0]-times[j][0]) <= 60
                   for i, j in zip(u, v))

    def lag(q):
        return times[q[1]][0] - times[q[0]][0]

    return [q for q in pool if near(q, (k.i, k.j)) and
            (not peer or any(v != q and near(v, q) and abs(lag(q)-lag(v)) <= Decimal(".1")
                             for v in pool))]


def event(pair, times, traces, last):
    i, j = pair
    a, b = [times[v][-1 if last else 0] for v in pair]
    u, v = int(10*a), int(10*b)
    dz = float(abs(traces[0][u]-traces[1][v]))
    assert np.isfinite(dz) and b < 32455
    # Mark as variable and always request 'free' for this row.
    return Event(i, j, True, float(a), float(b), float((b-a)*1000), dz, u, v)


def floors(k, ws, p):
    """Metres. No lag or depth constraint on k enters the first two values."""
    def m(i):
        return p.travel*(abs(k.a-i.a) + abs(k.b-i.b))

    vertical = max([0.] + [i.dz-2*p.depth-1.5*m(i) for i in ws])
    acoustic = max([0.] + [.75*(abs(i.lag-j.lag)-2*p.limit-p.clock*abs(i.a-j.a)
                               -m(i)-m(j)) for i, j in combinations(ws, 2)])
    return vertical, acoustic, max(0., k.dz-2*p.depth)


def sign(k, ws, p, s):
    """Positive excess contradicts B at s=1 or A at s=-1, using k's lag."""
    return max(((s*(k.lag-i.lag) - 2*p.radius/1.5 - 2*p.limit - p.clock*abs(k.a-i.a)
                 - p.travel*(abs(k.a-i.a)+abs(k.b-i.b)), i.i) for i in ws),
               default=(-np.inf, 0))


def roles(rows, ids, role):
    return {i.i: role if i.i in ids else "free" for i in rows if i.target}


def measure(k, ws, all_rows, p):
    primary = [k] + ws
    joined = all_rows + ws
    for s, role in ((0, "free"), (1, "B"), (-1, "A")):
        err = solve(primary, roles(primary, {k.i}, role), p)
        ok = not s or sign(k, ws, p, s)[0] <= TOL
        assert (err <= p.limit+TOL) == ok
    # Original references remain A. Other targets and all extra sounds are free.
    errors = [solve(joined, roles(joined, {k.i}, z), p) for z in ("free", "A", "B")]
    upper = solve(joined, roles(joined, {k.i}, "B"), p, maximum=k.i)
    assert (upper is None) == (errors[2] > p.limit+TOL)
    return errors, upper


def alignment(links, refs, times, selected=None):
    prior = set()
    for r in refs:
        eligible = set()
        for i, j in links:
            a, b = times[r.i][0]-times[i][0], times[r.j][0]-times[j][0]
            if 0 < a <= 60 and 0 < b <= 60 and abs(a-b) <= Decimal(".1"):
                eligible.add((i, j))
        assert eligible
        if selected is not None and eligible <= selected:
            print("all anchors reused", r.i, r.j, sorted(eligible))
        prior.update(eligible)
    return prior


def needed(k, ws, p, upper):
    def contrast(i, j):
        movement = sum(abs(x.a-k.a) + abs(x.b-k.b) for x in (i, j))
        need = 2*upper/1.5 + 2*p.limit + p.clock*abs(i.a-j.a) + p.travel*movement
        actual = abs(i.lag-j.lag)
        return need-actual, k.i, i.i, j.i, actual, need
    return min(contrast(i, j) for i, j in combinations(ws, 2))


def day(blocks, traces, data, name, p, details):
    allowed, original, rec, times, links = data
    if name == "separate":
        allowed = [q for q in allowed if not any(overlap(q, o, times) for o in original)]
    all_rows = [k for block in blocks for k in block]
    refs = [k for k in all_rows if not k.target]
    if name == "unused":
        anchors = alignment(links, refs, times)
        allowed = [q for q in allowed if q not in anchors]
    unique = set()
    totals = Counter()
    margins = []
    for n, block in enumerate(blocks, 1):
        used = set()
        ids = {k.i for k in block if k.target}
        for k in block:
            if not k.target:
                continue
            rows = select(k, allowed, rec, times, name != "no-peer")
            ws = [event(q, times, traces, name == "last") for q in rows]
            used.update(rows)
            totals["incidences"] += len(rows)
            totals["supported"] += len(rows) >= 2
            totals["single"] += len(rows) == 1
            upper = min(base["pair_cap"](r, k, p, True) for r in refs)
            depth, lag, own = floors(k, ws, p)
            if name == "primary" and len(ws) >= 2:
                margins.append(needed(k, ws, p, upper))
            before = max(depth, lag)
            totals["beats depth"] += before > own + TOL
            totals["above U"] += before > upper + TOL
            errors, after = measure(k, ws, all_rows, p)
            totals["failed free"] += errors[0] > p.limit+TOL
            totals["failed A"] += errors[1] > p.limit+TOL
            totals["failed B"] += errors[2] > p.limit+TOL
            totals["tighter"] += after is not None and after < upper-TOL
            assert after is None or before-TOL <= after <= upper+TOL
            if details or name == "primary":
                print("target", name, k.i, k.j, len(ws), "outside_depth lag own U new_U",
                      depth, lag, own, upper, after, "sign_A_B", sign(k, ws, p, -1),
                      sign(k, ws, p, 1), "errors_free_A_B", *errors)
            if details:
                print("rows", name, k.i, *rows)
            if name == "primary":
                # Delete from fixed membership. When U is unchanged, feasibility
                # and the same U follow immediately for any subset.
                for group in components(rows, times):
                    remaining = [i for i in ws if (i.i, i.j) not in group]
                    lo = max(floors(k, remaining, p)[:2])
                    assert lo <= before+TOL
                    if after is None or after < upper-TOL or max(errors) > p.limit+TOL:
                        subset, cap = measure(k, remaining, all_rows, p)
                    else:
                        subset, cap = None, upper
                    if details:
                        print("delete", k.i, sorted(group), lo, cap, subset)
        joined = block + [event(q, times, traces, name == "last") for q in sorted(used)]
        joint = [solve(joined, roles(joined, ids, z), p) for z in ("free", "A", "B")]
        print("block", name, n, len(used), *joint)
        unique.update(used)
    if name == "primary":
        print("nearest contrast", min(margins))
        print("at 2279", next(x for x in margins if x[1] == 2279))
        anchors = alignment(links, refs, times, unique)
        print("possible prior matches among outside pairs", len(anchors & unique))
        joined = all_rows + [event(q, times, traces, False) for q in sorted(unique)]
        ids = {k.i for k in all_rows if k.target}
        print("common path", len(joined), "free A B shared", *(
            solve(joined, roles(joined, ids, z), p) for z in ("free", "A", "B", "shared")
        ))
    print("panel", name, len(unique), "groups", len(components(sorted(unique), times)),
          dict(totals))


def fixture():
    # Construct a pair for which the test is informative. Durations ignored.
    p = models["primary"]
    k = Event(1, 2, True, 10, 10, 0, 0)
    a = Event(3, 4, True, 9.8, 9.82, 20, 0)
    b = Event(5, 6, True, 10.2, 10.18, -20, 0)
    assert floors(k, [a, b], p)[1] > 25
    assert solve([a, b, k], "free", p) < TOL
    for role in ("A", "B"):
        assert solve([a, b, k], roles([a, b, k], {1}, role), p) > p.limit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    fixture()
    blocks, traces = base["prepare"](args.root)
    data = collect(args.root, blocks)
    for name in ("primary", "no-peer", "separate", "wide", "last", "unused"):
        day(blocks, traces, data, name, models["wide" if name == "wide" else "primary"],
            args.details)
