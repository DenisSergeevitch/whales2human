"""Do whales of other deployments go the same way at other places too? Bearings only, one compass (#3158), tables of #2986 in ../whale-minutes.

  python3 elsewhere.py count          how much there is to compare, nothing of the drifts
  python3 elsewhere.py worlds 200     made whales with and without a usual way, at the real places and moments
  python3 elsewhere.py score          the planned score, deployments told apart by their names as the plan has it
  python3 elsewhere.py score as-scored   the same as first run on 26 December 2026. It told deployments apart by a year cut out of the name, so JAX2018-494
                                      and JAX2018-511 were one and 84 pairs were lost. Found by Codex, then by @DenisSergeevitch in review of #3007

A whale at bearing b that swims with velocity V drifts round the recorder by V x (direction b) / distance. Two whales with one velocity: product of the drifts ~ cos(difference of bearings).
Score = sum(cos * drift * drift) / sum(|cos * drift * drift|): 1 always the same way, 0 no relation, as in T-1256 and hour.py."""
import collections
import csv
import datetime
import gzip
import sys

import numpy as np

from years import widening

NORTH = {"HAT2017-509": -177.8, "HAT2018-381": 6.4, "HAT2018-501": -128.8, "HAT2019-378": -176.7, "VAC2018-510": -148.8, "VAC2019-510": 138.0,
         "JAX2017-504": 134.2, "JAX2018-494": -148.6, "JAX2018-511": -56.1, "JAX2020-495": 25.0, "WIL2017-511": -105.4, "WIL2018-504": 26.3, "WIL2019-532": 62.3}
HOUR, DRAWS, LIMIT = 1.0, 4000, 0.125                                   # LIMIT: half of +0.25, what two whales of one recording scored in our two planned tests south of the Gulf of Maine
VOTES = (("A. four places, another deployment, same hour", "HVJW", "hour"), ("B. Cape Hatteras, another deployment, any hour", "H", "any"))
AS_SCORED = "as-scored" in sys.argv


def whales():
    """place, deployment, hours since 2018, date, recording, compass bearing in the middle, drift in degrees a minute, clockwise, and its error"""
    kind = {(x["recorder"], x["day"]): x["kind"] for x in csv.DictReader(open("../whale-minutes/days.csv"))}
    X = []
    for r, north in NORTH.items():
        fit = {x["recording"]: x["fit"] for x in csv.DictReader(gzip.open(f"../whale-minutes/recordings/{r}.csv.gz", "rt"))}
        L = collections.defaultdict(list)
        for x in csv.DictReader(gzip.open(f"../whale-minutes/minutes/{r}.csv.gz", "rt")):
            f = fit.get(x["recording"])
            if x["bearing"] and kind.get((r, x["recording"][:8])) != "other" and not (f and float(f) < 70):
                L[x["recording"], x["whale"]].append((int(x["minute"]), float(x["bearing"])))
        for (rec, _), p in L.items():
            p = np.array(p)
            if len(p) < 4:
                continue
            t, b = p[:, 0] - p[:, 0].mean(), np.degrees(np.unwrap(np.radians(p[:, 1])))
            s = (t * b).sum() / (t * t).sum()
            e = np.sqrt(max(((b - b.mean() - s * t) ** 2).sum() / (len(p) - 2), 0.25) / (t * t).sum())
            at = datetime.datetime.strptime(rec[:15], "%Y%m%dT%H%M%S") - datetime.datetime(2018, 1, 1)
            X.append((r[0], r, at.total_seconds() / 3600, at.days, rec, np.median(b) - north, s, e))
    return sorted(X, key=lambda x: (x[0], x[2]))


