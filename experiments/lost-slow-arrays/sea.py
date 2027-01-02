"""Do slow whales get lost at the arrays of T-2564, so that company looks fast? Made-up whales in place of the real ones. See plan.md.

    python3 sea.py fit        which seas look like the real one -> fit.csv. Shows no slope
    python3 sea.py score      the slope of T-2564 less that of every sea that looks real"""
import csv
import gzip
import itertools
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
GULF = HERE.parent / "gulf-pace"
sys.path.insert(0, str(GULF))
import tracks  # noqa: E402

SITES = "rest2018", "canyon2019", "slope2019"             # the new hours of T-2564
EVEN, NEAR, REPS, JOBS = 0.10, 1800.0, 4000, 20            # as in T-2564; the last: programs at once
FADE = 4.0                                                # hours in which the common pace of the hour fades
GRID = [dict(shared=a, lost=b, stray=c, slower=d) for a, b, c, d in itertools.product((0.5, 0.7, 0.9), (1.0, 1.5, 2.0), (0.0, 0.5), (0.0, 0.3))]
CLASSES = (1, 2), (3, 5), (6, 11), (12, 999)               # even whales found in the file


def table(name, s):
    o = gzip.open if name == "minutes" else open
    return list(csv.DictReader(o(GULF / f"{name}-{s}.csv{'.gz' if name == 'minutes' else ''}", "rt")))


