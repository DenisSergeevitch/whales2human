"""Cross #4386's removal with #5195's incompatible pairs. No downloaded code."""
import csv
import hashlib
import io
import math
import re
from bisect import bisect_left
from collections import Counter, defaultdict, namedtuple
from datetime import datetime, timezone
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import mean, pvariance

HERE = Path(__file__).resolve().parent
CONTROLS = (*range(-2880, -899, 180), *range(900, 3241, 180))
Piece = namedtuple('Piece', 't d w row')  # delay and slope in tenths
Window = namedtuple('Window', 'pairs same erased net component full')


def inputs():
    data = {}
    plan = (HERE / 'plan.md').read_text(encoding='utf-8')
    for digest, path in re.findall(r'^([0-9a-f]{64})  (\S+\.csv)$', plan, re.M):
        payload = (HERE.parents[1] / path).read_bytes()
        assert hashlib.sha256(payload).hexdigest() == digest
        data[Path(path).stem] = list(csv.DictReader(io.StringIO(payload.decode())))
    return data


def tenth(v):
    x = F(v) * 10
    assert x.denominator == 1
    return int(x)


def connected(points):
    """Undirected components over a full recording, keyed by earliest file row."""
    assert points == sorted(points)
    neighbours = defaultdict(set)
    for i, a in enumerate(points):
        for b in points[i + 1:]:
            dt = b.t - a.t
            if dt > 95:
                break
            if dt and abs(a.w-b.w) <= 10 and abs(2*(b.d-a.d) - dt*(a.w+b.w)) <= 280:
                neighbours[a].add(b)
                neighbours[b].add(a)
    root = {}
    for a in points:
        if a in root:
            continue
        stack = [a]
        while stack:
            b = stack.pop()
            if b not in root:
                root[b] = a.row
                stack.extend(neighbours[b])
    return root


def by_line(group, p):
    """Absolute distance at a centre. Interpolate over all pieces, also outside."""
    ts = sorted(group)
    i = bisect_left(ts, p.t)
    if i == 0 or i == len(ts):
        t = ts[0 if i == 0 else -1]
        if abs(p.t-t) > 180:
            return math.inf
        estimate = mean(F(a.d + a.w*(p.t-t)) for a in group[t])
    else:
        a, b = ts[i-1], ts[i]
        da, db = [mean(F(x.d) for x in group[t]) for t in (a, b)]
        estimate = da + (db-da) * F(p.t-a, b-a)
    return abs(p.d - estimate)


def sign(p):
    return (p.w >= 3) - (p.w <= -3)


def net(rows):
    return F(sum(map(sign, rows)), len(rows)+3)


def matches(points):
    past = {}
    for k, rows in points.items():
        for m in (0, *CONTROLS):
            past[k, m] = (net([p for p in rows if m-900 < p.t+30 <= m]),
                          sum(m-360 < p.t+30 <= m for p in rows))
    vs = [pvariance(F(past[k, m][j]) for k in points for m in CONTROLS) for j in (0, 1)]

    def distance(k, m):
        return sum(F((x-y)**2, v) for x, y, v in zip(past[k, 0], past[k, m], vs) if v)

    return {k: sorted(CONTROLS, key=lambda m: (distance(k, m), m))[:3] for k in points}


def steep(p, height):
    lo, hi = p.d - 30*p.w, p.d + 30*p.w
    return (p.w >= 3 and lo > 30 and (hi+30)*1450 < 20000*height and hi-lo > 60
            and 2*height*math.log((hi-30)/(lo+30)) > 120/(1-2/1450))


def separated(a, b, m):
    start = max(a.t-30, b.t-30, m+360)
    end = min(a.t+30, b.t+30, m+1080)
    if end - start < 30:
        return False
    delta = [a.d + (t-a.t)*a.w - b.d - (t-b.t)*b.w for t in (start, end)]
    return min(delta) > 280 or max(delta) < -280