class Data:
    def __init__(self):
        X = whales()
        self.place, self.rec = np.array([x[0] for x in X]), np.array([x[0] + x[4] for x in X])
        self.h, day, self.b, self.s, self.err = (np.array([x[k] for x in X], float) for k in (2, 3, 5, 6, 7))
        self.deployment = np.array(["JAX2018-494" if AS_SCORED and x[1] == "JAX2018-511" else x[1] for x in X])
        self.calendar = np.array([int(x[4][:4]) for x in X])
        new = np.r_[True, (self.place[1:] != self.place[:-1]) | (np.diff(day) > 2)]
        self.unit = np.cumsum(new) - 1                                  # runs of dates at most two apart at one place
        _, inv, n = np.unique(self.rec, return_inverse=True, return_counts=True)
        self.w = 1 / np.sqrt(n[inv])
        self.cos = np.cos(np.radians(self.b[:, None] - self.b[None]))
        same = self.place[:, None] == self.place[None]
        self.other = same & (self.deployment[:, None] != self.deployment[None]) & (abs(self.h[:, None] - self.h[None]) > 24 * 30)
        self.gap = abs(self.h[:, None] - self.h[None])
        self.clock = abs((self.h[:, None] - self.h[None] + 12) % 24 - 12)
        self.inside = same & (self.unit[:, None] == self.unit[None])

    def pairs(self, places, how):
        use = np.isin(self.place, list(places))
        K = self.other & use[:, None] & use[None]
        return K & (self.clock <= HOUR) if how == "hour" else K

    def near(self, s, places):
        use = np.isin(self.place, list(places))
        A, T = self.sums(s, self.inside & use[:, None] & use[None] & (self.gap > 0.05) & (self.gap <= 1.6))
        return T.sum() / A.sum()

    def sums(self, s, K):
        P = self.cos * np.outer(self.w * s, self.w * s) * K
        one = np.eye(self.unit.max() + 1)[self.unit]
        return one.T @ np.abs(P) @ one, one.T @ P @ one


def interval(A, T, rng, draws=DRAWS, f=None):
    m = A.sum(0)
    use = np.flatnonzero(m > 0)
    k = np.stack([np.bincount(q, minlength=len(m)) for q in use[rng.integers(len(use), size=(draws, len(use)))]]).astype(float)
    if np.allclose(A, np.diag(np.diag(A))):
        x = (k @ np.diag(T)) / np.maximum(k @ np.diag(A), 1e-9)
    else:
        x = np.einsum("ni,ij,nj->n", k, T, k) / np.maximum(np.einsum("ni,ij,nj->n", k, A, k), 1e-9)
    v, (lo, hi), f = T.sum() / A.sum(), np.percentile(x, [2.5, 97.5]), f or widening(m[use])
    return v, v - f * (v - lo), v + f * (hi - v), len(use), m.sum() ** 2 / (m**2).sum()


def verdict(o, control):
    """control: score of whales of one stay up to 1.6 hours apart. If the drifts show no common way there, they could not show a usual one"""
    return "A USUAL WAY" if o[1] > 0 else "NOT THE MAIN CAUSE" if o[2] < min(LIMIT, control / 2) else "UNDECIDED"


def world(D, usual, rng, steady, common=0.40, own=0.7):
    """velocities in m/s: a share of the common variance is the place's own way, steady or half of it by the hour, the rest is new in each encounter and every 3 hours. Distances 0.7 to 3 km.
    0.40 m/s makes whales with one usual way score about +0.25, as two whales of one recording really do"""
    s = np.zeros(len(D.h))
    for p in set(D.place):
        c = rng.normal(size=(2, 3)) * np.sqrt([1, 0, 0] if steady else [0.5, 0.25, 0.25])
        i = np.flatnonzero(D.place == p)
        t = 2 * np.pi * D.h[i] / 24
        fixed = c @ np.array([np.ones(len(i)), np.sqrt(2) * np.cos(t), np.sqrt(2) * np.sin(t)])
        block = np.unique(np.floor(D.h[i] / 3) + 1e6 * D.unit[i], return_inverse=True)[1]
        fresh = rng.normal(size=(2, block.max() + 1))[:, block]
        V = common * (np.sqrt(usual) * fixed + np.sqrt(1 - usual) * fresh) + own * rng.normal(size=(2, len(i)))
        b = np.radians(D.b[i])
        r = np.exp(rng.uniform(np.log(700), np.log(3000), len(i)))
        s[i] = np.degrees((V[0] * np.cos(b) - V[1] * np.sin(b)) / r * 60) + rng.normal(size=len(i)) * D.err[i]
    return s