def real():
    """files and even whales: site, file, first, last, log interval, course of the angle and of the interval, evenness, clicks missed"""
    W, F = [], {}
    for c, s in enumerate(SITES):
        M = defaultdict(list)
        for q in table("minutes", s):
            M[q["whale"]].append((float(q["time"]), float(q["interval"]), float(q["sine"])))
        for w, e, h in zip(table("whales", s), table("steps", s), table("heard", s)):
            m = np.array(M[w["whale"]])
            begin = datetime.strptime(w["file"], "%Y_%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp()
            f = F.setdefault((c, w["file"]), dict(site=c, begin=begin, end=0.0, rate=float(e["clicks_per_second"]), n=0))
            f["end"] = max(f["end"], float(w["last"]) + 60 - begin)
            p = m[m[:, 1] > 0.2]
            if not float(e["unevenness"]) < EVEN or len(p) < 8:
                continue
            f["n"] += 1
            W.append(dict(file=f, site=c, first=float(w["first"]), last=float(w["last"]), y=np.median(np.log(p[:, 1])), sine=np.median(m[:, 2]), missed=float(h["missed"]), uneven=float(e["unevenness"]), course=m))
    return list(F.values()), W


def slope(W, alone=False, reps=0):
    """% for each doubling of the whales within half an hour, as in T-2564, whole days drawn. alone: only whales with nobody at the same time"""
    a, b, y, u = (np.array([w[k] for w in W], float) for k in ("first", "last", "y", "site"))
    n, once = np.zeros(len(W)), np.zeros(len(W))
    for s in np.unique(u):
        k = np.flatnonzero(u == s)
        n[k] = ((a[k] < b[k][:, None] + NEAR) & (b[k] > a[k][:, None] - NEAR)).sum(1) - 1
        once[k] = ((a[k] < b[k][:, None]) & (b[k] > a[k][:, None])).sum(1) - 1
    m = once == 0 if alone else n >= 0
    x, y, u = np.log2(1 + n[m]), y[m], np.unique(u[m], return_inverse=True)[1]
    d = np.unique(a[m] // 86400, return_inverse=True)[1]
    c = np.bincount(u)
    x, y = x - (np.bincount(u, x) / c)[u], y - (np.bincount(u, y) / c)[u]
    k = d.max() + 1
    S = np.array([np.bincount(d, v, k) for v in (np.ones(len(y)), x, y, x * x, x * y)])
    f = lambda s: 100 * np.expm1((s[4] - s[1] * s[2] / s[0]) / (s[3] - s[1] ** 2 / s[0]))
    if not reps:
        return f(S.sum(1))
    return f(S.sum(1)), f(S @ np.random.default_rng(0).multinomial(k, np.ones(k) / k, size=reps).T)


def likeness(W):
    """whales heard at once for 5 minutes at two angles: mean product over mean square, a pair weighs 1 / sqrt(pairs of the one x pairs of the other)"""
    a, b, y, u, s = (np.array([w[k] for w in W], float) for k in ("first", "last", "y", "site", "sine"))
    y = y - (np.bincount(u.astype(int), y) / np.bincount(u.astype(int)))[u.astype(int)]
    i, j = np.triu_indices(len(W), 1)
    k = (u[i] == u[j]) & (np.minimum(b[i], b[j]) - np.maximum(a[i], a[j]) >= 300) & (abs(s[i] - s[j]) >= 0.04)
    i, j = i[k], j[k]
    c = np.bincount(np.r_[i, j], minlength=len(W))
    w = 1 / np.sqrt(c[i] * c[j])
    return (w * y[i] * y[j]).sum() / (w * (y[i] ** 2 + y[j] ** 2) / 2).sum()


def looks(F, W):
    """whales found in a file, their middle length (min) and clicks missed, by whales really found there"""
    out = []
    for lo, hi in CLASSES:
        k = [w for w in W if lo <= w["file"]["n"] <= hi]
        n = sum(lo <= f["n"] <= hi for f in F)
        out.append((len(k) / n, np.median([w["last"] - w["first"] for w in k]) / 60, np.median([w["missed"] for w in k])))
    return np.array(out)


def train(rng, a, b, pace, gap, miss, t0, course):
    """clicks from a to b (s): intervals follow the course of a real whale, with its unevenness, and a share is missing"""
    n = int((b - a) / pace * 1.6) + 5
    g = pace * np.exp(np.interp(np.arange(n) * pace, course[:, 0] - t0, course[:, 1]))
    t = a + rng.uniform(0, pace) + np.cumsum(g * (1 + rng.normal(0, gap, n)))
    return t[(t < b) & (rng.random(n) >= miss)]


def found(t, s, f):
    """tracks.py, then the rules of T-2564 for a whale: 8 minutes or more with an interval, even clicks"""
    out = []
    if len(t) < 100:
        return out
    o = np.argsort(t)
    t, s = t[o], s[o]
    for w in tracks.link(tracks.beams(t, s, f["end"])):
        p = w[w[:, 3] > 0.2]
        if len(p) < 8:
            continue
        m, q = np.median(w[:, 3]), np.median(w[:, 1])
        k = (t >= w[0, 0]) & (t <= w[-1, 0])
        i = np.diff(t[k & (abs(s - q) < tracks.HALF)])
        ok = (i > 0.7 * m) & (i < 1.3 * m)
        j = ok[1:] & ok[:-1]
        if j.sum() < 10 or not np.median(abs(np.diff(i))[j]) / m < EVEN:
            continue
        c, share = t[k][abs(s[k] - np.interp(t[k], w[:, 0], w[:, 1])) < tracks.HALF], []
        for u, r in zip(w[:, 0], w[:, 3]):
            g = np.diff(c[np.searchsorted(c, u - 30):np.searchsorted(c, u + 30)])
            if len(g) > 3 and r > 0:
                one, two = (abs(g / r - 1) < 0.2).sum(), (abs(g / r - 2) < 0.3).sum()
                share.append(two / max(one + two, 1))
        out.append(dict(file=f, site=f["site"], first=f["begin"] + w[0, 0], last=f["begin"] + w[-1, 0], y=np.median(np.log(p[:, 3])), sine=q, missed=np.mean(share)))
    return out


def sea(a, truth=None):
    """every even whale of the arrays again, at its time and angle, with a pace drawn without regard to company"""
    seed, o = a
    rng, who = np.random.default_rng([5, seed]), np.random.default_rng([6, seed])   # clicks; whales, the same ones when the sign is turned
    fade, sign = o.get("fade", FADE), o.get("sign", 1)
    F, W = real()
    if "planted" in o:                                     # on the real number of whales within half an hour, less its mean at the array
        x = np.array([np.log2(sum(v["site"] == w["site"] and v["first"] < w["last"] + NEAR and v["last"] > w["first"] - NEAR for v in W)) for w in W])
        for w, v in zip(W, x):
            w["x"] = v - np.mean([q for q, u in zip(x, W) if u["site"] == w["site"]])
    usual = [np.sort([w["y"] for w in W if w["site"] == c]) for c in range(len(SITES))]
    by = defaultdict(list)
    for w in W:
        by[id(w["file"])].append(w)
    base = {}
    for c in range(len(SITES)):                            # the common pace of the hour, on a grid of a quarter of an hour
        t = np.arange(min(f["begin"] for f in F if f["site"] == c), max(f["begin"] + f["end"] for f in F if f["site"] == c) + 1800, 900)
        r, z, h = np.exp(-0.25 / fade), who.normal(size=len(t)), np.empty(len(t))
        h[0] = z[0]
        for k in range(1, len(t)):
            h[k] = r * h[k - 1] + np.sqrt(1 - r * r) * z[k]
        base[c] = t, h
    out = []
    for f in F:
        T, S, clicks = [], [], 0.0
        c = f["site"]
        for w in by[id(f)]:
            clicks += (w["last"] - w["first"]) / np.exp(w["y"])
            for copy in range(1 + (who.random() < o["extra"] % 1) + int(o["extra"])):
                a, b = w["first"] - f["begin"] - 30, w["last"] - f["begin"] + 30
                turn, move = 0.0, 0.0
                if copy:                                   # a whale that was not found: same habits, other time and angle
                    move = who.uniform(max(-a, -1800), min(f["end"] - b, 1800)) if min(f["end"] - b, 1800) > max(-a, -1800) else 0.0
                    turn = who.uniform(-0.6, 0.6) - w["sine"]
                z = sign * (np.sqrt(o["shared"]) * np.interp(f["begin"] + a + move, *base[c]) + np.sqrt(1 - o["shared"]) * who.normal()) + o["slower"]
                y = np.quantile(usual[c], norm.cdf(z)) + np.log1p(o.get("planted", 0.0) / 100) * w.get("x", 0.0)
                m = w["course"]
                r = np.column_stack([m[:, 0], np.log(np.maximum(m[:, 1], 0.2)) - w["y"]])
                miss = min(0.7, w["missed"] / (1 - w["missed"]) * o["lost"])
                t = train(rng, max(a + move, 0), b + move, np.exp(y), w["uneven"] / 0.954, miss, w["first"], r)
                T.append(t), S.append(np.interp(t - move + f["begin"], m[:, 0], m[:, 2]) + turn + rng.normal(0, o.get("blur", 0.003), len(t)))
                if truth is not None:
                    truth.append(dict(site=c, first=f["begin"] + a + move, last=f["begin"] + b + move, y=y))
        n = rng.poisson(max(0.0, f["rate"] * f["end"] - clicks) * o["stray"])
        T.append(rng.uniform(0, f["end"], n)), S.append(rng.uniform(-0.7, 0.7, n))
        t, s = np.concatenate(T), np.concatenate(S)
        if o.get("silent"):                                # added after the score: every whale of the file is unheard now and then, together
            e = np.cumsum(np.random.default_rng([8, seed, len(out)]).exponential(1, 4000) * np.tile([o["heard"], o["silent"]], 2000))
            k = np.searchsorted(e, t) % 2 == 0
            t, s = t[k], s[k]
        if "thin" in o or "stretch" in o:                  # the test of crowd-pace/thin.py
            k = np.random.default_rng([9, seed, len(out)]).random(len(t)) >= o.get("thin", 0.0)
            t, s = t[k] * (1 + o.get("stretch", 0.0)), s[k]
            t, s = t[t < f["end"]], s[t < f["end"]]
        out += found(t, s, f)
    return F, out


def match(o):
    """extra whales so that as many are found as in the real files, then how the sea looks"""
    F, W = real()
    want, extra = looks(F, W), 0.0
    for k in range(4):
        G, V = sea((k, dict(o, extra=extra)))
        if k < 3:
            extra = max(0.0, (1 + extra) * len(W) / max(len(V), 1) - 1)
    got = looks(G, V)
    return dict(o, extra=round(extra, 3), found=len(V), distance=round(float(np.mean(abs(np.log(got / want)))), 3), likeness=round(float(likeness(V)), 2)), got


def fit():
    F, W = real()
    print(f"real: {len(W)} even whales in {len(F)} files, likeness at once {likeness(W):+.2f}; found a file, length (min), missed, by whales in the file")
    print("   ", " | ".join(f"{lo}-{hi}: {v[0]:.2f} {v[1]:.1f} {v[2]:.3f}" for (lo, hi), v in zip(CLASSES, looks(F, W))))
    with Pool(JOBS) as P:
        R = P.map(match, GRID, chunksize=1)
    R.sort(key=lambda r: r[0]["distance"])
    with open(HERE / "fit.csv", "w", newline="") as f:
        w = csv.DictWriter(f, R[0][0].keys(), lineterminator="\n")
        w.writeheader(), w.writerows(r for r, _ in R)
    for r, g in R:
        print(r)
    print("closest:", " | ".join(f"{v[0]:.2f} {v[1]:.1f} {v[2]:.3f}" for v in R[0][1]))


PAIRS, PLANT = 8, -2.3


def voters():
    """every setting of fit.csv with a distance up to 0.15 and a shared pace of 0.7 or 0.9, with a common pace that fades in 4 and in 48 hours"""
    R = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(HERE / "fit.csv"))]
    return [{**{k: r[k] for k in ("shared", "lost", "stray", "slower", "extra")}, "fade": h} for r in R if r["distance"] <= 0.15 and r["shared"] >= 0.7 for h in (4.0, 48.0)]


