"""Fresh reviewer's recount of T-2620, written from the text of plan.md. Shares no code with tide.py or check.py. NumPy and SciPy, about three minutes.
    python3 -I review.py GULF.zip BEHAV.csv GPS.csv
Part 1 is the plan's score. Part 2 holds the reviewer's attacks, all chosen after the result was known."""
import csv
import io
import sys
import zipfile
from collections import defaultdict
from datetime import datetime

import numpy as np
from scipy import stats

TIDE = 12.4206012
rng = np.random.default_rng(77)
EPOCH = datetime(1970, 1, 1)
hours = lambda s, f: (datetime.strptime(s, f) - EPOCH).total_seconds() / 3600


def read_gulf(path):
    z = zipfile.ZipFile(path)
    name = [n for n in z.namelist() if n.endswith("-accessory.csv") and "MACOSX" not in n][0]
    col, day = defaultdict(lambda: ([], [])), {}
    f = io.TextIOWrapper(z.open(name))
    head = next(csv.reader([next(f)]))
    a, b, c = head.index("timestamp"), 3, head.index("individual-local-identifier")
    for line in f:
        q = line.rstrip("\n").split(",")
        if not q[b]:
            continue
        d = q[a][:10]
        if d not in day:
            day[d] = hours(d, "%Y-%m-%d") * 3600
        u = col[q[c].strip('"')]
        u[0].append(day[d] + 3600 * int(q[a][11:13]) + 60 * int(q[a][14:16]) + float(q[a][17:]))
        u[1].append(-float(q[b]))
    out = {}
    for k, (t, d) in col.items():
        t, d = np.array(t), np.array(d)
        o = np.lexsort((d, t))
        t, d = t[o], d[o]
        under = np.flatnonzero(d >= 10)
        # a dive ends where a shallow second lies between, or where 60 s are missing
        ends = np.flatnonzero((np.diff(under) > 1) | (np.diff(t[under]) > 60))
        got = []
        for s, e in zip(np.r_[0, ends + 1], np.r_[ends, len(under) - 1]):
            i = under[s:e + 1]
            i = i[d[i] >= 0.7 * d[i].max()]
            if np.median(d[i]) > 250:
                got.append((np.median(t[i]) / 3600, np.median(d[i])))
        out[k] = np.array(got)
    return out


def read_bahamas(path):
    g = defaultdict(set)
    for r in csv.DictReader(open(path)):
        if r["Species"] == "Sperm whale" and r["What"] == "Dive" and r["DepthMin"] not in ("", "NA") and float(r["DepthMin"]) > 250:
            g[r["Ptt"]].add(((hours(r["Start"], "%m/%d/%Y %H:%M") + hours(r["End"], "%m/%d/%Y %H:%M")) / 2, float(r["DepthMin"])))
    return {k: np.array(sorted(v)) for k, v in g.items()}


def cs(t, p):
    return np.column_stack([np.sin(2 * np.pi * t / p), np.cos(2 * np.pi * t / p)])


class Whale:
    """projections prepared once for a target period; the plan's target is the tide"""

    def __init__(self, t, target=TIDE, noon=True):
        self.t, span = t, t[-1] - t[0]
        B = [np.ones((len(t), 1)), cs(t, 24)] + ([cs(t, 12)] if noon else [])
        self.H = np.linalg.pinv(np.hstack(B)), np.hstack(B)
        fs = np.arange(1 / 16, 1 / 9.5, min(0.5 / span, 0.002))
        fs = fs[(abs(fs - 1 / target) > 1 / span) & (abs(fs - 1 / 12) > 1 / span)]
        self.main, self.side = self.plane(target), [self.plane(1 / f) for f in fs]
        self.S = np.hstack(self.side)
        self.metre = (self.left(cs(t, target)) ** 2).sum() / 2

    def left(self, x):
        return x - self.H[1] @ (self.H[0] @ x)

    def plane(self, p):
        return np.linalg.svd(self.left(cs(self.t, p)), full_matrices=False)[0]

    def measure(self, y):
        y = self.left(y)
        return ((self.main.T @ y) ** 2).sum(0), ((self.S.T @ y) ** 2).sum(0) / self.S.shape[1]

    def strength(self, y):
        a, b = self.measure(y)
        return a / b

    def dealt(self, y, n):
        """n columns of made-up residues: 6 h stretches change places, each turned upside down or not"""
        r, out = self.left(y), np.empty((len(y), n))
        for j in range(n):
            lab = ((self.t - self.t[0]) / 6 + rng.random()).astype(int)
            cut = np.split(r, np.flatnonzero(np.diff(lab)) + 1)
            out[:, j] = np.concatenate([cut[i] * (1 if rng.random() < .5 else -1) for i in rng.permutation(len(cut))])
        return out


