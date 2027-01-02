"""A nearest-distance table gives alternatives, not a list of observations."""
from bisect import bisect_left
from collections import defaultdict
import gzip
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
READER = HERE.parent/"tagged-course/norway/table.py"
CLOCKS = range(-180, 181)
FOCUS = ("sw19_244a", "sw19_245a", "sw19_259a", "sw19_259b")


def read(path):
    assert hashlib.sha256(READER.read_bytes()).hexdigest() == (
        "1708c7856cad17d700caf01c696113001b7771ca0150d9721c6efee3732c612e")
    reader = runpy.run_path(str(READER))
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == reader["HASH"]
    with gzip.open(path) as f:
        f.seek(177151528)
        m = reader["frame"](f.read(53734898), 0, ["Deploy", "datetime", "depth_min", "Vis_time"])
        f.seek(527381899)
        e = reader["frame"](f.read(8299781), 0, ["ind", "GMTtime", "label", "duration"])
    surface = defaultdict(list)
    for tag, t, label, duration in zip(*[e[k] for k in ("ind", "GMTtime", "label", "duration")]):
        if label == "SURF" and np.isfinite(t) and np.isfinite(duration) and duration >= 0:
            surface[tag].append((round(t*1000), round((t+duration)*1000)))
    times = {}
    for g in sorted(set(m["Deploy"][np.isfinite(m["Vis_time"])])):
        j = (m["Deploy"] == g) & np.isfinite(m["Vis_time"])
        t, d = m["datetime"][j], m["Vis_time"][j]*60
        assert np.all(np.diff(t) > 0) and min(d) >= 0
        times[str(g)] = (t, d, m["depth_min"][j] < 3)
    return times, surface


def legacy(t, d, early_filter):
    c = []
    for x in np.sort(np.r_[t-d, t+d]):
        if early_filter and not t[0]+60 < x < t[-1]-60:
            continue
        if np.all(abs(t-x) >= d-.6):
            c.append(x)
    if early_filter:  # #5276 clusters against the last kept value
        out = []
        for x in c:
            if not out or x > out[-1]+.7:
                out.append(x)
        return out
    return [x for i, x in enumerate(c) if (not i or x > c[i-1]+.7)
            and t[0]+60 < x < t[-1]-60]


def integer(values):
    residual = np.max(abs(values*1000-np.rint(values*1000)))
    assert residual < .001
    return [round(x*1000) for x in values]


def solve(t, d):
    """Filter endpoints strictly inside any open forbidden interval."""
    pairs = [(x-y, x+y) for x, y in zip(t, d)]
    allowed = set()
    edges, stop, i = sorted(pairs), -float("inf"), 0
    for p in sorted({v for pair in pairs for v in pair}):
        while i < len(edges) and edges[i][0] < p:
            stop = max(stop, edges[i][1])
            i += 1
        if stop <= p:
            allowed.add(p)
    return {frozenset(pair) & allowed for pair in pairs}


def interior(t, choices):
    inside = lambda p: t[0]+60000 < p < t[-1]-60000
    # A boundary alternative can satisfy its row without any surface test.
    needed = {c for c in choices if all(map(inside, c))}
    possible = {p for c in choices for p in c if inside(p)}
    return needed, possible


def merge(rows, pad):
    bouts = []
    for a, b in sorted(rows):
        lo, hi = a-pad*1000, b+pad*1000
        if bouts and lo <= bouts[-1][1]:
            lo, hi = bouts[-1][0], max(hi, bouts[-1][1])
            bouts.pop()
        bouts.append((lo, hi))
    return bouts


def screen(choices, above, marks, pad):
    bouts = merge(marks, pad) if pad is not None else []
    ends = [hi for _, hi in bouts]
    points = sorted(set().union(*choices))
    required = {next(iter(c)) for c in choices if len(c) == 1}
    valid, relaxed, touched = set(), set(), set()
    best = 0
    if not choices:
        return valid, relaxed, len(bouts), 0, 0
    for k in CLOCKS:
        hits, seen = set(), set()
        for p in points:
            x = p-k*1000
            j = bisect_left(above, x-59999)
            if j == len(above) or above[j] > x:
                continue
            if pad is not None:
                i = bisect_left(ends, x)
                if i == len(ends) or bouts[i][0] > x:
                    continue
                seen.add(i)
            hits.add(p)
        n = len(required & hits)
        best = max(best, n)
        if required and 10*n >= 9*len(required):
            relaxed.add(k)
        if all(c & hits for c in choices):
            valid.add(k)
            touched.update(seen)
    return valid, relaxed, len(bouts), len(touched), best


