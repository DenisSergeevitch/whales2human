"""Does the water of the same hour carry the hunting whales at Cape Hatteras, and so make their common course (T-1976)?

    python3 water.py count                  how much there is to compare. Nothing of the drifts
    python3 water.py sources [WORK]         how well the water sources agree with each other. No whale
    python3 water.py worlds 200 [WORK]      made whales in measured water: what this test can see
    python3 water.py score [WORK]           the planned score
    python3 water.py looks [WORK]           what stands beside it, without a vote

WORK holds model.csv of fetch.py. Without it the lines of the model are left out.

A whale at compass bearing b that moves with velocity V drifts round the recorder by V x (direction b) / distance. Only the part across the line of sight counts:
V_east cos b - V_north sin b, clockwise. For each whale: its drift in units of its error, cut at 3, and the same part of the water of that hour.
Score = sum(w * drift * water) / sum(w * |drift * water|): 1 all whales go with the water, -1 all against it, 0 no relation. Needs numpy."""
import collections
import csv
import datetime
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "whale-minutes"
sys.path.insert(0, str(HERE.parent / "place-hour"))
from years import widening  # noqa: E402

NORTH = {"HAT2017-509": -177.8, "HAT2018-381": 6.4, "HAT2018-501": -128.8, "HAT2019-378": -176.7}
EPOCH = datetime.datetime(1970, 1, 1)
CUT, APART, LIMIT, DRAWS, SHIFTS = 3.0, 12.0, 0.40, 4000, 2000
VOTE = "a6_mean"


def whales():
    """selection and drift of ../place-hour/elsewhere.py"""
    kind = {(x["recorder"], x["day"]): x["kind"] for x in csv.DictReader(open(TABLES / "days.csv"))}
    X = []
    for r, north in NORTH.items():
        fit = {x["recording"]: x["fit"] for x in csv.DictReader(gzip.open(TABLES / f"recordings/{r}.csv.gz", "rt"))}
        L = collections.defaultdict(list)
        for x in csv.DictReader(gzip.open(TABLES / f"minutes/{r}.csv.gz", "rt")):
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
            at = (datetime.datetime.strptime(rec[:15], "%Y%m%dT%H%M%S") - EPOCH).total_seconds() / 3600 + p[:, 0].mean() / 60
            X.append(dict(deployment=r, rec=rec, at=at, b=np.median(b) - north, s=s, e=e, first=p[0, 0], last=p[-1, 0], kind=kind.get((r, rec[:8]), "")))
    return sorted(X, key=lambda x: x["at"])