def swing(W, Y):
    m = [w.measure(y) for w, y in zip(W, Y)]
    T, k, info = sum(a / b for a, b in m), 2 * len(W), sum(w.metre / b for w, (a, b) in zip(W, m))
    lam = np.linspace(0, 400, 400001)
    c = stats.ncx2.cdf(T, k, np.maximum(lam, 1e-9))
    lim = [np.sqrt(lam[np.argmax(c <= q)] / info) for q in (.975, .025)]
    return T, stats.chi2.sf(T, k), np.sqrt(max(0, T - k) / info), *lim


pv = lambda null, x: (1 + (null >= x - 1e-9).sum()) / (1 + len(null))
G, B = read_gulf(sys.argv[1]), read_bahamas(sys.argv[2])
keep = lambda d: {k: v for k, v in sorted(d.items()) if len(v) >= 50 and v[-1, 0] - v[0, 0] >= 120}
g, b = keep(G), keep(B)
D = {**g, **b}
W, Y = {k: Whale(v[:, 0]) for k, v in D.items()}, {k: v[:, 1] for k, v in D.items()}
N = 5000
null = {k: W[k].strength(W[k].dealt(Y[k], N)) for k in D}
x = {k: float(W[k].strength(Y[k])) for k in D}
print("PART 1. THE PLAN'S SCORE")
print(f"records {len(G)} Gulf, {len(B)} Bahamas; used {len(g)} and {len(b)}; dives {sum(map(len, g.values()))} and {sum(map(len, b.values()))}")
M, X = np.array([null[k] for k in D]), np.array(list(x.values()))
T, p, a, lo, hi = swing(list(W.values()), list(Y.values()))
print(f"all: strength {T:.2f}, swing {a:.0f} m ({lo:.0f} to {hi:.0f}), p by dealt stretches {pv(M.sum(0), X.sum()):.4f} (by chi square {p:.4f}); without the strongest {pv(M.sum(0) - M.max(0), X.sum() - X.max()):.4f}")
reach = max(1 / (v[-1, 0] - v[0, 0]) for v in D.values())
f = np.arange(1 / 16, 1 / 9.5, .0005)
f = f[(abs(f - 1 / TIDE) > reach) & (abs(f - 1 / 12) > reach)]
unit = {k: W[k].measure(Y[k])[1] for k in D}
v = [sum(((W[k].plane(1 / q).T @ W[k].left(Y[k])) ** 2).sum() / unit[k] for k in D) for q in f]
print(f"other periods as strong: {sum(q >= T for q in v)} of {len(f)}, strongest {max(v):.1f}")
s = 0
for k in D:
    w = Whale(W[k].t, noon=False)
    s += sum(sign * ((w.plane(q).T @ w.left(Y[k])) ** 2).sum() for sign, q in ((1, TIDE), (-1, 12.0))) / unit[k]
print(f"stronger than at 12.0 h by {s:+.1f}")

print("\nPART 2. ATTACKS, AFTER THE RESULT")
print("a. p by the plan's own chance model (dealt stretches) beside the chi-square p that the page prints")
for name, ks in (("Gulf, 5 whales", list(g)), ("Bahamas, 3 whales", list(b))):
    q = swing([W[k] for k in ks], [Y[k] for k in ks])
    print(f"   {name}: swing {q[2]:.0f} m ({q[3]:.0f} to {q[4]:.0f}), chi square {q[1]:.5f}, dealt {pv(sum(null[k] for k in ks), sum(x[k] for k in ks)):.4f}")
for k in D:
    q = swing([W[k]], [Y[k]])
    print(f"   {k}: strength {x[k]:.2f}, swing {q[2]:.0f} m ({q[3]:.0f} to {q[4]:.0f}), chi square {q[1]:.4f}, dealt {pv(null[k], x[k]):.4f}")