def span(xs):
    if not xs:
        return "-"
    chunks = []
    for x in sorted(xs):
        if chunks and x == chunks[-1][1]+1:
            chunks[-1][1] = x
        else:
            chunks.append([x, x])
    return ",".join(str(a) if a == b else f"{a}..{b}" for a, b in chunks)


def differences(a, b):
    return {j-i for i in a for j in b}


def test():
    assert solve([0, 10], [4, 6]) == {frozenset((-4, 4)), frozenset((4, 16))}
    assert solve([0, 10], [3, 7]) == {frozenset((-3, 3)), frozenset((3, 17))}
    assert frozenset() in solve([0, 5], [0, 6])
    assert solve([0, 1, 2], [1, 0, 1]) == {frozenset((-1, 1)), frozenset((1,)), frozenset((1, 3))}
    choices = {frozenset([5000, 100000])}
    assert screen(choices, [0], [(3000, 3000)], 0)[0] == {2, 97}
    assert differences({2}, {-1}) == {-3}
    assert not screen({frozenset([60000])}, [0], [(60000, 60000)], 0)[0]
    assert merge([(1, 2), (2002, 3000)], 1) == [(-999, 4000)]


def run(path):
    test()
    times, marks = read(path)
    old = {}
    for g in FOCUS[2:]:
        t, d, up = times[g]
        u = legacy(t, d, True)
        old[g] = {k for k in CLOCKS if all(np.any((t[up]+k <= p) & (p < t[up]+k+60)) for p in u)}
        print("legacy", g, len(u), span(old[g]))
    orig = differences(*[old[g] for g in FOCUS[2:]])
    assert orig == set(range(-134, 70))
    print("legacy relative", len(orig), span(orig))
    cases = defaultdict(dict)
    counts = []
    minutes = eligible = shallow_ok = joint_ok = 0
    print("tag minutes legacy3847 possible required SURF bouts15 contributing15 best_required15 shallow all_shallow both15 all15")
    for g, (t, d, up) in times.items():
        minutes += len(t)
        count = len(legacy(t, d, False))
        counts.append(count)
        a, b = integer(t), integer(d)
        sets = solve(a, b)
        if frozenset() in sets:
            print(g, len(a), count, "inconsistent")
            continue
        needed, options = interior(a, sets)
        above = [x for x, yes in zip(a, up) if yes]
        every = {frozenset([p]) for p in options}
        req = sum(len(c) == 1 for c in needed)
        for k, pad in (("depth", None), ("both0", 0), ("both30", 30), ("both60", 60)):
            cases[g][k] = screen(needed, above, marks[g], pad)[0]
        strict, relaxed, bouts, touched, best = screen(needed, above, marks[g], 15)
        cases[g].update(both15=strict, nine=relaxed)
        all_d = screen(every, above, marks[g], None)[0]
        all_15 = screen(every, above, marks[g], 15)[0]
        print(g, len(a), count, len(options), req, len(marks[g]), bouts, touched, best,
              len(cases[g]["depth"]), len(all_d), len(strict), len(all_15))
        if options and marks[g]:
            eligible += 1
            shallow_ok += bool(cases[g]["depth"])
            joint_ok += bool(strict)
        if g in FOCUS:
            cases[g].update(all_depth=all_d, all15=all_15)
        if g in FOCUS[2:]:
            other = FOCUS[2] if g == FOCUS[3] else FOCUS[3]
            cases[g]["swap"] = screen(needed, above, marks[other], 15)[0]
    print("legacy3847 tags and interior", sum(n > 0 for n in counts), sum(counts))
    print("tags minutes with_both shallow_ok both15_ok", len(times), minutes, eligible, shallow_ok, joint_ok)
    out = {"original": orig}
    for a, b in (FOCUS[:2], FOCUS[2:]):
        print("pair", a, b, "offsets first second count_difference differences contains_minus_two")
        for key in cases[a]:
            x, y = cases[a][key], cases[b][key]
            rel = differences(x, y)
            print(key, span(x), span(y), len(rel), span(rel), int(-2 in rel))
            if a == FOCUS[2]:
                out[key] = rel
    return out


if __name__ == "__main__":
    run(Path(sys.argv[1]))
