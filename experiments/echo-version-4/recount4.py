#!/usr/bin/env python3
"""The same count once more, by a program that shares no line with count4.py: other ways to add up, another lot, ranges from leaving out one day after the other (jackknife).

    python3 recount4.py FOLDER
"""
import csv, gzip, math, os, random, sys
from statistics import median

folder = sys.argv[1]


def rows(name):
    p = os.path.join(folder, name)
    if not os.path.exists(p): return []
    with (gzip.open(p, "rt") if p.endswith(".gz") else open(p)) as f: return list(csv.DictReader(f))


def key(rec):
    if rec.startswith("p_"): return rec[: rec.rindex("_")]
    a, b = rec.split("_"); return a + "|" + b[:8]


def split_days(items):
    """items: (recording, tuple of numbers) -> the sum of all, and the sum without each day"""
    by, whole = {}, None
    for rec, v in items:
        whole = list(v) if whole is None else [p + q for p, q in zip(whole, v)]; d = by.setdefault(key(rec), [0] * len(v))
        for i, q in enumerate(v): d[i] += q
    return whole, [[p - q for p, q in zip(whole, d)] for d in by.values()]


def spread(items, f):
    whole, rest = split_days(items); full = f(whole); n = len(rest); part = [f(r) for r in rest]; m = sum(part) / n; e = math.sqrt((n - 1) / n * sum((p - m) ** 2 for p in part)); return "%.1f (%.1f to %.1f)" % (full, full - 1.96 * e, full + 1.96 * e)


def pc(i, j): return lambda v: 100 * v[i] / v[j] if v[j] else 0.
def gap(f, g): return lambda v: f(v) - g(v)
def show(name, items): w, _ = split_days(items); print("%-62s old %d of %d = %s, new %d of %d = %s, new less old %s" % (name, w[0], w[1], spread(items, pc(0, 1)), w[2], w[3], spread(items, pc(2, 3)), spread(items, gap(pc(2, 3), pc(0, 1)))))


maine = ("2022_", "2023_", "2024_", "AE22023-705_"); steep = ("BLE", "SAV", "WIL"); M = [r for r in rows("atlantic-minutes.csv.gz") if float(r["ms"]) >= 26]; L = rows("atlantic-lines.csv.gz")
for name, inside in (("known places", lambda r: not r["recording"].startswith(maine)), ("Gulf of Maine", lambda r: r["recording"].startswith(maine))):
    m = [r for r in M if inside(r)]
    if not m: continue
    show(name + ": minutes found", [(r["recording"], (r["old"] != "", 1, r["new"] != "", 1)) for r in m]); show(name + ": a line 40 ms later", [(r["recording"], (r["old_aside"] != "", 1, r["new_aside"] != "", 1)) for r in m])
    q = []
    for r in L:
        top = max(int(r["answer"]), int(r["side"]))
        if inside(r) and top >= 0 and r["finder"] != "first": q.append((r["recording"], (top, 1, 0, 0) if r["finder"] == "old" else (0, 0, top, 1)))
    q and show(name + ": lines backed", q)
for region in ("atlantic", "islands"): R = [r for r in rows(region + "-recordings.csv.gz") if not r["error"]]; R and show(region + ": shaken lines for 100 lines", [(r["recording"], tuple(int(r[k]) for k in ("shaken_old", "lines_old", "shaken_new", "lines_new"))) for r in R])
K = rows("atlantic-cleaned.csv.gz")
for name, inside in (("known places", lambda r: not r["recording"].startswith(maine)), ("Gulf of Maine", lambda r: r["recording"].startswith(maine))):
    for kind in ("echo", "straight", "aside"):
        q = [(r["recording"], tuple(int(r[kind + "_18" + s]) for s in ("_old", "", "_new", ""))) for r in K if inside(r)]; q and show("%s: %s, 18 dB or more, gone" % (name, kind), q)
for kind in ("line", "later", "neither"): q = [(r["recording"], tuple(int(r[kind + "_18" + s]) for s in ("_old", "", "_new", ""))) for r in rows("islands-cleaned.csv.gz")]; q and show("islands: %s, 18 dB or more, gone" % kind, q)

deep = {r["recording"]: float(r["depth"]) for r in rows("atlantic-recordings.csv.gz") if not r["error"]}
for finder in ("old", "new"):
    W = {}
    for r in M:
        if r["recording"][:3] in steep and r[finder]:
            H = deep[r["recording"]]; z = min(430, .8 * H); way = 1.5 * float(r[finder]); d = (2 * H * z / way - way / 2) / 1000          # from the two paths, the same thing written otherwise
            if d > 0: W.setdefault((r["recording"], r["whale"]), []).append((d, float(r["range"]) / 1000))
    q = [(k[0], median(a for a, _ in v), median(b for _, b in v)) for k, v in W.items()]; near = lambda a, b: abs(math.log(a / b)) <= math.log(1.5) + 1e-12
    if len(q) > 4: show("distance, %s lines: assumed depth (old) and learned (new)" % finder, [(k, (near(a, b), 1, near(1.53 * a ** .48, b), 1)) for k, a, b in q]); show("distance, %s lines: always 2.31 km (old) and learned (new)" % finder, [(k, (near(2.31, b), 1, near(1.53 * a ** .48, b), 1)) for k, a, b in q])

weather = {r["call"]: r for r in rows("weather.csv")}
def ranks(v): s = sorted(v); return [(s.index(x) + len(s) - 1 - s[::-1].index(x)) / 2 + 1 for x in v]
def scaled(v): n = len(v); return [r / (n + 1) - .5 for r in ranks(v)]
for region, least in (("atlantic", 5), ("islands", 3)):
    for finder in ("old", "new"):
        T, days = {}, {}
        for r in rows(region + "-tails.csv.gz"):
            if r["finder"] == finder and float(r["out"]) >= 8 and .35 < float(r["tail_ms"]) < 25: T.setdefault(r["recording"], []).append(math.log(float(r["tail_ms"])) - .51 * math.log(float(r["ms"]) / 200))
        for rec, v in T.items():
            if len(v) >= least and rec in weather: v.sort(); k = len(v) // 5; v = v[k:len(v) - k]; days.setdefault(key(rec), []).append((sum(v) / len(v), float(weather[rec]["height"])))
        G = {}
        for d, v in days.items(): G.setdefault(d.split("|")[0] if "|" in d else d.rsplit("_", 1)[0], []).append([sum(x) / len(x) for x in zip(*v)])
        P = [(scaled([x[0] for x in v]), scaled([x[1] for x in v])) for v in G.values() if len(v) > 1]
        if sum(len(a) for a, _ in P) < 5: continue
        dot = lambda P: sum(x * y for a, b in P for x, y in zip(a, b)); size = math.sqrt(sum(x * x for a, _ in P for x in a) * sum(y * y for _, b in P for y in b)); true = dot(P); g = random.Random(7); more = sum(dot([(a, g.sample(b, len(b))) for a, b in P]) >= true - 1e-12 for _ in range(5000)); print("waves, %s, %s lines: %d days, tie with the height %+.2f, chance %.4f (5,000 shuffles)" % (region, finder, sum(len(a) for a, _ in P), true / size, (1 + more) / 5001))