print("b. The same test aimed at other periods of the real records, 9.6 to 15.8 h, each at least one record length (5.1 days) from 12.42 and 12.0 h, then every period")
def aim(ks, per, n=400):
    X, M = [], []
    for k in ks:
        w = Whale(W[k].t, per)
        X.append(float(w.strength(Y[k])))
        M.append(w.strength(w.dealt(Y[k], n)))
    X, M = np.array(X), np.array(M)
    return pv(M.sum(0), X.sum()), pv(M.sum(0) - M.max(0), X.sum() - X.max())
far = 1 / np.arange(1 / 15.8, 1 / 9.6, .002)
for name, ks in (("all", list(D)), ("Gulf", list(g))):
    res = [(q, *aim(ks, q)) for q in far if abs(1 / q - 1 / 12) > .0022]
    ok = [r for r in res if abs(1 / r[0] - 1 / TIDE) > reach]
    print(f"   {name}, far: {sum(r[1] <= .05 for r in ok)} of {len(ok)} reach p .05, {sum(r[1] <= .05 and r[2] <= .1 for r in ok)} also without the strongest")
    print("      " + ", ".join(f"{r[0]:.2f} h {r[1]:.3f}/{r[2]:.3f}" for r in res))
    print("      named after the author's scan: " + ", ".join("%.2f h %.3f/%.3f" % (q, *aim(ks, q, 1000)) for q in (11.61, 11.80, TIDE, 13.0)))

print("c. Were the Gulf whales of spring 2007 separate cases? Distance between whales at fixes within 30 minutes, likeness of what is left of the depth at dives within 30 minutes")
P = defaultdict(list)
for r in csv.DictReader(open(sys.argv[3])):
    if r["location-lat"] and r["visible"] == "true":
        P[r["individual-local-identifier"]].append((hours(r["timestamp"][:19], "%Y-%m-%d %H:%M:%S"), float(r["location-lat"]), float(r["location-long"])))
P = {k: np.array(sorted(v)) for k, v in P.items()}
def km(u, v):
    c = np.cos(np.radians((u[1] + v[1]) / 2))
    return 111.2 * np.hypot(u[1] - v[1], c * (u[2] - v[2]))
ks = ["4405883", "4405910", "4405963"]
for i, k in enumerate(ks):
    for m in ks[i + 1:]:
        lo, hi = max(D[k][0, 0], D[m][0, 0]), min(D[k][-1, 0], D[m][-1, 0])
        d = [km(u, P[m][j]) for u in P[k] if lo <= u[0] <= hi for j in [abs(P[m][:, 0] - u[0]).argmin()] if abs(P[m][j, 0] - u[0]) <= .5]
        rk, rm = W[k].left(Y[k]), W[m].left(Y[m])
        z = [(rk[i2], rm[j]) for i2, t in enumerate(W[k].t) for j in [abs(W[m].t - t).argmin()] if abs(W[m].t[j] - t) <= .5]
        z = np.array(z)
        print(f"   {k} and {m}: {(hi - lo) / 24:.1f} common days, {len(d)} fixes, median {np.median(d):.1f} km, within 5 km {np.mean(np.array(d) < 5):.0%}, within 20 km {np.mean(np.array(d) < 20):.0%}; depths {len(z)} dive pairs, r {np.corrcoef(z.T)[0, 1]:+.2f}")

print("d. The two strong whales without the days they share")
k, m = "4405883", "4405963"
lo, hi = D[k][0, 0], D[m][-1, 0]
for name, q, sel in ((k, k, D[k][:, 0] > hi), (m, m, D[m][:, 0] < lo)):
    v = D[q][sel]
    w = Whale(v[:, 0])
    r = swing([w], [v[:, 1]])
    print(f"   {name}: {(v[-1, 0] - v[0, 0]) / 24:.1f} days, {len(v)} dives, swing {r[2]:.0f} m ({r[3]:.0f} to {r[4]:.0f}), dealt p {pv(w.strength(w.dealt(v[:, 1], 2000)), float(w.strength(v[:, 1]))):.3f}")

