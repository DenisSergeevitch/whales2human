#!/usr/bin/env python3
"""Rules 1 to 7 of plan.md once more, in plain loops, written from its text.

    python3 second.py blind RDATA     calls, alike cycles, foretold. Nothing after a real call
    python3 second.py score RDATA     and what was seen"""
import gzip, math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tagged-course" / "norway"))
import table

job, path = sys.argv[1:3]
raw = gzip.decompress(open(path, "rb").read())
rows = table.frame(raw, table.AT, ("Deploy", "sfromtot", "depth_first", "depth_min", "depth_max", "Session", "UPAS", "SON"))
marks = table.frame(raw, 527381899, ("ind", "sfromtot", "duration", "label", "label_orig"))

minutes, begin = {}, {}
for tag, s, first, low, high, session, upas, son in zip(*(rows[k].tolist() for k in ("Deploy", "sfromtot", "depth_first", "depth_min", "depth_max", "Session", "UPAS", "SON"))):
    if tag == "sw19_255d": continue
    begin.setdefault(tag, s)
    test = not (session == "Baseline" or session.startswith("Post")) or upas not in ("", "None") or son > 0
    minutes.setdefault(tag, {})[round((s - begin[tag]) / 60)] = (first, low, high, test)
codas = {tag: [] for tag in minutes}
for tag, s, long, label, noted in zip(*(marks[k].tolist() for k in ("ind", "sfromtot", "duration", "label", "label_orig"))):
    if tag in minutes and label == "CODA" and noted not in ("clang", "trumpet"):
        a = (s - begin[tag]) / 60; codas[tag].append((a, a + (0 if math.isnan(long) else long / 60)))


def whole(tag, t): return all(k in minutes[tag] for k in range(t, t + 19))
def net(tag, t):
    m = minutes[tag]; steps = [m[k + 1][0] - m[k][0] for k in range(t + 6, t + 18)]
    return (sum(d >= 13.5 for d in steps) - sum(d <= -13.5 for d in steps)) / 12
def tested(tag, t): return any(minutes[tag].get(k, (0, 0, 0, False))[3] for k in range(t - 60, t))
def quiet_since(tag, t):
    """end of the last coda known at t, or the beginning of the record, or the end of a hole"""
    ends = [0.] + [z for a, z in codas[tag] if math.ceil(z) <= t] + [k + 1. for k in range(t) if k not in minutes[tag]]
    return max(ends)


points = {}                                                             # (tag, minute): point, age, number of the cycle
for tag, m in minutes.items():
    ended = surfaced = None; diving = False; cycle = 0
    for t in range(max(m) + 1):
        if t not in m: ended = None; diving = False; surfaced = t; cycle += 1; continue
        depth, before = m[t][0], m.get(t - 1)
        up = depth <= 22.5 or (before is not None and before[1] <= 22.5)
        if depth > 22.5 and before is not None and before[2] >= 200: diving = True
        if up:
            if diving: ended = t; cycle += 1
            diving = False; surfaced = t
        elif depth >= 200: diving = True
        if diving:
            d = depth - before[0] if before is not None else 0
            points[tag, t] = ("up" if d <= -13.5 else "down" if d >= 13.5 else "level", t - (surfaced or 0), cycle)
        elif ended is not None: points[tag, t] = ("surface" if depth <= 22.5 else "under", t - ended, cycle)

calls = []
for tag, c in codas.items():
    c.sort()
    for a, z in c:
        t = math.ceil(z)
        if t < 0 or t not in minutes[tag] or not whole(tag, t): continue
        earlier = [0.] + [y for x, y in c if (x, y) < (a, z)] + [k + 1. for k in range(t) if k not in minutes[tag]]
        if a - max(earlier) >= 30: calls.append((tag, t))

silent = {k: k[1] - quiet_since(*k) >= 30 for k in points}
LIMIT = {"surface": 1, "under": 5, "up": 10, "down": 10, "level": 10}
result = []
for tag, t in calls:
    if (tag, t) not in points: continue
    point, age, cycle = points[tag, t]; depth = minutes[tag][t][0]; old = point in ("surface", "under") and age >= 20; test = tested(tag, t); found = {}
    for (g, u), (q, b, c) in points.items():
        if q != point or not silent[g, u]: continue
        if g == tag:
            if c == cycle or abs(u - t) < 54: continue
        elif g[:8] == tag[:8]: continue
        if point != "surface" and abs(minutes[g][u][0] - depth) > max(25, .15 * depth): continue
        if old != (q in ("surface", "under") and b >= 20): continue
        if not old and abs(b - age) > LIMIT[point]: continue
        if not whole(g, u) or tested(g, u) != test: continue
        if old: found.setdefault((g, c), []).append(u)
        elif (g, c) not in found or abs(b - age) < abs(points[g, found[g, c][0]][1] - age): found[g, c] = [u]
    if len(found) < 10: continue
    after = [[net(g, u) for u in v] for (g, _), v in sorted(found.items())]
    result.append((tag, t, len(found), sum(sum(v) / len(v) for v in after) / len(after), after))

for tag, t, n, told, _ in result: print(f"{tag} {t} {n} {told:+.4f}")
days = sorted({r[0][:8] for r in result}); weight = {d: 1 / len(days) / sum(r[0][:8] == d for r in result) for d in days}
told = sum(weight[r[0][:8]] * r[3] for r in result); print(f"{len(result)} calls on {len(days)} days, foretold {told:+.4f}")
if job == "score":
    seen = sum(weight[r[0][:8]] * net(r[0], r[1]) for r in result); rng = random.Random(1); n = 20000; high = low = 0
    for _ in range(n):
        s = sum(weight[r[0][:8]] * rng.choice(rng.choice(r[4])) for r in result); high += s >= seen - 1e-9; low += s <= seen + 1e-9
    print(f"seen {seen:+.4f}, more by {seen - told:+.4f}, chance of as much {(1 + high) / (1 + n):.4f}, of as little {(1 + low) / (1 + n):.4f}")
