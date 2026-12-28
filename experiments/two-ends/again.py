"""Does the depth of a hunting whale foretell how deep a surely different whale hunts later? The rule for "different" by the places at the two ends. See plan.md.

    python3 again.py count      pairs, whales, days. No depth is compared
    python3 again.py power      depths drawn anew at the places and times of the test whales: how often would the plan hold?
    python3 again.py score      once
    python3 again.py sure-count | sure-power | sure      the second step: spare way by distance, so that one whale is called two in 1% (one_whale.py)

The program of the first test (../depth-ahead/ahead.py) does the scores, with the depths freed of range and bearing recorder by recorder (../own-recorder)."""
import csv
import gzip
import io
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "depth-ahead"))
import ahead as A  # noqa: E402

FAST = A.SPEED / (1 - A.SPEED / 1500)       # m of way per second between two arrivals, for a whale at 2.5 m/s that swims towards the recorder
# spare way (m) for whales nearer than 2, 2.5, 3, 3.5 and 4 km: the 99% values of one-whale.txt, rounded up, never below 300
SURE = {"test": np.array([300, 450, 1100, 1650, 2000.0]), "development": np.array([300, 300, 400, 400, 650.0])}
ROWS = list(csv.DictReader(io.TextIOWrapper(gzip.open(HERE / "ends.csv.gz"))))


class Later(A.Later):
    """pairs of an earlier and a later whale. rule "first": as published. "ends": the end of the one is farther from the start of the other than a whale can swim
    from the first click of the one place to the last of the other, and SPARE. "sure": the same with the spare way of SURE, the larger of the two whales'. "both": both rules. "whole": T-3784 of @weals-theater, without their finer bound"""

    def __init__(self, season, rule="ends", spare=A.SPARE, fast=FAST):
        r = [q for q in ROWS if q["deployment"] in A.SEASONS[season]]
        self.W = W = A.E.Whales([(q["deployment"], q["file"], float(q["depth"]), float(q["range"]), float(q["bearing"])) for q in r])
        W.station = W.dep.copy()
        t = np.array([A.datetime.strptime(q["file"], "%Y%m%dT%H%M%S").replace(tzinfo=A.timezone.utc).timestamp() for q in r])
        g = {k: np.array([float(q[k]) for q in r]) for k in ("first", "last", "x0", "y0", "from0", "till0", "off0", "x1", "y1", "from1", "till1", "off1")}
        self.first, self.last = t + g["first"], t + g["last"]
        I, J = [], []
        for s in dict.fromkeys(W.dep):
            k = np.flatnonzero(W.dep == s)
            i, j = np.meshgrid(k, k, indexing="ij")
            wait = self.first[j] - self.last[i]
            m = (wait >= A.SOON) & (wait < A.LATE)
            I.append(i[m]), J.append(j[m])
        i, j = np.concatenate(I), np.concatenate(J)
        wait = self.first[j] - self.last[i]
        middle = np.hypot(W.x[i] - W.x[j], W.y[i] - W.y[j])
        ends = np.hypot(g["x1"][i] - g["x0"][j], g["y1"][i] - g["y0"][j])
        most = fast * (t[j] + g["till0"][j] - t[i] - g["from1"][i] + 1)
        length = fast * (self.last - self.first + 1)
        first = middle > A.SPEED * wait + A.SPARE
        far = np.maximum(W.r[i], W.r[j])
        band = SURE[season][np.digitize(far, [2000, 2500, 3000, 3500])]
        ok = {"first": first, "sure": ends > most + band, "ends": ends > most + spare, "both": first & (ends > most + spare), "reach": first & (ends <= most + spare), "whole": first & (middle > fast * (wait + 1) + 2 * length[i] + 2 * length[j] + spare)}[rule]
        self.i, self.j, self.wait, self.apart = i[ok], j[ok], wait[ok] / 60, ends[ok] / 1e3
        self.over = (ends - most)[ok]
        self.names, self.day = np.unique(W.day[self.j], return_inverse=True)
        self.heavy = np.isin(self.names[self.day], A.HEAVY)
        self.off = g["off0"], g["off1"]


