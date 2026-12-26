"""Off Virginia to Florida: does the counting of T-2564 make whales look faster in company? Made-up whales through its programs. See plan.md.

    python3 sea.py fit        which seas look like the real one -> fit.csv, on every third recording. Shows no slope
    python3 sea.py score      the slope of T-2564 less that of every sea that looks real"""
import csv
import gzip
import itertools
import os
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from numba import njit
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
ADEON, CROWD = HERE.parent / "adeon", HERE.parent / "crowd-pace"
sys.path.insert(0, str(ADEON))
import far  # noqa: E402
import lander  # noqa: E402
import pace  # noqa: E402

lander.directions = lambda d, cal, least: (d, d[:, 2])     # our clicks come with their bearing, there is no array to solve
lander.azel = lambda u, up: (u, None)
slow = far.turn


@njit
def quick(x):
    out = np.empty(x.shape)
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            v = x[i, j]
            out[i, j] = v - 360.0 if v >= 180 else v + 360.0 if v < -180 else v
    return out


far.turn = lambda x: quick(np.ascontiguousarray(x)) if np.ndim(x) == 2 else slow(x)   # the same result four times as fast
TABLES = "development", "test-ble", "test-other", "test-third", "late"
REGION, EVEN, JOBS, REPS = "Off Virginia to Florida", 0.10, 28, 4000
CLASSES = (1, 1), (2, 2), (3, 4), (5, 99)                  # whales really found in the recording
GRID = [dict(lost=a, stray=b, blur=c, near=d, rough=e) for a, b, c, d, e in itertools.product((0.8, 1.0, 1.3), (0.0, 5.0), (0.5, 1.2), (0, 1), (1.0, 1.5))]


def real():
    """recordings with their whales: the rows of T-2564 with times, bearing and steady intervals from the tables they were made of"""
    T = defaultdict(list)
    for t in TABLES:
        for r in csv.DictReader(open(ADEON / f"pace-{t}.csv")):
            T[r["recording"]].append(r)
    rows = list(csv.DictReader(gzip.open(CROWD / "atlantic.csv.gz", "rt")))
    uneven = [r["unevenness"] for r in csv.DictReader(gzip.open(CROWD / "atlantic-even.csv.gz", "rt"))]
    F, W, last = {}, [], defaultdict(float)
    for r, u in zip(rows, uneven):
        if r["region"] != REGION:
            continue
        q = min(T[r["recording"]], key=lambda x: abs(float(x["pace"]) - float(r["interval"])))
        assert abs(float(q["pace"]) - float(r["interval"])) < 2e-4
        f = F.setdefault(r["recording"], dict(name=r["recording"], unit=r["recorder"], day=r["recorder"] + r["day"], hour=float(q["hour"]), n=0))
        f["n"] += 1
        a, b, p = float(q["start"]), float(q["end"]), float(q["pace"])
        last[r["recorder"]] = max(last[r["recorder"]], b + 30)
        W.append(dict(file=f, a=a, b=b, y=np.log(p), bearing=float(q["bearing"]), steady=min(1.0, float(q["steady"]) * p / (b - a + 60)), uneven=float(u)))
    for f in F.values():
        f["seconds"] = last[f["unit"]]
    return list(F.values()), W


def slope(W, even=False, reps=0):
    """% for each doubling of the whales in the recording, within the recorder, whole days drawn, as in T-2564"""
    if even:
        W = [w for w in W if w["uneven"] < EVEN]
    c = defaultdict(int)
    for w in W:
        c[w["file"]["name"]] += 1
    x, y = np.array([(np.log2(c[w["file"]["name"]]), w["y"]) for w in W]).T
    u, d = (np.unique([w["file"][k] for w in W], return_inverse=True)[1] for k in ("unit", "day"))
    n, k = np.bincount(u), d.max() + 1
    x, y = x - (np.bincount(u, x) / n)[u], y - (np.bincount(u, y) / n)[u]
    S = np.array([np.bincount(d, v, k) for v in (np.ones(len(y)), x, y, x * x, x * y)])
    f = lambda s: 100 * np.expm1((s[4] - s[1] * s[2] / s[0]) / (s[3] - s[1] ** 2 / s[0]))
    if not reps:
        return f(S.sum(1))
    return f(S.sum(1)), f(S @ np.random.default_rng(0).multinomial(k, np.ones(k) / k, size=reps).T)


def likeness(W):
    """whales of one recording: mean product of their paces over their mean square, less the mean of the recorder"""
    u = np.unique([w["file"]["unit"] for w in W], return_inverse=True)[1]
    y = np.array([w["y"] for w in W])
    y = y - (np.bincount(u, y) / np.bincount(u))[u]
    f = np.unique([w["file"]["name"] for w in W], return_inverse=True)[1]
    n, s, q = np.bincount(f), np.bincount(f, y), np.bincount(f, y * y)
    m = n > 1                                              # every recording weighs by its whales
    return ((s[m] ** 2 - q[m]) / (n[m] - 1)).sum() / q[m].sum()


