"""Second calculation of why.py. Usage: why_check.py S02.csv S782M.csv S01.csv

Shares no code with why.py. Parameters come from a grid search, and a model is scored by the
squared error with which it predicts each gap from the other gaps of its call.
"""
import csv
import hashlib
import sys
from collections import defaultdict

import numpy as np

random = np.random.RandomState(8)


def load(path, sea):
    groups = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        if sea == "Pacific":
            ok, key, n = len(r["date"]) == 10, (r["loc"], r["date"], r["clan_name"], r["coda_type"]), r["nclicks"]
        elif sea == "Mediterranean":
            ok, key, n = r["codacontam"] == "clean", (r["loc"], r["date"], r["dialectname"], r["codatype"]), r["nclicks"]
        else:
            ok = "NOISE" not in r["CodaType"] and not r["CodaType"].endswith("i")
            key, n = ("DOM", r["Date"].replace("-", "/"), r["Clan"], r["CodaType"]), r["nClicks"]
        n = int(float(n))
        if ok and 5 <= n <= 10:
            gaps = [float(r[f"ICI{k}"] or 0) for k in range(1, n)]
            if min(gaps) > 0:
                groups[(*key, n)].append(gaps)
    for key, rows in groups.items():
        x = np.array(rows)
        x = x[np.all(np.abs(x / np.median(x, axis=0) - 1) <= .5, axis=1)]
        if len(x) >= 8 and np.all(np.ptp(x, axis=0) > 0):
            yield key[:2], x


def pattern(name, a, b, mean):
    m = len(mean)
    d = np.abs(np.subtract.outer(np.arange(m), np.arange(m)))
    if name == "Drift":
        return a * b ** d
    if name == "Tilt":
        u = np.linspace(-1, 1, m)
        return a * np.outer(u, u) * 1.5
    if name == "Sections":
        side = mean > np.sqrt(mean.min() * mean.max())
        return a * np.equal.outer(side, side)
    return np.zeros((m, m))


def error(z, name, a, b, mean):
    """Mean squared error of each gap given the others, at the best share of tempo."""
    m, best = z.shape[1], np.inf
    for tempo in (0, .1, .25, .5, 1, 2, 4, 8, 16, 32):
        v = np.eye(m) + pattern(name, a, b, mean) + tempo
        sd = np.sqrt(np.diag(v))
        inverse = np.linalg.inv(v / np.outer(sd, sd))
        best = min(best, np.mean((z @ inverse / np.diag(inverse)) ** 2))
    return best


def dates(groups, name, a, b):
    top, size = defaultdict(float), defaultdict(int)
    for key, x in groups:
        z = (x - x.mean(0)) / x.std(0, ddof=1)
        top[key] += len(x) * error(z, name, a, b, x.mean(0))
        size[key] += len(x)
    return np.array([top[k] / size[k] for k in size]), sum(top.values()) / sum(size.values())


GRID = {"Tempo": [(0, 0)], "Drift": [(a, b) for a in (.1, .3, 1, 2, 4) for b in (.3, .5, .7, .85, .95)],
        "Tilt": [(a, 0) for a in (.03, .06, .12, .25, .5, 1)], "Sections": [(a, 0) for a in (.03, .06, .12, .25, .5, 1)]}
data = {sea: list(load(p, sea)) for p, sea in zip(sys.argv[1:4], ("Pacific", "Mediterranean", "Dominica"))}
half = lambda k: int(hashlib.sha256("|".join(k).encode()).hexdigest(), 16) % 2 == 0
for even in (True, False):
    pick = lambda g: [(k, x) for k, x in g if (x.mean(0).max() / x.mean(0).min() < 1.3) == even]
    pacific = pick(data["Pacific"])
    train, test = [g for g in pacific if half(g[0])], [g for g in pacific if not half(g[0])]
    best = {n: min(GRID[n], key=lambda p: dates(train, n, *p)[1]) for n in GRID if not (even and n == "Sections")}
    print("EVEN" if even else "UNEVEN", best)
    for sea, part in (("Pacific held out", test), ("Dominica", pick(data["Dominica"])), ("Mediterranean", pick(data["Mediterranean"]))):
        if len({k for k, _ in part}) < 5:
            continue
        e = {n: dates(part, n, *p)[0] for n, p in best.items()}
        out = []
        for n in sorted(best, key=lambda n: e[n].mean()):
            d = e["Tempo"] - e[n]
            p = np.mean(np.abs(random.choice([-1, 1], (20000, len(d))) @ d) >= abs(d.sum()) - 1e-12)
            out.append(f"{n} {e[n].mean():.4f}" + ("" if n == "Tempo" else f" (p {p:.4f})"))
        print(f"  {sea}: dates {len(d)}  error of a gap given the others:", ", ".join(out))