def count():
    P = Later("test")
    print(f"clicks at an end lie from their place: middle {np.median(np.r_[P.off]):.0f} m, one in twenty more than {np.percentile(np.r_[P.off], 95):.0f} m")
    for season in A.SEASONS:
        for rule, say in (("first", "as published"), ("whole", "whole tracks (T-3784, simple bound)"), ("ends", "by the ends"), ("both", "as published and by the ends"), ("reach", "as published, but within reach by the ends")):
            P = Later(season, rule)
            w = np.bincount(P.day, 1 / np.bincount(P.j)[P.j])
            print(f"{season}, {say}: {len(P.i)} pairs, {len(set(P.j))} later whales on {len(w)} days worth {w.sum() ** 2 / (w ** 2).sum():.1f} equal ones, without the two heavy days {len(set(P.j[~P.heavy]))} later whales")


def draw(a):
    amount, seed, rule = a
    P = Later("test", rule)
    rng, W, t = np.random.default_rng(seed), P.W, (P.first + P.last) / 120
    d = np.zeros(len(t))
    for q in dict.fromkeys(W.day):
        k = np.flatnonzero(W.day == q)
        s = np.hypot(W.x[k][:, None] - W.x[k], W.y[k][:, None] - W.y[k]) / 1e3
        C = amount * np.exp(-(s / 3.5) ** 2 - ((t[k][:, None] - t[k]) / 70) ** 2) + (1 - amount + 1e-6) * np.eye(len(k))
        d[k] = np.linalg.cholesky(C) @ rng.normal(size=len(k))
    x, y, k = A.slope(P, d)
    b, n = 0.41, k.max() + 1
    e, v = np.bincount(k, y ** 2 - (y - b * x) ** 2, n), np.bincount(k, y ** 2, n)
    q = rng.integers(n, size=(500, n))
    return A.held(P.planned(d, 500, seed)), np.percentile(e[q].sum(1) / v[q].sum(1), 2.5) > 0


def power(n=200, rule="ends"):
    with Pool() as pool:
        for amount in (0.62, 0.35, 0.0):
            r = np.array(pool.map(draw, [(amount, s, rule) for s in range(int(n))]))
            print(f"likeness {amount:.2f} side by side, fading over 3.5 km and 70 min: likeness holds in {r[:, 0].mean():.0%}, forecast in {r[:, 1].mean():.0%}, both in {r.all(1).mean():.0%} of {n} draws")


def gain(rule, spare=A.SPARE, only=None, learn="development", test="test"):
    """squared error saved on the later whales, the multiple learned on the development seasons by the same rule"""
    x, y, _ = A.slope(*(lambda Q: (Q, Q.W.plain()))(Later(learn, rule, spare)))
    b = (x * y).sum() / (x * x).sum()
    P = Later(test, rule, spare)
    d = P.W.plain()
    if only is not None:
        m = np.isin(P.j, only)
        P.i, P.j = P.i[m], P.j[m]
    x, y, k = A.slope(P, d)
    e, v = np.bincount(k, y ** 2 - (y - b * x) ** 2), np.bincount(k, y ** 2)
    q = np.random.default_rng(1).integers(len(e), size=(A.REPS, len(e)))
    return b, e.sum() / v.sum(), *np.percentile(e[q].sum(1) / v[q].sum(1), [2.5, 97.5]), len(y)


def score():
    print("by the ends")
    P, d = verdict("ends")
    print("without a vote")
    targets = np.unique(P.j)
    for rule, say in (("first", "as published"), ("both", "as published and by the ends"), ("reach", "as published, but within reach by the ends"), ("whole", "whole tracks, simple bound")):
        Q = Later("test", rule)
        g, h = gain(rule), gain(rule, only=targets)
        print(f"  {say}: {A.text(Q.likeness(d, Q.draws(A.REPS)))}; forecast {g[1]:+.1%} ({g[2]:+.1%} to {g[3]:+.1%}), on the later whales of the test above {h[1]:+.1%} ({h[2]:+.1%} to {h[3]:+.1%}, {h[4]})")
    for spare in (0, 150, 600, 1000):
        Q = Later("test", "ends", spare)
        g = gain("ends", spare)
        print(f"  spare way {spare} m: {A.text(Q.likeness(d, Q.draws(A.REPS)))}; forecast {g[1]:+.1%} ({g[2]:+.1%} to {g[3]:+.1%})")
    D = P.draws(A.REPS)
    for a, b in ((1, 5), (5, 15), (15, 45)):
        print(f"  {a} to {b} min later: {A.text(P.likeness(d, D, (P.wait >= a) & (P.wait < b)))}")