def looks(F, W):
    """whales found in a recording, their middle length (s), share of steady clicks and unevenness, by whales really found there"""
    out = []
    for lo, hi in CLASSES:
        k = [w for w in W if lo <= w["file"]["n"] <= hi]
        out.append((len(k) / sum(lo <= f["n"] <= hi for f in F), np.mean([w["b"] - w["a"] for w in k]), np.median([w["steady"] for w in k]), np.median([w["uneven"] for w in k])))
    return np.array(out)


def found(t, az, f):
    """far.tracks, then the rules of pace.py for a whale: 60 steady intervals"""
    o = np.argsort(t)
    d = np.zeros((len(t), 9))
    d[:, 0], d[:, 2] = t[o], az[o]
    out = []
    for w in far.tracks(d, dict(up=None), f["seconds"]):
        c = pace.clicks(d, None, d[:, 2], w)[0]
        i = pace.pace(c)[0] if len(c) > 3 else []
        if len(i) < pace.LEAST:
            continue
        m, g = np.median(i), np.diff(c)
        ok = (g > 0.7 * m) & (g < 1.3 * m)
        j = ok[1:] & ok[:-1]
        out.append(dict(file=f, a=w[0, 0], b=w[-1, 0], y=np.log(m), bearing=w[:, 1].mean(), steady=min(1.0, len(i) * m / (w[-1, 0] - w[0, 0] + 60)), uneven=np.median(abs(np.diff(g))[j]) / m if j.sum() >= 10 else np.nan))
    return out


def sea(a, truth=None, part=1):
    """every whale of the finding again at its time and bearing, with a pace drawn without regard to company"""
    seed, o = a
    rng, who = np.random.default_rng([5, seed]), np.random.default_rng([6, seed])   # clicks; whales, the same ones when the sign is turned
    F, W = real()
    usual, by = defaultdict(list), defaultdict(list)
    for w in W:
        usual[w["file"]["unit"]].append(w["y"])
        by[w["file"]["name"]].append(w)
    usual, common, last = {u: np.sort(v) for u, v in usual.items()}, {}, {}
    if o.get("planted"):
        m = {u: np.mean([np.log2(w["file"]["n"]) for w in W if w["file"]["unit"] == u]) for u in usual}
    F.sort(key=lambda f: (f["unit"], f["hour"]))
    for f in F:                                            # the common pace of the hour
        h, t = last.get(f["unit"], (0.0, -1e9))
        r = np.exp(-(f["hour"] - t) / o["fade"])
        h = r * h + np.sqrt(1 - r * r) * who.normal()
        common[f["name"]], last[f["unit"]] = h, (h, f["hour"])
    out = []
    for f in F[::part]:
        T, S = [], []
        for w in by[f["name"]]:
            for copy in range(1 + (who.random() < o["extra"] % 1) + int(o["extra"])):
                b0, own, move = w["bearing"], who.normal(), who.normal(size=2)
                if copy:                                   # a whale that was not found: near this one, or anywhere
                    b0 += 5 * move[0] if o["near"] else 180 * (2 * norm.cdf(move[0]) - 1)
                z = o.get("sign", 1) * (np.sqrt(o["shared"]) * common[f["name"]] + np.sqrt(1 - o["shared"]) * own) + o["slower"]
                y = np.quantile(usual[f["unit"]], norm.cdf(z)) + np.log1p(o.get("stretch", 0.0))   # all whales slower, only in natural.py
                if o.get("planted"):
                    y += np.log1p(o["planted"] / 100) * (np.log2(f["n"]) - m[f["unit"]])
                lo, hi = max(0.0, w["a"] - 30), min(f["seconds"], w["b"] + 30)
                n = int((hi - lo) / np.exp(y) * 1.5) + 5
                t = lo + rng.uniform(0, np.exp(y)) + np.cumsum(np.exp(y) * (1 + rng.normal(0, o["rough"] * min(w["uneven"], 0.15) / 0.954, n)))
                t = t[(t < hi) & (rng.random(n) < w["steady"] ** (o["lost"] / 3))]
                T.append(t), S.append(b0 + rng.normal(0, o["blur"], len(t)))
                if truth is not None:
                    truth.append((f["name"], y))
        n = rng.poisson(o["stray"] * f["seconds"])
        T.append(rng.uniform(0, f["seconds"], n)), S.append(rng.uniform(-180, 180, n))
        out += found(np.concatenate(T), far.turn(np.concatenate(S)), f)
    return F[::part], out