def water(work=None):
    """{name: {hour since 1970: complex velocity, m/s}}"""
    W = {}
    for path in [HERE / "mooring.csv.gz", HERE / "radar.csv.gz"] + ([Path(work) / "model.csv"] if work else []):
        rows = list(csv.reader(gzip.open(path, "rt") if path.suffix == ".gz" else open(path)))
        T = [int((datetime.datetime.strptime(r[0], "%Y-%m-%dT%H") - EPOCH).total_seconds() // 3600) for r in rows[1:]]
        for k in range(1, len(rows[0]), 2):
            W[rows[0][k][:-5]] = {t: complex(float(r[k]), float(r[k + 1])) / 100 for t, r in zip(T, rows[1:]) if r[k]}
    return W


class Data:
    def __init__(self, keep=lambda x: True):
        self.X = X = [x for x in whales() if keep(x)]
        self.at, b, self.s, self.e = (np.array([x[k] for x in X]) for k in ("at", "b", "s", "e"))
        self.h = np.round(self.at).astype(int)
        self.rec, self.dep = np.array([x["rec"] for x in X]), np.array([x["deployment"] for x in X])
        self.unit = np.cumsum(np.r_[True, np.diff(self.at // 24) > 2]) - 1          # runs of dates at most two apart
        _, inv, n = np.unique(self.rec, return_inverse=True, return_counts=True)
        self.w = 1 / np.sqrt(n[inv])
        self.side = np.exp(-1j * np.radians(b))                                      # (cos b, -sin b) in (east, north)
        self.z = np.clip(self.s / self.e, -CUT, CUT)
        self.one = np.eye(self.unit.max() + 1)[self.unit]
        i, j = np.triu_indices(len(X), 1)
        first, last = (np.array([x[k] for x in X]) for k in ("first", "last"))
        c = np.cos(np.radians(b[i] - b[j]))
        k = (self.rec[i] == self.rec[j]) & (c < np.cos(np.radians(APART))) & (np.minimum(last[i], last[j]) - np.maximum(first[i], first[j]) >= 2)
        self.i, self.j, self.c = i[k], j[k], c[k]

    def across(self, U):
        return (U * self.side.conj()).real

    def of(self, series, shift=0):
        return np.array([series.get(t + shift, np.nan) for t in self.h.tolist()], complex)

    def pairs(self, z):
        """likeness of two whales in one recording, as in T-1976"""
        p = self.c * z[self.i] * z[self.j]
        return p.sum() / abs(p).sum()


def value(D, z, U):
    p = np.nan_to_num(D.w * z * D.across(U))
    return p.sum() / abs(p).sum()


def score(D, z, U, rng, draws=DRAWS, wide=None):
    """value, widened 95% interval from whole encounters, encounters, their worth in equal ones, whales"""
    p = np.nan_to_num(D.w * z * D.across(U))
    a, t = D.one.T @ abs(p), D.one.T @ p
    a, t = a[a > 0], t[a > 0]
    k = rng.multinomial(len(a), np.full(len(a), 1 / len(a)), size=draws)
    lo, hi = np.percentile((k @ t) / (k @ a), [2.5, 97.5])
    v, wide = t.sum() / a.sum(), wide or widening(a)
    return v, v - wide * (v - lo), v + wide * (hi - v), len(a), a.sum() ** 2 / (a**2).sum(), int((p != 0).sum())


def strangers(D, z, series, rng, shifts=SHIFTS):
    """the same whales with the water of another time: all moved together by 5 to 60 days, earlier or later. Kept if at least 80% of the whales have water then"""
    out = []
    for d in rng.permutation(np.r_[-1440:-119, 120:1441])[:shifts]:
        U = D.of(series, int(d))
        if np.isfinite(U).mean() >= 0.8:
            out.append(value(D, z, U))
    return np.array(out)


def verdict(o, q95):
    if o[1] > 0 and o[0] > q95:
        return "WITH THE WATER, BUT NOT THE MAIN CAUSE" if o[2] < LIMIT else "WITH THE WATER"
    if -LIMIT < o[1] and o[2] < LIMIT:
        return "NOT THE MAIN CAUSE"
    return "AGAINST THE WATER" if o[2] < 0 else "UNDECIDED"


def world(D, truth, seen, share, own, far, rng, real):
    """whales that move with `share` of a common velocity from the water `truth`, the rest common to an encounter and to 3 hours, and `own` m/s of their own per axis.
    The test sees the water `seen`. real: water of the true hours. If not, each encounter is put at a random time when both were measured."""
    n = len(D.h)
    if real:
        U, P = D.of(truth), D.of(seen)
    else:
        both = np.array(sorted(set(truth) & set(seen)))
        U, P = np.zeros(n, complex), np.zeros(n, complex)
        for u in range(D.unit.max() + 1):
            m = np.flatnonzero(D.unit == u)
            rel = D.h[m] - D.h[m[0]]
            t = both[np.minimum(np.searchsorted(both, both[rng.integers(len(both) - 1)] + rel % 240), len(both) - 1)]
            U[m], P[m] = [truth[x] for x in t.tolist()], [seen[x] for x in t.tolist()]
    ok = np.isfinite(U)
    axis = np.sqrt((abs(U[ok]) ** 2).mean() / 2)
    draw = lambda k: rng.normal(size=k) + 1j * rng.normal(size=k)  # noqa: E731
    block = np.unique(np.floor(D.h / 3) + 1e6 * D.unit, return_inverse=True)[1]
    other = axis * np.sqrt(0.5) * (draw(D.unit.max() + 1)[D.unit] + draw(block.max() + 1)[block])
    V = np.sqrt(share) * np.where(ok, U, 0) + np.sqrt(1 - share) * other + own * draw(n)
    R = np.exp(rng.uniform(*np.log(far), n))
    s = np.degrees(D.across(V) * 0.06 / R) + D.e * rng.normal(size=n)
    return np.clip(s / D.e, -CUT, CUT), P


def worlds(D, W, n):
    print(f"{n} worlds each. The whales are moved by water that the test does not see. It sees the mooring A6")
    print(f"{'moved by':10s} {'seen':10s} {'km':>8s} {'own m/s':>7s} {'share':>5s} {'pairs':>6s} {'score':>6s} {'lower':>6s} {'upper':>6s}  above 0 / inside +-{LIMIT}")
    cases = [("a5oe_200", "a6_mean", False), ("a5oe_50", "a6_mean", False)] + ([("model_500", "a6_mean", True)] if "model_500" in W else [])
    for truth, seen, real in cases:
        for far in ((0.7, 4.0), (2.0, 8.0)):
            for own in (0.3, 0.7):
                for share in (0, 0.25, 0.5, 1):
                    rng, L, wide = np.random.default_rng(11), [], None
                    for _ in range(n):
                        z, P = world(D, W[truth], W[seen], share, own, far, rng, real)
                        if wide is None:
                            a = D.one.T @ np.nan_to_num(D.w * abs(z * D.across(P)))
                            wide = widening(a[a > 0])
                        L.append((D.pairs(z),) + score(D, z, P, rng, 400, wide)[:3])
                    L = np.array(L)
                    m = L.mean(0)
                    print(f"{truth:10s} {seen:10s} {far[0]:3.1f}-{far[1]:3.1f}  {own:7.1f} {share:5.2f} {m[0]:+6.2f} {m[1]:+6.2f} {m[2]:+6.2f} {m[3]:+6.2f}  {(L[:, 2] > 0).mean():6.0%} / {((L[:, 2] > -LIMIT) & (L[:, 3] < LIMIT)).mean():.0%}", flush=True)


def sources(W):
    def alike(a, b):
        t = [x for x in a if x in b]
        A, B = np.array([a[x] for x in t]), np.array([b[x] for x in t])
        f = lambda A, B: (A * B.conj()).mean() / np.sqrt((abs(A) ** 2).mean() * (abs(B) ** 2).mean())  # noqa: E731
        r, q = f(A - A.mean(), B - B.mean()), f(A, B)
        return f"{len(t):6d} h  whole {abs(q):.2f} ({np.degrees(np.angle(q)):+.0f} deg)  changes {abs(r):.2f} ({np.degrees(np.angle(r)):+.0f} deg)  speeds {abs(A).mean():.2f} and {abs(B).mean():.2f} m/s"
    for a, b in (("a6_mean", "a5oe_200"), ("a6_mean", "a5oe_50"), ("a6_200", "a5oe_200"), ("a6_50", "a6_200"), ("a6_50", "radar"), ("a5oe_50", "radar"), ("model_200", "a6_200"), ("model_500", "a6_mean"), ("model_500", "a6_200"), ("model_800", "model_200")):
        if a in W and b in W:
            print(f"{a:10s} {b:10s} {alike(W[a], W[b])}")


def show(name, o, tail=""):
    print(f"{name:52s} {o[0]:+.3f} ({o[1]:+.3f} to {o[2]:+.3f})  {o[5]} whales, {o[3]} encounters worth {o[4]:.1f}{tail}")


def main():
    what, work = sys.argv[1], next((a for a in sys.argv[2:] if not a.isdigit()), None)
    W, D, rng = water(work), Data(), np.random.default_rng(3)
    if what == "count":
        print(len(D.X), "whales,", len(set(D.rec)), "recordings,", D.unit.max() + 1, "encounters,", len(D.i), "pairs in", len(set(D.rec[D.i])), "recordings")
        for d in NORTH:
            print(d, (D.dep == d).sum(), "whales")
        for k in W:
            U = D.of(W[k])
            print(f"{k:10s} {np.isfinite(U).sum():4d} whales with water, across the line of sight {np.sqrt(np.nanmean(D.across(U) ** 2)):.2f} m/s (root mean square)")
    elif what == "sources":
        sources(W)
    elif what == "worlds":
        worlds(D, W, int(sys.argv[2]))
    elif what == "score":
        o, x = score(D, D.z, D.of(W[VOTE]), rng), strangers(D, D.z, W[VOTE], rng)
        q = np.quantile(x, 0.95)
        show("whales and the measured water of their hour", o)
        print(f"water of other times: middle {np.median(x):+.3f}, 95% below {q:+.3f}, {len(x)} shifts")
        print(verdict(o, q))
    elif what == "looks":
        from looks import looks
        looks(D, W, rng)


if __name__ == "__main__":
    main()
