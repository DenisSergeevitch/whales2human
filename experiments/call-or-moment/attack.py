#!/usr/bin/env python3
"""After both counts, without a vote: attempts to break the result.   python3 attack.py DATA A.csv B.csv"""
import csv, pathlib, sys
import numpy as np
import score as Z
from score import *
D = pathlib.Path(sys.argv[1]); a, b = [{r["card"]: r["word"].strip() for r in csv.DictReader(open(f))} for f in sys.argv[2:4]]
P, ok, sd, S, F = prepare(D); none = lambda x, p: np.zeros(len(np.atleast_2d(x)))
first = {}
for r in sorted((r for r in csv.DictReader(open(D / "cards-key.csv")) if r["what"] == "fresh" and a[r["card"]] == b[r["card"]] == "call"), key=lambda r: (int(r["block"]), float(r["at"]))): int(r["block"]) in OUT or first.setdefault(int(r["block"]), float(r["at"]))
B = {int(f.stem[5:]): Sound(f) for f in (D / "ridges").glob("pool_*.npz") if int(f.stem[5:]) not in OUT}; C = {i: Sound(D / "ridges" / f"case_{i}.npz") for i in range(160)}


def mirrored(s):
    """Ridges of the sound turned round that lie where a ridge of the sound as it is lies: an echo so loud that it leads itself."""
    k = np.ones(len(s.b), bool)
    for i, r in enumerate(s.b): q = np.abs(s.r[:, 0] - r[0]) <= 30; k[i] = not (np.abs(s.r[q, 1] + s.r[q, 2] * (r[0] - s.r[q, 0]) - r[1]) <= 15).any()
    return s.b[k]


def phase(s, m):
    """A finer look at the phase: minutes since the last rising ridge, the smallest delay in the last 10 minutes, loud clicks in 3 to 10 minutes before."""
    t = s.r[:, 0]; q = (t <= m - LINE) & (t > m - 1800); u = t[q & (s.r[:, 2] <= -L.TURN + 1e-4)]; d = s.r[(t <= m - LINE) & (t > m - 600), 1]; c = s.loud[(s.half >= m - 600) & (s.half + 30 <= m - 180)].sum(); return [min(30, (m - u.max()) / 60) if len(u) else 30., d.min() if len(d) else 400., np.log1p(c)]


def one(i, s, m, kind): c = s.zero + m; return dict(i=i, kind=kind, clock=c, date=date(c), place=PLACE.get(s.dep, s.dep[6:8]), x=np.array(s.before(m)), up=s.ascent(m), y=s.after(m), more=np.array(phase(s, m)), s=s, m=m, n=int(((s.r[:, 0] > m + FROM) & (s.r[:, 0] <= m + TO)).sum()), back=s.way(m + FROM, m + TO, mirrored(s)))


OLD = [one(i, s, 0., "old") for i, s in C.items()]; NEW = [one(n, B[n], m, "fresh") for n, m in first.items()]; ALL = OLD + NEW
def go(name, Q, P=P, ok=ok, S=S, F=F, what="y"): give(Q, P, ok, S); return compare(name, Q, P, F, what)
def sets(name, **k): go(name + " | old", OLD, **k); go(name + " | fresh", NEW, **k); go(name + " | together", ALL, **k)
sets("as counted"); go("as counted, after an ascent | together", [q for q in ALL if q["up"]])
print("\n-- who may be a like moment"); raw = P["marked"]; row = {k: np.array([[B[n].codas[:, 0] - m] for n, m in []]) for k in ()}
def marks(lo, hi): return np.array([((B[n].codas[:, 0] > m + lo) & (B[n].codas[:, 0] < m + hi)).any() for n, m in zip(P["block"], P["m"])])
k = ~marks(-2400, 0); sets("no mark before, whatever comes after", ok=k, F=fit(P, k)); k = ~marks(-60, 60); sets("any moment without a mark within a minute", ok=k, F=fit(P, k))
has = np.isin(P["block"], [n for n, s in B.items() if (s.codas[:, 5] > 0).any()]); k = ok & has; sets("like moments only from blocks that hold a call at another time", ok=k, F=fit(P, k))
print("\n-- a finer phase, three more numbers"); P2 = dict(P); P2["x"] = np.column_stack([P["x"], [phase(B[n], m) for n, m in zip(P["block"], P["m"])]]); S2 = np.linalg.inv(np.cov(P2["x"][ok].T) + 1e-6 * np.eye(11)); F2 = fit(P2, ok); O = [dict(q, x=np.r_[q["x"], q["more"]]) for q in OLD]; N = [dict(q, x=np.r_[q["x"], q["more"]]) for q in NEW]
for name, Q in (("old", O), ("fresh", N), ("together", O + N), ("together, after an ascent", [q for q in O + N if q["up"]])): go("finer phase | " + name, Q, P2, ok, S2, F2)
sd2 = P2["x"][ok].std(0); print("   still unlike, the three new numbers:", unlike(O + N, P2, sd2)[8:].round(2))
print("\n-- time turned round, without mirror images of loud echoes"); m = {n: mirrored(s) for n, s in B.items()}; P["back"] = np.array([B[n].way(t + FROM, t + TO, m[n]) for n, t in zip(P["block"], P["m"])]); sets("turned round", F=none, what="back")
print("\n-- other moments of the same block or encounter, 15 minutes and more from the call")
for name, Q in (("old", OLD), ("fresh", NEW)):
    d, dd = [], []
    for q in Q:
        s = q["s"]; o = [s.after(q["m"] + k) for k in np.r_[np.arange(-120, -14, 3), np.arange(15, 121, 3)] * 60. if s.whole(q["m"] + k - 1140, q["m"] + k + TO + 30)]
        if len(o) >= 5: d.append(q["y"] - np.mean(o)); dd.append(q["date"])
    w = weigh(np.random.default_rng(6), dd); x = (w * np.array(d)).sum(1) / w.sum(1); print(f"{name}: {len(d)}, call less others {np.mean(d):+.3f} ({np.percentile(x, 2.5):+.3f} to {np.percentile(x, 97.5):+.3f})")
print("\n-- more lines or more sinking?"); give(ALL, P, ok, S); k = [q for q in ALL if len(q["with"]) >= 5]; print(f"ridges 6 to 18 min after: {np.mean([q['n'] for q in k]):.1f} after calls, {np.mean([P['n'][q['with']].mean() for q in k]):.1f} after like moments; some line at all {np.mean([q['n'] > 0 for q in k]):.0%} and {np.mean([(P['n'][q['with']] > 0).mean() for q in k]):.0%}")
lot = [q for q in ALL if q["n"] > 0]; k = ok & (P["n"] > 0); go("only where a line is heard after | together", lot, ok=k, F=fit(P, k))
print("\n-- when: net way of six minutes from each time after the call on, call less like moments (together)")
for t in range(-6, 31, 3):
    y = np.array([B[n].way(m + t * 60, m + t * 60 + 360) if B[n].whole(m + t * 60, m + t * 60 + 390) else np.nan for n, m in zip(P["block"], P["m"])]); d = [q["s"].way(q["m"] + t * 60, q["m"] + t * 60 + 360) - np.nanmean(y[q["with"]]) for q in ALL if len(q["with"]) >= 5 and q["s"].whole(q["m"] + t * 60, q["m"] + t * 60 + 390) and np.isfinite(y[q["with"]]).any()]; print(f"  {t:+d} to {t + 6:+d} min: {np.mean(d):+.3f} +- {1.96 * np.std(d) / len(d) ** .5:.3f} ({len(d)})")