def match(o):
    """extra whales so that as many are found as in the real recordings, then how the sea looks. A third of the recordings"""
    o = dict(o, shared=0.5, slower=0.0, fade=6.0)
    F, W = real()
    F = sorted(F, key=lambda f: (f["unit"], f["hour"]))[::3]
    names = {f["name"] for f in F}
    W = [w for w in W if w["file"]["name"] in names]
    want, extra = looks(F, W), 0.0
    for k in range(3):
        G, V = sea((k, dict(o, extra=extra)), part=3)
        if k < 2:
            extra = min(3.0, max(0.0, (1 + extra) * len(W) / max(len(V), 1) - 1))
    got = looks(G, V)
    return dict(o, extra=round(extra, 3), found=round(len(V) / len(W), 3), distance=round(float(np.mean(abs(np.log(got / want)))), 3), likeness=round(float(likeness(V)), 2)), got


def fit():
    F, W = real()
    print(f"real: {len(W)} whales in {len(F)} recordings, likeness in one recording {likeness(W):+.2f}; found, length (s), steady share, unevenness, by whales in the recording")
    print("   ", " | ".join(f"{lo}-{hi}: {v[0]:.2f} {v[1]:.0f} {v[2]:.2f} {v[3]:.3f}" for (lo, hi), v in zip(CLASSES, looks(F, W))))
    with Pool(JOBS) as P:
        R = P.map(match, GRID, chunksize=1)
    R.sort(key=lambda r: r[0]["distance"])
    with open(HERE / "fit.csv", "w", newline="") as f:
        w = csv.DictWriter(f, R[0][0].keys(), lineterminator="\n")
        w.writeheader(), w.writerows(r for r, _ in R)
    for r, g in R:
        print({k: v for k, v in r.items() if k not in ("shared", "slower", "fade")}, " | ".join(f"{v[0]:.2f} {v[1]:.0f} {v[2]:.2f} {v[3]:.3f}" for v in g))


PAIRS, PLANT, LEVEL = 4, -2.3, 98.33                       # 98.33% is the range T-2564 planned for this region
PACES = dict(shared=0.5, slower=0.0, fade=6.0), dict(shared=0.8, slower=0.3, fade=72.0)


def voters():
    """every setting of fit.csv with a distance up to 0.10, each with a common pace like the real one and with a stronger one that lasts for days and slower whales"""
    R = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(HERE / "fit.csv"))]
    return [{**{k: r[k] for k in ("lost", "stray", "blur", "near", "rough", "extra")}, **q} for r in R if r["distance"] <= 0.10 for q in PACES]


def slopes(a):
    V = sea(a)[1]
    return slope(V), slope(V, even=True), likeness(V)


def score():
    F, W = real()
    A = voters()
    S = [(n, dict(o, sign=g)) for o in A + [dict(A[0], planted=PLANT)] for n in range(PAIRS) for g in (1, -1)]
    with Pool(JOBS) as P:
        V = np.array(P.map(slopes, S, chunksize=1)).reshape(len(A) + 1, PAIRS, 2, 3)
    for w, name in enumerate(("ALL WHALES, votes", "only even tracks, no vote")):
        v, D = slope(W, w == 1, REPS)
        t = [50 - LEVEL / 2, 50 + LEVEL / 2]
        print(f"{name}: as counted {v:+.2f}% ({np.percentile(D, t[0]):+.1f} to {np.percentile(D, t[1]):+.1f})")
        q = V[:, :, :, w].mean(2)                          # a pair is one number
        e = np.sqrt(q[:-1].var(1, ddof=1).mean() / PAIRS)  # one standard error for all seas
        top = []
        for k, o in enumerate(A):
            a, b = np.percentile(D - np.random.default_rng(1).normal(q[k].mean(), e, REPS), t)
            top.append(b)
            print(f"   {' '.join(f'{x} {y:g}' for x, y in o.items())}, likeness {V[k, :, :, 2].mean():+.2f}: without a link {q[k].mean():+.2f}%; left {v - q[k].mean():+.1f}% ({a:+.1f} to {b:+.1f})")
        print(f"   standard error of a sea {e:.2f}; {PLANT}% planted in the first sea comes back as {q[-1].mean() - q[0].mean():+.2f}%")
        top = np.array(top)
        print(f"  -> {'STANDS' if (top < 0).all() else 'NOT SHOWN ANY MORE' if (top >= 0).mean() > 0.5 else 'UNDECIDED'}: below 0 in {(top < 0).sum()} of {len(top)} seas")


if __name__ == "__main__":
    {"fit": fit, "score": score}[sys.argv[1]]()
