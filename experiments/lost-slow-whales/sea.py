"""Made-up seas in which company has nothing to do with the pace: what slope does the counting make by itself? See plan.md.

    python3 sea.py whales FOLDER     clicks of single whales from read.py -> whales.csv.gz, levels and evenness only
    python3 sea.py fit               yield and likeness of made-up and real trains, by crowd. No pace is set against company
    python3 sea.py score             the slope of #2852 less that of the made-up seas"""
import csv
import glob
import gzip
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
DEEP = HERE.parent / "deep-gulf"
sys.path.insert(0, str(DEEP))
import rock  # noqa: E402

REPEATS = "dep04_s9", "20200402"
NEAR, REPS, FADE, JOBS = (0.5, 3.1), 4000, 4.0, 12                  # the last: programs at once
SEA = dict(stray=0.3, lost=0.1, spell=15, shared=0.5, planted=0.0, slower=0.0)   # share of clicks from no whale, clicks missed, mean length of audible spells and of the gaps between (s, 0: always heard), likeness of the hour, % for each doubling, whales slower than the trains found (in normal scores)


def real():
    """recordings and even trains of the table, as in #2852"""
    known = {(r["place"], r["day"]) for r in csv.DictReader(open(DEEP / "known-days.csv"))}
    R = [r for r in csv.DictReader(gzip.open(DEEP / "trains.csv.gz", "rt")) if r["recorder"][:5] in ("dep02", "dep03", "dep04") and not (r["recorder"] == REPEATS[0] and r["file"] >= REPEATS[1])]
    names, first, f = np.unique([r["recorder"] + "|" + r["file"] for r in R], return_index=True, return_inverse=True)
    F = dict(hour=np.array([float(R[i]["hour"]) for i in first]), clicks=np.array([int(R[i]["all_clicks"]) for i in first]))
    F["name"] = names
    F["rec"] = np.unique([n.split("|")[0] for n in names], return_inverse=True)[1]
    F["near"] = np.array([(n.split("|")[0].split("_")[1], str(int(h // 24))) in known for n, h in zip(names, F["hour"])])
    T = np.array([[float(r[k]) for k in ("start", "end", "clicks", "pace", "jitter", "meanwhile")] for r in R])
    return F, f, T


def company(F, f, T):
    """even trains in other recordings of the deployment that begin 0.5 to 3.1 h away, for every recording"""
    n = np.bincount(f[T[:, 4] < 0.045], minlength=len(F["hour"]))
    out = np.zeros(len(n))
    for u in np.unique(F["rec"]):
        k = np.flatnonzero(F["rec"] == u)
        d = abs(F["hour"][k][:, None] - F["hour"][k])
        out[k] = ((d >= NEAR[0]) & (d <= NEAR[1])) @ n[k]
    return out


def slope(F, f, T, least=0.0, clean=0.0, reps=0):
    """% for each doubling, as in #2852. least: length of a train (s) here and in the company; clean: share of the clicks"""
    long = T[:, 1] - T[:, 0] >= least
    x = np.log2(1 + company(F, f[long], T[long]))
    m = long & (T[:, 4] < 0.045) & (T[:, 3] < 1.2) & ~F["near"][f] & (T[:, 2] >= clean * np.maximum(T[:, 5], T[:, 2]))
    f, y = f[m], np.log(T[m, 3])
    x, u, w = x[f], F["rec"][f], 1 / np.bincount(f)[f]
    s = np.maximum(np.bincount(u, w), 1e-9)
    x, y = (v - (np.bincount(u, w * v) / s)[u] for v in (x, y))
    k = np.unique(F["hour"] // 168, return_inverse=True)[1]
    n, k = k.max() + 1, k[f]
    a, b = np.bincount(k, w * x * y, n), np.bincount(k, w * x * x, n)
    v = 100 * np.expm1(a.sum() / b.sum())
    if not reps:
        return v
    D = np.random.default_rng(0).multinomial(n, np.ones(n) / n, size=reps)
    return v, 100 * np.expm1((D @ a) / (D @ b))


def finder(t, a):
    """the trains of scan.py from click times and levels"""
    used, out = np.zeros(len(t), np.bool_), []
    if len(t) < 14 or len(t) > 3000:
        return out
    for _ in range(6):
        c, _ = rock.chain(t, a, used)
        if len(c) < 14:
            break
        used[c] = True
        if len(c) >= 25:
            g = np.diff(t[c])
            m = np.median(g)
            o = g[g < 1.5 * m]
            out.append((t[c[0]], t[c[-1]], len(c), m, np.median(abs(np.diff(np.log(o)))) if len(o) > 3 else 9, ((t >= t[c[0]]) & (t <= t[c[-1]])).sum()))
    return out


def heard(t, a):
    """clicks at least 14 dB over the background, and of two within 30 ms the louder one"""
    k = a >= 14
    o = np.argsort(t[k])
    t, a = t[k][o], a[k][o]
    keep = np.ones(len(t), bool)
    for i in np.argsort(-a):
        if keep[i]:
            j = i - 1
            while j >= 0 and t[i] - t[j] < 0.03:
                keep[j] = False
                j -= 1
            j = i + 1
            while j < len(t) and t[j] - t[i] < 0.03:
                keep[j] = False
                j += 1
    return t[keep], a[keep]


def whales(folder):
    """steps of level and of interval from click to click of nearly lone trains, and the levels of clicks in no train"""
    L, G, N, S = [], [], [], []
    for p in sorted(glob.glob(f"{folder}/*.npz")):
        q = np.load(p)
        t, a, used = q["t"], q["a"], np.zeros(len(q["t"]), np.bool_)
        for _ in range(6):
            c, _ = rock.chain(t, a, used)
            if len(c) < 14:
                break
            used[c] = True
            g = np.log(np.diff(t[c]) / np.median(np.diff(t[c])))
            o = g[abs(g) < 0.4]
            if len(c) >= 25 and len(o) > 20 and np.median(abs(np.diff(o))) < 0.045 and len(c) >= 0.5 * ((t >= t[c[0]]) & (t <= t[c[-1]])).sum():
                n = min(len(o), len(c))
                L.append(a[c][:n]), G.append(o[:n] - o[:n].mean()), N.append(n)
        S.append(a[~used])
    with gzip.GzipFile(HERE / "whales.csv.gz", "wb", mtime=0) as z:       # train 0 to 25, or -1 for clicks in no train
        z.write(b"train,level,step\n")
        z.write("".join(f"{k},{np.float16(l)},{np.float16(g)}\n" for k, (x, y) in enumerate(zip(L, G)) for l, g in zip(x, y)).encode())
        z.write("".join(f"-1,{np.float16(l)},\n" for l in np.concatenate(S)).encode())
    print(f"{len(N)} nearly lone trains with {sum(N)} clicks, {sum(map(len, S))} clicks in no train, from {len(S)} recordings")


def sea(a, truth=None):
    """one made-up sea on the real recordings. truth, if given, takes recording and pace of every whale put in"""
    seed, o = a
    o = dict(SEA, **o)
    rng = np.random.default_rng([7, seed])
    F, f, T = real()
    W = [r for r in csv.DictReader(gzip.open(HERE / "whales.csv.gz", "rt"))]
    k = np.array([int(r["train"]) for r in W])
    a = np.array([float(r["level"]) for r in W])
    at = np.r_[0, np.cumsum(np.bincount(k[k >= 0]))]
    level, step, stray = a[k >= 0], np.array([float(r["step"]) for r in W if r["step"]]), a[k < 0]
    even = T[:, 4] < 0.045
    usual = [np.sort(T[even & (F["rec"][f] == u), 3]) for u in range(F["rec"].max() + 1)]
    per = 110 / np.mean(T[even, 3]) * (1 - o["lost"]) / (2 if o["spell"] else 1)        # clicks of one whale in a recording of 110 s
    whale = np.maximum(1, np.round(F["clicks"] * (1 - o["stray"]) / per)).astype(int)
    x = np.log2(1 + company(F, f, T))
    x -= np.bincount(F["rec"], x)[F["rec"]] / np.bincount(F["rec"])[F["rec"]]
    hour, h, last = np.empty(len(x)), 0.0, (None, 0.0)
    for i in np.lexsort((F["hour"], F["rec"])):
        r = np.exp(-(F["hour"][i] - last[1]) / FADE) if last[0] == F["rec"][i] else 0.0
        h = r * h + np.sqrt(1 - r * r) * rng.normal()
        hour[i], last = h, (F["rec"][i], F["hour"][i])
    out = []
    for i in range(len(x)):
        n = rng.poisson(F["clicks"][i] * o["stray"])
        t, l = [rng.uniform(0, 110, n)], [rng.choice(stray, n)]
        for _ in range(whale[i]):
            z = np.sqrt(o["shared"]) * hour[i] + np.sqrt(1 - o["shared"]) * rng.normal() + o["slower"]
            p = np.quantile(usual[F["rec"][i]], norm.cdf(z)) * (1 + o["planted"] / 100) ** x[i]
            if truth is not None:
                truth.append((i, p))
            k = rng.integers(len(at) - 1)
            m = int(110 / p * 1.3) + 2
            q = np.arange(m) + rng.integers(at[k + 1] - at[k])
            q = at[k] + abs((q % (2 * (at[k + 1] - at[k]) - 2)) - (at[k + 1] - at[k] - 1))   # to and fro along the lone train
            c = rng.uniform(0, p) + np.cumsum(p * np.exp(step[q]))
            use = (c < 110) & (rng.random(m) >= o["lost"])
            if o["spell"]:                                   # spells and gaps of random length, begun at random
                edge = np.cumsum(rng.exponential(o["spell"], 60))
                use &= (np.searchsorted(edge, c) + rng.integers(2)) % 2 == 0
            t.append(c[use]), l.append(level[q][use])
        out += [(i, *r) for r in finder(*heard(np.concatenate(t), np.concatenate(l)))]
    out = np.array(out)
    return F, out[:, 0].astype(int), out[:, 1:]


def likeness(F, f, T):
    """likeness of recordings 0.5 to 3.1 h apart: product of their mean log paces over the mean square of single trains"""
    m = (T[:, 4] < 0.045) & (T[:, 3] < 1.2) & ~F["near"][f]
    f, y = f[m], np.log(T[m, 3])
    y = y - (np.bincount(F["rec"][f], y) / np.bincount(F["rec"][f]))[F["rec"][f]]
    v, n = np.bincount(f, y, len(F["hour"])), np.bincount(f, minlength=len(F["hour"]))
    a = b = 0.0
    for u in np.unique(F["rec"]):
        k = np.flatnonzero((F["rec"] == u) & (n > 0))
        d = F["hour"][k][:, None] - F["hour"][k]
        d = (d >= NEAR[0]) & (d <= NEAR[1])
        a, b = a + v[k] @ d @ v[k], b + n[k] @ d @ n[k]
    return a / b / np.mean(y ** 2)


BANDS = (50, 200), (200, 400), (400, 800), (800, 3001)


def yields(F, f, T):
    """even trains a recording, and their middle number of clicks, share of the clicks, length and pace, by clicks in the recording"""
    e, out = T[:, 4] < 0.045, []
    for lo, hi in BANDS:
        k = (F["clicks"] >= lo) & (F["clicks"] < hi)
        m = e & k[f]
        out.append((m.sum() / k.sum(), np.median(T[m, 2]), np.median(T[m, 2] / np.maximum(T[m, 5], T[m, 2])), np.median(T[m, 1] - T[m, 0]), np.median(T[m, 3])))
    return np.array(out)


def describe(name, F, f, T):
    y = yields(F, f, T)
    print(f"{name}: likeness hours apart {likeness(F, f, T):+.2f}; even trains a recording, clicks, share of the clicks, length (s)")
    for (lo, hi), v in zip(BANDS, y):
        print(f"   {lo:3d} to {hi - 1:4d} clicks: {v[0]:.2f}  {v[1]:3.0f}  {v[2]:.2f}  {v[3]:3.0f}", flush=True)


def fit():
    """which seas give trains like the real ones? No slope and no pace by crowd is shown"""
    R = real()
    describe("real", *R)
    want, L = yields(*R)[:, :4], likeness(*R)
    S = [dict(stray=a, lost=b, spell=c) for a in (0.2, 0.4, 0.6) for b in (0.0, 0.1, 0.2) for c in (30, 15, 8)] + [dict(shared=x) for x in (0.35, 0.7)]
    with Pool(JOBS) as P:
        out = P.map(sea, [(0, o) for o in S], chunksize=1)
    far = [np.mean(abs(np.log(yields(*r)[:, :4] / want))) for r in out]
    print("closest seas: mean distance of the 16 numbers, as a logarithm")
    for k in np.argsort(far):
        print(f"   {far[k]:.3f}  {S[k]}  likeness {likeness(*out[k]):+.2f}")
    for k in np.argsort(far)[:2]:
        describe(str(S[k]), *out[k])


SEAS = [dict(stray=a, lost=b, spell=c) for a, b, c in ((0.4, 0.1, 8), (0.2, 0.1, 8), (0.2, 0.2, 8), (0.4, 0.1, 15), (0.2, 0.2, 15))]   # the five closest of the 27 in fit.txt, closest first
WORLDS, PLANT = 24, -1.4
WAYS = ("A  all trains", {}), ("L  trains of 30 s or more, also as company", dict(least=30.0)), ("B  60% or more of the clicks", dict(clean=0.6))


def slopes(a):
    r = sea(a)
    return [slope(*r, **o) for _, o in WAYS]


def score():
    R = real()
    S = [(n, o) for o in SEAS for n in range(WORLDS)] + [(100 + n, dict(SEAS[0], planted=PLANT)) for n in range(WORLDS)]
    with Pool(JOBS) as P:
        V = np.array(P.map(slopes, S, chunksize=1)).reshape(len(SEAS) + 1, WORLDS, len(WAYS))
    ends = []
    for w, (name, o) in enumerate(WAYS):
        v, D = slope(*R, **o, reps=REPS)
        lo, hi = np.percentile(D, [2.5, 97.5])
        print(f"{name}: as counted {v:+.1f}% ({lo:+.1f} to {hi:+.1f})")
        for k, q in enumerate(SEAS):
            m, e = V[k, :, w].mean(), V[k, :, w].std(ddof=1)
            d = D - np.random.default_rng(1).normal(m, e / np.sqrt(WORLDS), REPS)
            a, b = np.percentile(d, [2.5, 97.5])
            ends.append((w, a, b))
            print(f"   {q}: no link in the sea gives {m:+.2f}% (one sea to the next {e:.2f}); left {v - m:+.1f}% ({a:+.1f} to {b:+.1f})")
        print(f"   {PLANT}% planted in the first sea comes back as {V[-1, :, w].mean() - V[0, :, w].mean():+.2f}%")
    E = [(a, b) for w, a, b in ends if w == 0]
    print("  ->", "STANDS" if all(b < 0 for _, b in E) else "NOT SHOWN ANY MORE" if E[0][1] >= 0 else "DEPENDS ON THE SEA")


if __name__ == "__main__":
    {"whales": lambda: whales(sys.argv[2]), "fit": fit, "score": score}[sys.argv[1]]()
