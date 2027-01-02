#!/usr/bin/env python3
"""A second program in plain Python, no code of length_days.py: how often do unrelated whales score at least as high as the real ones,
with length taken out? Run: python3 -I recount.py"""
import csv, math, pathlib, random
from concurrent.futures import ProcessPoolExecutor
A = pathlib.Path(__file__).resolve().parents[1] / "adeon"
SETS = {"test": ("length-test", ("pace-development", "pace-test-third", "pace-late")), "development": ("length-development", ("pace-development",))}
read = lambda n: list(csv.DictReader(open(A / f"{n}.csv", newline="")))


def solve(m, r):
    m = [row[:] + [v] for row, v in zip(m, r)]
    for i in range(3):
        k = max(range(i, 3), key=lambda j: abs(m[j][i]))
        m[i], m[k] = m[k], m[i]
        for j in range(3):
            if j != i:
                f = m[j][i] / m[i][i]
                m[j] = [v - f * w for v, w in zip(m[j], m[i])]
    return [m[i][3] / m[i][i] for i in range(3)]


class Whales:
    def __init__(self, name):
        length, paces = SETS[name]
        ms = {(r["recording"], r["whale"]): float(r["spacing"]) for r in read(length) if r["clear"] == "1"}
        rec = {}
        for n in paces:
            for r in read(n):
                if (r["recording"], r["whale"]) in ms:
                    rec.setdefault(r["recording"], []).append(r)
        at, self.y, x, self.place, self.pairs = {}, [], [], [], []
        for g in rec.values():
            for i, a in enumerate(g):
                for b in g[i + 1:]:
                    turn = abs(float(a["bearing"]) - float(b["bearing"])) % 360
                    if min(float(a["end"]), float(b["end"])) - max(float(a["start"]), float(b["start"])) >= 120 and min(turn, 360 - turn) >= 12:
                        for r in (a, b):
                            if id(r) not in at:
                                at[id(r)] = len(self.y)
                                self.y.append(math.log(float(r["pace"])))
                                x.append(math.log(ms[r["recording"], r["whale"]]))
                                self.place.append((r["recording"].split(".")[0] + r["station_day"][:3], r["station_day"]))
                        self.pairs.append((at[id(a)], at[id(b)]))
        c = sum(x) / len(x)
        self.X = [[1.] * len(x), [v - c for v in x], [(v - c) ** 2 for v in x]]
        self.G = [[sum(a * b for a, b in zip(u, v)) for v in self.X] for u in self.X]

    def left(self, y):
        b = solve(self.G, [sum(a * v for a, v in zip(u, y)) for u in self.X])
        return [v - b[0] - b[1] * p - b[2] * q for v, p, q in zip(y, self.X[1], self.X[2])]

    def usual(self, y):
        day, season = {}, {}
        for k, v in zip(self.place, y):
            day.setdefault(k, []).append(v)
        for k, v in day.items():
            season.setdefault(k[0], []).append(sum(v) / len(v))
        m = {k: sum(v) / len(v) for k, v in season.items()}
        return [m[k[0]] for k in self.place]

    def score(self, y):
        z, by = [max(-.5, min(.5, v - m)) for v, m in zip(y, self.usual(y))], {}
        for i, j in self.pairs:
            by.setdefault(self.place[i][1], []).append((z[i] * z[j], (z[i] ** 2 + z[j] ** 2) / 2))
        return sum(sum(a for a, _ in v) / len(v) for v in by.values()) / sum(sum(b for _, b in v) / len(v) for v in by.values())


def job(a):
    name, e, k, n = a
    w, rng = Whales(name), random.Random(f"{name}{e}{k}")
    m = w.usual(w.y)
    d = [a - b for a, b in zip(w.y, m)]
    c = sum(d) / len(d)
    spread, seen, hit = math.sqrt(sum((v - c) ** 2 for v in d) / len(d)), w.score(w.left(w.y)), 0
    days = sorted(set(w.place))
    for _ in range(n):
        f = {q: math.exp(e * rng.gauss(0, 1)) for q in days}
        r = math.sqrt(sum(v * v for v in f.values()) / len(f))
        hit += w.score(w.left([b + spread * f[q] / r * rng.gauss(0, 1) for b, q in zip(m, w.place)])) >= seen
    return seen, hit, len(w.pairs)


if __name__ == "__main__":
    todo = [("test", 0.), ("test", .5), ("test", .8), ("development", .8)]
    with ProcessPoolExecutor(12) as ex:
        res = list(ex.map(job, [(*t, k, 1700) for t in todo for k in range(12)]))
    for i, (n, e) in enumerate(todo):
        r = res[12 * i:12 * i + 12]
        print(f"{n:12s}{r[0][2]} pairs, length taken out {r[0][0]:+.3f}. Unevenness {e:.1f}: unrelated whales score as high in {100 * sum(x[1] for x in r) / 20400:.2f}% of 20,400 worlds")