if __name__ == "__main__":
    D = Data()
    if sys.argv[1] == "count":
        for p, name in zip("HVJW", ("Cape Hatteras", "Virginia Canyons", "Jacksonville", "Wilmington")):
            i = D.place == p
            print(f"{name}: {i.sum()} whales in {len(set(D.rec[i]))} recordings, {len(set(D.unit[i]))} encounters, {len(set(D.deployment[i]))} deployments")
        for name, places, how in VOTES:
            A = (np.outer(D.w, D.w) * abs(D.cos) * D.pairs(places, how))
            one = np.eye(D.unit.max() + 1)[D.unit]
            m = (one.T @ A @ one).sum(0)
            K = D.pairs(places, how)
            print(f"{name}: {K.sum() // 2} pairs of whales, {(m > 0).sum()} encounters, worth {m.sum()**2 / (m**2).sum():.1f} by numbers alone. "
                  f"{(K & (D.calendar[:, None] == D.calendar[None])).sum() // 2} pairs lie in one calendar year")
    elif sys.argv[1] == "worlds":
        rng, n = np.random.default_rng(20261226), int(sys.argv[2])
        for usual in (0, 0.25, 0.5, 1):
            for name, places, how in VOTES:
                K, c, v = D.pairs(places, how), collections.Counter(), []
                for q in range(n):
                    s = world(D, usual, rng, how == "any")
                    A, T = D.sums(s, K)
                    o = interval(A, T, rng, 1000)
                    c[verdict(o, D.near(s, places))] += 1
                    v.append(o[0])
                print(f"usual way {usual:4.0%} of the common variance, {name[:2]} " + ", ".join(f"{k} {c[k] / n:.0%}" for k in ("A USUAL WAY", "NOT THE MAIN CAUSE", "UNDECIDED")) + f"; score {np.mean(v):+.3f} +- {np.std(v):.3f}", flush=True)
    elif sys.argv[1] == "score":
        for name, places, how in VOTES:
            o = interval(*D.sums(D.s, D.pairs(places, how)), np.random.default_rng(20261226))
            print(f"THE TEST {name}: {o[0]:+.3f}, widened {o[1]:+.3f} to {o[2]:+.3f}, {o[3]} encounters, worth {o[4]:.1f}. Whales of one stay up to 1.6 hours apart {D.near(D.s, places):+.3f}: {verdict(o, D.near(D.s, places))}")
        for name, places, how in [("four places, another deployment, any hour", "HVJW", "any"), ("Cape Hatteras, same hour", "H", "hour"), ("Virginia Canyons, same hour", "V", "hour"), ("Virginia Canyons, any hour", "V", "any"),
                                  ("Jacksonville, any hour", "J", "any"), ("Wilmington, any hour", "W", "any")]:
            o = interval(*D.sums(D.s, D.pairs(places, how)), np.random.default_rng(20261226))
            print(f"no vote, {name}: {o[0]:+.3f}, widened {o[1]:+.3f} to {o[2]:+.3f}, {o[3]} encounters, worth {o[4]:.1f}")
        for places, name in (("HVJW", "four places"), ("H", "Cape Hatteras")):
            use = np.isin(D.place, list(places))
            for lo, hi in ((0.05, 0.6), (0.6, 1.6), (1.6, 4), (4, 12), (12, 72)):
                o = interval(*D.sums(D.s, D.inside & use[:, None] & use[None] & (D.gap > lo) & (D.gap <= hi)), np.random.default_rng(20261226))
                print(f"no vote, control, {name}, whales of one stay {lo:g} to {hi:g} hours apart: {o[0]:+.3f}, widened {o[1]:+.3f} to {o[2]:+.3f}, {o[3]} encounters")