def verdict(rule, season="test"):
    P = Later(season, rule)
    d = P.W.plain()
    p, g = P.planned(d), gain(rule, learn=next(s for s in A.SEASONS if s != season), test=season)
    print(f"  earlier and later whale: {A.text(p[0])}\n  without 10 and 11 September 2018: {A.text(p[1])}\n  less the usual course of the day and strangers at the spot: {A.text(p[2])}")
    print(f"  forecast {g[0]:.2f} times the mean of the earlier whales: {g[1]:+.1%} of the squared error ({g[2]:+.1%} to {g[3]:+.1%}), {g[4]} later whales")
    print("  STANDS" if A.held(p) and g[2] > 0 else "  NOT SHOWN FOR SURELY DIFFERENT WHALES")
    return P, d


def sure_count():
    for season in A.SEASONS:
        P = Later(season, "sure")
        w = np.bincount(P.day, 1 / np.bincount(P.j)[P.j])
        print(f"{season}, spare way by distance: {len(P.i)} pairs, {len(set(P.j))} later whales on {len(w)} days worth {w.sum() ** 2 / (w ** 2).sum():.1f} equal ones, without the two heavy days {len(set(P.j[~P.heavy]))} later whales")


def at_most():
    """returning whales that pass the first rule: at most e / (1 - e) for each candidate pair that fails it, e the share of single tracks called two (one-whale.txt)"""
    P, every = Later("test"), Later("test", "ends", -1e9)
    fail = ~np.isin(every.i * 10 ** 6 + every.j, P.i * 10 ** 6 + P.j)
    far = np.maximum(every.W.r[every.i], every.W.r[every.j])
    e = np.array([0, 0.049, 0.14])[np.digitize(far, [2000, 3000])]           # shares nearer than 2, 3 and 4 km
    n = int(np.ceil((e / (1 - e))[fail].sum()))
    print(f"  {fail.sum()} candidate pairs fail the first rule. If all of them were one whale, {n} more would pass it, of {len(P.i)}")
    order = np.argsort(P.over)[:n]
    d, m = P.W.plain(), np.ones(len(P.i), bool)
    m[order] = False
    print(f"  without the {n} pairs nearest to the limit: {A.text(P.likeness(d, P.draws(A.REPS), m))}")
    w = 1 / np.bincount(P.j)[P.j]
    m[:] = True
    m[np.argsort(-w * d[P.i] * d[P.j])[:n]] = False
    print(f"  without the {n} pairs that speak loudest for a likeness: {A.text(P.likeness(d, P.draws(A.REPS), m))}")


def sure():
    print("spare way by distance")
    P, d = verdict("sure")
    print("without a vote")
    at_most()
    print("  the development seasons, spare way by distance, multiple learned on the test seasons")
    verdict("sure", "development")
    Q, targets = Later("test", "first"), np.unique(P.j)
    h = gain("first", only=targets)
    print(f"  as published, on the later whales of the test above: forecast {h[1]:+.1%} ({h[2]:+.1%} to {h[3]:+.1%}, {h[4]})")
    for say, m in (("both whales nearer than 2 km", np.maximum(P.W.r[P.i], P.W.r[P.j]) < 2000), ("nearer than 2.5 km", np.maximum(P.W.r[P.i], P.W.r[P.j]) < 2500)):
        print(f"  {say}: {A.text(P.likeness(d, P.draws(A.REPS), m))}")


if __name__ == "__main__":
    {"count": count, "power": power, "score": score, "sure-count": sure_count, "sure-power": lambda n=200: power(n, "sure"), "sure": sure}[sys.argv[1]](*sys.argv[2:])
