#!/usr/bin/env python3
"""Does the shared pace of T-1978 stay above zero with body length taken out, when few and uneven days are allowed for? Plan: plan.md. Needs numpy.

python3 -I length_days.py --check   the published scores again, made-up whales. No new range
python3 -I length_days.py --score"""
import csv, datetime as dt, hashlib, os, pathlib, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from concurrent.futures import ProcessPoolExecutor
import numpy as np

ADEON = pathlib.Path(__file__).resolve().parents[1] / "adeon"
SETS = {"test, other sites": ("length-test", ("pace-development", "pace-test-third", "pace-late")), "development, Blake Escarpment": ("length-development", ("pace-development",))}
SHA = {"length-test": "e5a051e247c56dceca4b81dc060c8452b7af457256347c22c4682ce106388d84",
       "length-development": "26d47bd0892fdadb7c293ae7a28beb59c0b4de50b8766e8fd9959c8de97b4d37",
       "pace-development": "00a2de9948705a4ca13ad5f31052a92c5a5f249bf15dcc25e8eda5eeb907c4dc",
       "pace-test-third": "9e7b26944a5c55eba78bbacaab312d02bd95d3afc23a41e936394cd1ebc3f1df",
       "pace-late": "d78f8a277b600be1ae08cee734f45ac97461998d83ae210400e90c31d7186e5b"}
GRID = np.linspace(0, .95, 20)                         # s: part of the spread of a pace that belongs to the day
KINDS = ("bell", "long tails", "days in a row", "uneven days", "very uneven")
RUNS, PARTS = 5000, 4                                  # 20,000 worlds for each s


def table(name):
    data = (ADEON / f"{name}.csv").read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[name]:
        raise SystemExit(name + ": input digest differs")
    return list(csv.DictReader(data.decode().splitlines()))


class Set:
    """Whales with a clear pulse spacing whose partner has one too, pairs and usual pace as in length.py"""
    def __init__(self, name):
        length, paces = SETS[name]
        clear = {(r["recording"], int(r["whale"])): float(r["spacing"]) for r in table(length) if r["clear"] == "1"}
        rows = [r for n in paces for r in table(n)]
        by, p = {}, []
        for i, r in enumerate(rows):
            by.setdefault(r["recording"], []).append(i)
        v = lambda i, k: float(rows[i][k])
        has = lambda i: (rows[i]["recording"], int(rows[i]["whale"])) in clear
        for g in by.values():
            for x, i in enumerate(g):
                for j in g[:x]:
                    if has(i) and has(j) and min(v(i, "end"), v(j, "end")) - max(v(i, "start"), v(j, "start")) >= 120 and abs((v(i, "bearing") - v(j, "bearing") + 180) % 360 - 180) >= 12:
                        p.append((i, j))
        used = sorted({i for q in p for i in q})
        at = {i: k for k, i in enumerate(used)}
        self.p = np.array([(at[i], at[j]) for i, j in p])
        self.y = np.log([v(i, "pace") for i in used])
        x = np.log([clear[rows[i]["recording"], int(rows[i]["whale"])] for i in used])
        self.Q = np.linalg.qr(np.c_[np.ones(len(x)), x - x.mean(), (x - x.mean()) ** 2])[0]
        day = [rows[i]["station_day"] for i in used]
        self.units, self.u = np.unique([rows[i]["recording"].split(".")[0] + d[:3] + " " + d for i, d in zip(used, day)], return_inverse=True)
        self.s = np.unique([q.split()[0] for q in self.units], return_inverse=True)[1]
        self.days, d = np.unique([day[i] for i, _ in self.p], return_inverse=True)
        self.U = np.eye(len(self.units))[self.u] / np.bincount(self.u)
        self.S = np.eye(self.s.max() + 1)[self.s] / np.bincount(self.s)
        self.D = np.eye(len(self.days))[d] / np.bincount(d)
        when = lambda q: dt.date(int(q[-8:-4]), int(q[-4:-2]), int(q[-2:]))
        order = sorted(range(len(self.units)), key=lambda i: (self.s[i], when(self.units[i])))
        self.run, k = np.zeros(len(order), int), 0
        for i, j in zip(order, order[1:]):
            k += not (self.s[i] == self.s[j] and (when(self.units[j]) - when(self.units[i])).days <= 2)
            self.run[j] = k
        self.usual = ((self.y @ self.U) @ self.S)[self.s[self.u]]

    def left(self, y):
        return y - (y @ self.Q) @ self.Q.T

    def parts(self, y):
        z = np.clip(y - ((y @ self.U) @ self.S)[:, self.s[self.u]], -.5, .5)
        a, b = z[:, self.p[:, 0]], z[:, self.p[:, 1]]
        return (a * b) @ self.D, ((a * a + b * b) / 2) @ self.D

    def score(self, y):
        n, m = self.parts(y)
        return n.sum(1) / m.sum(1)

    def drawn(self, y, draws=1000):
        n, m = self.parts(y)
        k = np.random.default_rng(0).multinomial(n.shape[1], np.full(n.shape[1], 1 / n.shape[1]), size=draws)
        return np.percentile((n @ k.T) / (m @ k.T), [2.5, 97.5], axis=1)

    def world(self, s, kind, seed):
        """The real usual pace of each season, a part of the day and a part of the whale. Nothing goes with length"""
        rng = np.random.default_rng(seed)
        draw = (lambda *z: rng.standard_t(5, z) / np.sqrt(5 / 3)) if kind == "long tails" else (lambda *z: rng.normal(size=z))
        day, whale = draw(RUNS, len(self.units)), draw(RUNS, len(self.y))
        if kind == "days in a row":
            day = np.sqrt(.5) * day + np.sqrt(.5) * rng.normal(size=(RUNS, self.run.max() + 1))[:, self.run]
        if kind in ("uneven days", "very uneven"):
            e = np.exp((.5 if kind == "uneven days" else .8) * rng.normal(size=(RUNS, len(self.units))))
            e /= np.sqrt((e ** 2).mean(1))[:, None]
            day, whale = day * e, whale * e[:, self.u]
        return self.usual + (self.y - self.usual).std() * (np.sqrt(s) * day[:, self.u] + np.sqrt(1 - s) * whale)


