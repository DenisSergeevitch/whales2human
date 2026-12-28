#!/usr/bin/env python3
"""Checks around score.py. Dates left out in turn were planned; the rest was chosen after the score.
  python after.py --s19a table.csv --s04 folder --s62r folder"""
import argparse, collections, csv, pathlib, re, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score as s

p = argparse.ArgumentParser()
for a in ("s19a", "s04", "s62r"):
    p.add_argument("--" + a, type=pathlib.Path, required=True)
a = p.parse_args()
rng = np.random.default_rng(20261227)
dom = s.s19a(a.s19a); cen = s.centres(dom); s.slips(dom)
new = s.sheets(a.s04, "S04", cen) + s.sheets(a.s62r, "S62R", cen); s.slips(new)
W = s.motion_pairs(dom)
zw, zo = np.array([w[0]["z"] for w in W]), np.array([w[1]["z"] for w in W])
M = np.array([w[2:] for w in W])
days = np.array([re.sub(r"[a-z]$", "", w[0]["tag"]) for w in W])
recs = np.array([w[0]["tag"] + w[0]["rec"] for w in W])
one = np.ones((len(zw), 1)); w1 = np.ones(len(zw))


def k(y, x, *extra, keep=slice(None)):
    return s.slope(y[keep], x[keep][:, None], np.c_[(one, *extra)][keep], w1[keep])


def ci(f, names, draws=2000):
    u = np.unique(names); at = [np.flatnonzero(names == n) for n in u]
    return "(%+.3f to %+.3f)" % tuple(np.quantile([f(np.concatenate([at[i] for i in rng.integers(len(u), size=len(u))])) for _ in range(draws)], [.025, .975]))


print("planned: each date left out, k0 and k1")
for d in sorted(set(days)):
    q = days != d
    print(f"  without {d} ({(~q).sum()} pairs): {k(zw, zo, keep=q):+.3f} {k(zw, zo, M, keep=q):+.3f}")
print("each date counted once:", *["%+.3f" % s.slope(zw, zo[:, None], b, 1 / np.array([(days == d).sum() for d in days])) for b in (one, np.c_[one, M])])

full = {int(r["row"]): r for r in csv.DictReader(open(s.MOTION))}
num = lambda c: np.array([float(full[w[0]["row"]][c] or 0) for w in W])
v, d = M.T
rich = np.c_[v, d, v ** 2, d ** 2, v * d, v > .3, v < -.3, num("pitch_deg") / 90, num("roll_abs_deg") / 90, num("accel_norm_sd")]
print(f"ten motion terms: k {k(zw, zo, rich):+.3f}")
lab = lambda n: (n[:, None] == np.unique(n)).astype(float)[:, 1:]
print(f"date averages removed: k {k(zw, zo, lab(days)):+.3f}, with motion {k(zw, zo, lab(days), M):+.3f}")
print(f"recording averages removed ({len(set(recs))}): k {k(zw, zo, lab(recs)):+.3f} {ci(lambda i: s.slope(zw[i], zo[i][:, None], np.c_[one, lab(recs)][i], w1[i]), days)}, with motion {k(zw, zo, lab(recs), M):+.3f}")
Q, _ = s.pairs(dom)
alts = {(id(x), id(y)): al for x, y, al in Q}
nb = []
for _ in range(20):
    x = []
    for w, o, *_ in W:
        al = alts.get((id(o), id(w)))
        x.append(al[rng.integers(len(al))]["z"] if al else np.nan)
    x = np.array(x); q = ~np.isnan(x); nb.append(k(zw, np.nan_to_num(x), keep=q))
print(f"wearer started second ({q.sum()}): true partner {k(zw, zo, keep=q):+.3f}, a neighbour within 60 s {np.mean(nb):+.3f}")
drift = dict(zip(("vertical", "log depth"), s.np.linalg.lstsq(np.c_[one, M], zw, rcond=None)[0][1:]))
print("the wearer's tempo on its motion (log units):", {a: round(float(b), 3) for a, b in drift.items()})