def slopes(a):
    V = sea(a)[1]
    return slope(V), slope(V, alone=True), likeness(V)


def score():
    F, W = real()
    A = voters()
    S = [(n, dict(o, sign=g)) for o in A + [dict(A[0], planted=PLANT)] for n in range(PAIRS) for g in (1, -1)]
    with Pool(JOBS) as P:
        V = np.array(P.map(slopes, S, chunksize=1)).reshape(len(A) + 1, PAIRS, 2, 3)
    left = []
    for w, name in enumerate(("ALL WHALES, votes", "whales with nobody else at the same time, no vote")):
        v, D = slope(W, w == 1, REPS)
        print(f"{name}: as counted {v:+.2f}% ({np.percentile(D, 2.5):+.1f} to {np.percentile(D, 97.5):+.1f})")
        for k, o in enumerate(A):
            q = V[k, :, :, w].mean(1)
            m, e = q.mean(), q.std(ddof=1) / np.sqrt(PAIRS)
            a, b = np.percentile(D - np.random.default_rng(1).normal(m, e, REPS), [2.5, 97.5])
            left.append((w, a, b))
            print(f"   {' '.join(f'{x} {y:g}' for x, y in o.items())}, likeness {V[k, :, :, 2].mean():+.2f}: without a link {m:+.2f}% ({e:.2f}); left {v - m:+.1f}% ({a:+.1f} to {b:+.1f})")
        print(f"   {PLANT}% planted in the first sea comes back as {(V[-1, :, :, w] - V[0, :, :, w]).mean():+.2f}%")
    b = np.array([b for w, _, b in left if w == 0])
    print(f"  -> {'STANDS' if (b < 0).all() else 'NOT SHOWN ANY MORE' if (b >= 0).mean() > 0.5 else 'UNDECIDED'}: below 0 in {(b < 0).sum()} of {len(b)} seas")


if __name__ == "__main__":
    {"fit": fit, "score": score}[sys.argv[1]]()