def job(a):
    name, kind, s, part = a
    x = Set(name)
    y = x.left(x.world(s, kind, [7, KINDS.index(kind), part]))
    if part or s not in (GRID[0], GRID[6], GRID[12]):
        return x.score(y), None
    (lo, hi), (a, b) = x.drawn(y), x.drawn(x.left(x.y[None]), 4000)
    return x.score(y), (np.mean(hi - lo >= b[0] - a[0]), np.mean((lo <= s) & (hi >= s)))


def main():
    jobs = [(n, k, s, i) for n in SETS for k in KINDS for s in GRID for i in range(PARTS)]
    with ProcessPoolExecutor(8) as ex:
        res = dict(zip(jobs, ex.map(job, jobs, chunksize=4)))
    for name in SETS:
        x = Set(name)
        out = x.left(x.y[None])
        seen, (a, b), ends = x.score(out)[0], x.drawn(out, 4000), []
        n = np.bincount(x.s)
        print(f"{name}: {len(x.p)} pairs, {len(x.days)} station-days, seasons of {', '.join(map(str, sorted(n)))} days. Score {x.score(x.y[None])[0]:+.3f}, length taken out {seen:+.3f} ({a[0]:+.3f} to {b[0]:+.3f})")
        for kind in KINDS:
            v = [np.concatenate([res[name, kind, s, i][0] for i in range(PARTS)]) for s in GRID]
            more = [res[name, kind, GRID[i], 0][1] for i in (0, 6, 12)]
            counts = max(m[0] for m in more) >= .10
            if "--score" in sys.argv:
                q = np.array([np.percentile(w, [2.5, 50, 97.5]) for w in v])
                lo, best, hi = (np.interp(seen, q[:, k], GRID, left=0, right=1) for k in (2, 1, 0))
                reach = 100 * np.mean(v[0] >= seen)
                ends += [(lo, hi, reach)] if counts else []
                print(f"    {kind:14s} unrelated whales score as high in {reach:5.2f}%. Best s {best:.2f}, allowed {lo:.2f} to {hi:.2f}" + ("" if counts else "   does not count"))
            else:
                print(f"    {kind:14s} range as wide as the real one in at most {100 * max(m[0] for m in more):4.1f}%" + ("" if counts else " DOES NOT COUNT") + ". " + "; ".join(
                    f"s {GRID[i]:.1f}: middle {np.median(v[i]):+.2f}, drawn range holds s in {100 * m[1]:.0f}%" for i, m in zip((0, 6, 12), more)))
        if ends:
            top = max(e[2] for e in ends)
            print(f"    ALLOWED BY ANY KIND THAT COUNTS: {min(e[0] for e in ends):.2f} to {max(e[1] for e in ends):.2f}. Highest share {top:.2f}%: " + ("STAYS ABOVE ZERO" if top < 2 else "ON THE LINE" if top <= 3 else "NOT SETTLED"))


if __name__ == "__main__":
    main()