for name, codas in (("new days", new), ("S19A", dom)):
    P, _ = s.pairs(codas)
    un = np.array([b["tag"] for _, b, _ in P])
    y, x = np.array([b["r"][0] for _, b, _ in P]), np.array([a["r"][0] for a, _, _ in P])
    ps = np.array([b["t"][0] < a["t"][1] for a, b, _ in P])
    o = np.ones((len(y), 1)); f = lambda i: s.slope(y[i], x[i][:, None], o[i], np.ones(len(i)))
    al = np.mean([f2 for f2 in (s.slope(y, np.array([q[2][rng.integers(len(q[2]))]["r"][0] for q in P])[:, None], o, np.ones(len(y))) for _ in range(20))])
    print(f"{name}, first gap: {len(y)} pairs, slope {f(np.arange(len(y))):+.3f} {ci(f, un)}, a neighbour {al:+.3f}; "
          f"B began before A's first gap was over: {ps.sum()} pairs, {f(np.flatnonzero(ps)):+.3f}")
    J, K, yy, base, units = s.table(P)
    g = lambda i: s.slope(yy[i], base[i][:, :1], base[i][:, 1:], np.ones(len(i)))
    print(f"  positive control, B's own earlier gaps on its later ones: {g(np.arange(len(yy))):+.3f} {ci(g, units)}")

# Few units: Hesterberg's expanded percentile band (T-2775), and a jackknife t band
T = {10: 2.262, 11: 2.228}


def norm_cdf(x):
    from math import erf
    return .5 * (1 + erf(x / 2 ** .5))


def bands(f, names, draws=4000):
    u = np.unique(names); at = {n: np.flatnonzero(names == n) for n in u}; n = len(u)
    lo = norm_cdf(-(n / (n - 1)) ** .5 * T[n])
    bs = [f(np.concatenate([at[m] for m in rng.choice(u, n)])) for _ in range(draws)]
    e = f(np.arange(len(names))); jk = np.array([f(np.flatnonzero(names != m)) for m in u])
    se = ((n - 1) / n * ((jk - jk.mean()) ** 2).sum()) ** .5
    q = np.quantile(bs, [lo, 1 - lo])
    return f"{e:+.3f}, expanded ({q[0]:+.3f} to {q[1]:+.3f}), jackknife ({e - T[n] * se:+.3f} to {e + T[n] * se:+.3f})"


print("fairer bands for few units")
sl = lambda i, b: s.slope(zw[i], zo[i][:, None], b[i], w1[i])
mm = np.c_[one, M]
print("  B, k0:", bands(lambda i: sl(i, one), days))
print("  B, k1 - k0/2:", bands(lambda i: sl(i, mm) - .5 * sl(i, one), days))
print("  B, share of k0 left with motion:", bands(lambda i: sl(i, mm) / sl(i, one), days))
rr = np.c_[one, rich]
print("  B, ten motion terms, k - k0/2:", bands(lambda i: sl(i, rr) - .5 * sl(i, one), days))
P, _ = s.pairs(new)
J, K, yy, base, units = s.table(P)
x = s.cue([q[0] for q in P], J, K)
al = [s.cue([q[2][rng.integers(len(q[2]))] for q in P], J, K) for _ in range(20)]
o = np.ones(len(yy))
print("  A, excess:", bands(lambda i: s.slope(yy[i], x[i], base[i], o[i]) - np.mean([s.slope(yy[i], c[i], base[i], o[i]) for c in al]), units, 2000))
un = np.array([b["tag"] for _, b, _ in P])
P = [p for p, n in zip(P, un) if (un == n).sum() > 0]
y1, x1 = np.array([b["r"][0] for _, b, _ in P]), np.array([a["r"][0] for a, _, _ in P])
T[len(np.unique(un))] = 2.160
print(f"  first gap on the new days ({len(np.unique(un))} units):", bands(lambda i: s.slope(y1[i], x1[i][:, None], np.ones((len(i), 1)), np.ones(len(i))), un))