print("e. Share of the depth explained: at the tide, and the mean of other periods (what noise alone explains)")
for k in g:
    a, u = W[k].measure(Y[k])
    tot = ((Y[k] - Y[k].mean()) ** 2).sum()
    day = 1 - (Whale(W[k].t, noon=False).left(Y[k]) ** 2).sum() / tot
    print(f"   {k}: {a / tot:.1%}, noise {2 * u / tot:.1%}, all rhythms of 24 h together {day:.1%}")

print("f. Whale 4810843 before and after it moved north past 28.7 degrees, where its authors saw it follow the sea floor (Irvine and others 2017)")
k = "4810843"
north = P[k][P[k][:, 1] > 28.7][0, 0]
for name, sel in (("before", D[k][:, 0] < north), ("after", D[k][:, 0] >= north)):
    v = D[k][sel]
    w = Whale(v[:, 0])
    r = swing([w], [v[:, 1]])
    print(f"   {name}: {(v[-1, 0] - v[0, 0]) / 24:.1f} days, {len(v)} dives, middle depth {np.median(v[:, 1]):.0f} m, swing {r[2]:.0f} m ({r[3]:.0f} to {r[4]:.0f}), dealt p {pv(w.strength(w.dealt(v[:, 1], 2000)), float(w.strength(v[:, 1]))):.3f}")

need = 1 / (1 / 12 - 1 / TIDE) / 24
print(f"g. Telling 12.42 from 12.0 h. The usual rule asks for {need:.1f} days of record. Days, and the share of a 12.42 h wave that is left once 24 and 12 h are taken out")
for k in D:
    print(f"   {k}: {(D[k][-1, 0] - D[k][0, 0]) / 24:.1f} days, {W[k].metre / (len(Y[k]) / 2):.0%}")

print("h. The plan's artefact at more sizes: no tide, a half-day habit by the sun whose moment is drawn anew every few days, 400 sets each, judged by the plan's four rules (my code)")
Q1 = {k: Whale(W[k].t, noon=False) for k in D}
flat = {k: {q: Q1[k].plane(q) for q in (TIDE, 12.0, 1 / (2 / 12 - 1 / TIDE))} for k in D}
other = {k: [W[k].plane(1 / q) for q in f] for k in D}
mirror = 1 / (2 / 12 - 1 / TIDE)
lone, rest = np.sort(M.sum(0)), np.sort(M.sum(0) - M.max(0))
above = lambda n, v: (1 + len(n) - np.searchsorted(n, v - 1e-9)) / (1 + len(n))
def judge(y):
    m = {k: W[k].measure(y[k]) for k in D}
    s = np.array([m[k][0] / m[k][1] for k in D])
    e = lambda k, q: ((flat[k][q].T @ Q1[k].left(y[k])) ** 2).sum() / m[k][1]
    near = sum(e(k, TIDE) for k in g) / sum(e(k, mirror) for k in g)
    if above(lone, s.sum()) > .05 or above(rest, s.sum() - s.max()) > .10 or sum(e(k, TIDE) - e(k, 12.0) for k in D) <= 0:
        return False, near
    c = {k: W[k].left(y[k]) for k in D}
    v = sum(np.array([((b.T @ c[k]) ** 2).sum() for b in other[k]]) / m[k][1] for k in D)
    return np.mean(v >= s.sum()) <= .10, near
real = judge(Y)
print(f"   the real whales: held {real[0]}, Gulf strength at 12.42 h over the mirror period 11.61 h: {real[1]:.1f}")
for size, every in ((0, 3), (30, 3), (60, 2), (60, 3), (60, 4), (60, 5), (60, 7), (90, 3), (90, 5)):
    h = []
    for _ in range(400):
        y = {}
        for k in D:
            t = W[k].t
            turn = rng.uniform(0, 2 * np.pi, 40)[((t - t[0]) / 24 / every).astype(int)]
            y[k] = W[k].dealt(Y[k], 1)[:, 0] + Y[k] - W[k].left(Y[k]) + size * np.cos(2 * np.pi * t / 12 + turn)
        h.append(judge(y))
    h = np.array(h, float)
    print(f"   {size} m, new moment every {every} days: HELD {h[:, 0].mean():.0%}; HELD and at least as far above the mirror as the real whales {np.mean((h[:, 0] > 0) & (h[:, 1] >= real[1])):.0%}")