def score(points, root, height, k, m, printed):
    inside = [p for p in points if m+360 < p.t <= m+1080]
    votes = Counter(root[p] for p in inside if sign(p) > 0)
    selected = min(votes, key=lambda x: (-votes[x], x), default=None)
    group = defaultdict(list)
    for p in points:
        if root[p] == selected:
            group[p.t].append(p)
    component = {p for p in inside if root[p] == selected}
    distance = {p: by_line(group, p) for p in inside if p not in component and group}
    dropped = component | {p for p, d in distance.items() if d <= 600}
    residual = net([p for p in inside if p not in dropped])
    if 600 in distance.values():
        alternate = net([p for p, d in distance.items() if d >= 600])
        print("60 ms tie", k, m, residual, alternate, printed)
        assert min(abs(alt-printed) for alt in [alternate, residual]) <= F(51, 10**6)
    else:
        assert abs(residual-printed) <= F(51, 10**6), (k, m, residual, printed)
    pairs = [(a, b) for a, b in combinations([p for p in inside if steep(p, height)], 2)
             if separated(a, b, m)]
    same = [(a, b) for a, b in pairs if a in component and b in component]
    erased = [(a, b) for a, b in pairs if a in dropped and b in dropped]
    return Window(pairs, same, erased, net(inside),
                  net([p for p in inside if p not in component]), residual)


def daily(roster):
    groups = []
    for k, r in roster.items():
        days = {datetime.fromtimestamp(float(r['clock']) + x, timezone.utc).date().isoformat()
                for x in (-4080, 4320)}
        assert '_s9' not in r['deployment'] or max(days) < "2020-04-02"
        ids = {k}
        for d, g in groups.copy():
            if days & d:
                days.update(d)
                ids.update(g)
                groups.remove((d, g))
        groups.append((days, ids))
    return {k: min(d) for d, ids in groups for k in ids}


def report(windows, roster, choices):
    days = daily(roster)
    deps = {k: r['deployment'] for k, r in roster.items()}
    print("windows / pairs / component double removal / full double removal / needs nearby / no double")
    for label, group in (("call", {k: [0] for k in roster}), ("matched", choices),
                         ("all controls", {k: CONTROLS for k in roster})):
        rows = [windows[k, m] for k in roster for m in group[k]]
        counts = [sum(bool(x[j]) for x in rows) for j in range(3)]
        print(label, len(rows), *counts, counts[2]-counts[1], counts[0]-counts[2])
        print("pair appearances / component double / full double",
              *(sum(len(x[j]) for x in rows) for j in range(3)))
    assert sum(bool(windows[k, 0].pairs) for k in roster) == 25
    assert sum(bool(windows[k, m].pairs) for k in roster for m in choices[k]) == 37
    print("witness windows: id group deployment offset(s) sample pairs (file rows: component C, nearby needed N, retained member R)")
    for (k, m), x in sorted(windows.items()):
        if x.pairs:
            kind = "call" if not m else "matched" if m in choices[k] else "other"
            print(k, days[k], deps[k], m, kind, *(f"{a.row}/{b.row}" +
                  ("C" if (a, b) in x.same else "N" if (a, b) in x.erased else "R")
                  for a, b in x.pairs))
    diffs = {}
    for k in roster:
        diffs[k] = [int(bool(windows[k, 0].erased))]
        for controls in (choices[k], CONTROLS):
            diffs[k].extend(windows[k, 0][j] - mean(windows[k, m][j] for m in controls)
                            for j in range(3, 6))
    print("sample calls with double removal / matched (net component full) / all (net component full)")

    def show(label, ids):
        n, *terms = zip(*(diffs[k] for k in ids))
        print(label, len(n), sum(n), *(f"{float(mean(z)):+.6f}" for z in terms))

    show("full", roster)
    for labels in (days, deps):
        for value in sorted(set(labels.values())):
            show("drop-"+value, [k for k in roster if labels[k] != value])


def run():
    data = inputs()
    height = {r['deployment']: int(r['depth_m'])-10 for r in data['deployments']}
    height['dep01_s6'] = 675
    roster = {int(r['encounter']): r for r in data['encounters']}
    assert len(roster) == len(data['encounters']) == 73
    assert all(not r['holes'].strip() for r in roster.values())
    published = {(int(r['encounter']), int(r['moment'])): F(r['others'])
                 for r in data['moments'] if r['whole'] == "1"}
    assert len(published) == len(data['moments']) == 73*27
    points = {k: [] for k in roster}
    for i, r in enumerate(data['pieces'], 2):
        points[int(r['encounter'])].append(Piece(int(r['at']), tenth(r['ms']), tenth(r['way']), i))
    chosen = matches(points)
    windows = {}
    for k, rows in points.items():
        root = connected(rows)
        for m in (0, *CONTROLS):
            windows[k, m] = score(rows, root, height[roster[k]['deployment']], k, m, published[k, m])
    report(windows, roster, chosen)


if __name__ == "__main__":
    run()
