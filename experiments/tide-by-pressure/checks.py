"""Attacks on the score of tide.py, all chosen after it. python3 -I checks.py GULF.zip BEHAV.csv [GPS.csv]    (NumPy, SciPy, two minutes)"""
import csv
import datetime as dt
import importlib.util
import pathlib
import sys

import numpy as np
from scipy.stats import rankdata

spec = importlib.util.spec_from_file_location("tide", pathlib.Path(__file__).with_name("tide.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
rng = np.random.default_rng(5)
G = {k: v for k, v in sorted(T.gulf(sys.argv[1]).items()) if len(v) >= 50 and v[-1, 0] - v[0, 0] >= 120}
B = {k: v for k, v in sorted(T.bahamas(sys.argv[2]).items()) if len(v) >= 50 and v[-1, 0] - v[0, 0] >= 120}
W = {**G, **B}
R, Y = {k: T.Record(v[:, 0]) for k, v in W.items()}, {k: v[:, 1] for k, v in W.items()}


def p_of(r, y, make, n=500):
    t = T.pool(r, y)[0]
    return (1 + sum(T.pool(r, make())[0] >= t for _ in range(n))) / (1 + n)


def at(period, keys, only_day=True):
    """strength of whales together at one period, the usual unrest at the control periods as the yardstick"""
    v = 0
    for k in keys:
        r, y = R[k], Y[k]
        Q = np.linalg.qr(np.c_[np.ones(len(y)), T.wave(r.t, 24.0)])[0] if only_day else r.Q
        u = lambda x: x - Q @ (Q.T @ x)
        v += ((np.linalg.qr(u(T.wave(r.t, period)))[0].T @ u(y)) ** 2).sum() / r.look(y)[1]
    return v


g, a = list(G), list(W)
print("1. Which clock? Strength together with only the daily rhythm taken out, chance gives about 2 per whale")
near = [9.7, 10.5, 11.2, 11.4, 1 / (2 / 12 - 1 / T.M2), 11.8, 12.0, 12.2, 12.3, T.M2, 12.5, 12.6583, 12.8, 13.0, 13.5, 14.5]
for name, ks in (("Gulf", g), ("all", a)):
    print(f"   {name}: " + ", ".join(f"{p:.2f} h {at(p, ks):.0f}" for p in near))
grid = 1 / np.arange(1 / 14.5, 1 / 10.5, 0.0001)
for name, ks in [("Gulf", g)] + [(k, [k]) for k in g]:
    v = np.array([at(p, ks) for p in grid])
    print(f"   strongest from 10.5 to 14.5 h, {name}: {grid[v.argmax()]:.2f} h ({v.max():.0f}), at 12.42 h {at(T.M2, ks):.0f}, at 12.0 h {at(12.0, ks):.0f}, at the mirror 11.61 h {at(near[4], ks):.0f}")

print("   The other periods of the score lie outside 10.9 to 13.8 h for the whales together. A stricter yardstick: 60 periods from 10.5 to 14.5 h that each record can tell from 12.42 and 12.0 h")
near = 1 / np.linspace(1 / 14.5, 1 / 10.5, 60)
def strict(k):
    r, y = R[k], r_clean[k]
    reach = 1 / (24 * r.days)
    f = [p for p in near if abs(1 / p - 1 / T.M2) > reach and abs(1 / p - 1 / 12) > reach]
    return ((r.main.T @ y) ** 2).sum(), np.mean([((r.basis(p).T @ y) ** 2).sum() for p in f]) / 2, len(f)
r_clean = {k: R[k].clean(Y[k]) for k in a}
for name, ks in (("Gulf", g), ("all", a)):
    ks = [k for k in ks if R[k].days > 7]
    e = {k: strict(k) for k in ks}
    e = {k: v for k, v in e.items() if v[2] >= 5}
    x = sum(v[0] / v[1] for v in e.values())
    print(f"   {name}: {len(e)} whales with 5 such periods or more, strength {x:.0f}, p {T.chi2.sf(x, 2 * len(e)):.4f}, without the strongest p {T.chi2.sf(x - max(v[0] / v[1] for v in e.values()), 2 * len(e) - 2):.4f}; " + ", ".join(f"{k} {v[0] / v[1]:.1f} ({v[2]})" for k, v in e.items()))
print("2. Other makers of chance, p of the Gulf whales and of all")
def deal(hours, turn):
    def one(k):
        r, y = R[k], Y[k]
        left = r.clean(y)
        b = np.floor((r.t - r.t[0]) / hours + rng.random()).astype(int)
        return np.concatenate([left[b == i] * (rng.choice([-1, 1]) if turn else 1) for i in rng.permutation(np.unique(b))]) + y - left
    return one
for h in (3, 6, 12, 24):
    for turn in (True, False):
        f = deal(h, turn)
        print(f"   stretches of {h} h, {'turned or not' if turn else 'never turned'}: {p_of([R[k] for k in g], [Y[k] for k in g], lambda: [f(k) for k in g]):.4f}, {p_of([R[k] for k in a], [Y[k] for k in a], lambda: [f(k) for k in a]):.4f}")

print("3. Other ways to read a depth")
raw = {k: v[:, 1] for k, v in W.items()}
for name, f in (("ranks", lambda y: rankdata(y)), ("logarithm", np.log), ("spread cut at the 5th and 95th percent", lambda y: np.clip(y, *np.quantile(y, [.05, .95]))), ("minus the mean of the day", None)):
    out = []
    for ks in (g, a):
        y = [f(raw[k]) if f else raw[k] - np.array([raw[k][abs(R[k].t - t) <= 12].mean() for t in R[k].t]) for k in ks]
        q = T.pool([R[k] for k in ks], y)
        out.append(f"p {q[1]:.4f}" + (f", swing {q[2]:.0f} m" if name.startswith(("spread", "minus")) else ""))
    print(f"   {name}: Gulf {out[0]}; all {out[1]}")
for least in (200, 300, 400):
    T.DEEP = least
    q, m = [], T.gulf(sys.argv[1])
    v = [m[k] for k in g if len(m[k]) >= 50]
    x = T.pool([T.Record(u[:, 0]) for u in v], [u[:, 1] for u in v])
    print(f"   Gulf, dives over {least} m: swing {x[2]:.0f} m ({x[3]:.0f} to {x[4]:.0f}), p {x[1]:.4f}, {sum(map(len, v))} dives, {len(v)} whales")
T.DEEP = 250.0

print("4. Without each whale, and without the two strongest")
for k in a:
    ks = [q for q in a if q != k]
    x = T.pool([R[q] for q in ks], [Y[q] for q in ks])
    print(f"   without {k}: swing {x[2]:.0f} m ({x[3]:.0f} to {x[4]:.0f}), p {x[1]:.4f}")
s = dict(zip(a, T.pool([R[k] for k in a], [Y[k] for k in a])[5]))
ks = sorted(a, key=s.get)[:-2]
x = T.pool([R[q] for q in ks], [Y[q] for q in ks])
print(f"   without {sorted(a, key=s.get)[-2:]}: swing {x[2]:.0f} m ({x[3]:.0f} to {x[4]:.0f}), p {x[1]:.4f}")

print("5. Halves of each Gulf record: does the first half foretell the moment of the second?")
def moment(t, y):
    c = np.linalg.lstsq(np.c_[np.ones(len(y)), T.wave(t, 24.0), T.wave(t, T.M2)], y, rcond=None)[0][-2:]
    return complex(*c)
tot = []
for k in g:
    t, y = R[k].t, Y[k]
    h = t < (t[0] + t[-1]) / 2
    c, d = moment(t[h], y[h]), moment(t[~h], y[~h])
    e = np.angle(d / c)
    tot.append(np.cos(e))
    print(f"   {k}: {abs(c):.0f} m and {abs(d):.0f} m, moments {abs(e) / 2 / np.pi * T.M2:.1f} h apart (chance 3.1)")
print(f"   mean cosine {np.mean(tot):+.2f}, as high by chance {np.mean(np.cos(rng.uniform(0, 2 * np.pi, (100000, len(g)))).mean(1) >= np.mean(tot)):.3f}")
c = np.array([moment(R[k].t, Y[k]) for k in g])
u = c / abs(c)
print(f"   the moments of the {len(g)} Gulf whales, hours of the common clock: " + ", ".join(f"{k} {np.angle(q) % (2 * np.pi) / 2 / np.pi * T.M2:.1f}" for k, q in zip(g, u)) + f"; agreement {abs(u.mean()):.2f}, as high by chance {np.mean(abs(np.exp(1j * rng.uniform(0, 2 * np.pi, (100000, len(g)))).mean(1)) >= abs(u.mean())):.3f}")

print("6. How much of the depth of a dive does it explain?")
for k in g:
    r, y = R[k], raw[k]
    print(f"   {k}: {((r.main.T @ r.clean(y)) ** 2).sum() / ((y - y.mean()) ** 2).sum():.1%}")
if len(sys.argv) > 3:
    print("7. Where they were")
    P = {}
    for q in csv.DictReader(open(sys.argv[3])):
        P.setdefault(q["individual-local-identifier"], []).append((dt.datetime.fromisoformat(q["timestamp"]).replace(tzinfo=dt.timezone.utc).timestamp() / 3600, float(q["location-lat"]), float(q["location-long"])))
    for k in g:
        z = np.array(sorted(P[k]))
        z = z[(z[:, 0] >= R[k].t[0]) & (z[:, 0] <= R[k].t[-1])]
        print(f"   {k}: {len(z)} fixes, latitude {np.quantile(z[:, 1], .05):.2f} to {np.quantile(z[:, 1], .95):.2f}, longitude {np.quantile(z[:, 2], .05):.2f} to {np.quantile(z[:, 2], .95):.2f}")
print("8. Two whales of April 2007 in the days they share, and the sixths of the tide")
u, v = W["4405883"], W["4405910"]
lo, hi = max(u[0, 0], v[0, 0]), min(u[-1, 0], v[-1, 0])
for k in ("4405883", "4405910"):
    m = W[k][(W[k][:, 0] >= lo) & (W[k][:, 0] <= hi)]
    x = T.pool([T.Record(m[:, 0])], [m[:, 1]])
    print(f"   {k}: {(hi - lo) / 24:.1f} days, {len(m)} dives, swing {x[2]:.0f} m ({x[3]:.0f} to {x[4]:.0f}), p {x[1]:.3f}")
for k in g:
    i = ((W[k][:, 0] / T.M2) % 1 * 6).astype(int)
    print(f"   {k}, by sixth of the tide: over 500 m " + ", ".join(f"{(W[k][i == j, 1] > 500).mean():.0%}" for j in range(6)) + "; middle depth " + ", ".join(f"{np.median(W[k][i == j, 1]):.0f}" for j in range(6)))
