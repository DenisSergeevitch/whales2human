#!/usr/bin/env python3
"""One forecast for each place, from steps.csv alone.

    python3 forecast.py steps.csv forecast.csv > forecast.txt

grain: the grain size (phi) whose curve of the equation lies nearest to the measured heights, over all angles. grain_tail: the same with all that comes within 2.5 ms.
steep: median height at 22 degrees or more, where the equation parts mud (.02 to .06), silt (.1), sand (.2 to .9) and rock (.5 and more) best.
Ranges: 90%, by drawing the recordings of a place again and again.
"""
import csv, sys, warnings
import numpy as np
from equation import handbook, loose

warnings.simplefilter("ignore")
KEPT = .77                                              # share of the height that pairs of clicks give back (laid_in.txt)
BANDS, PHI, GROUND = ((0, 12), (12, 22), (22, 91)), np.arange(-1, 9.01, .25), .02             # degrees; phi; least height that a curve is taken to have, as a real bottom is never quite even
CURVE = {p: np.sqrt(np.abs(loose(np.arange(0, 90.5, .5), *handbook(p))) ** 2 + GROUND ** 2) for p in PHI}


def grain(Q, key):
    """Medians in steps of the angle, then the curve with the smallest mean square of the log ratio; a step counts with the root of its number of whales."""
    S = {}
    for r in Q: S.setdefault(int(np.log(max(np.sin(np.radians(r["angle"])), .02)) / .3), []).append(r)
    A = np.array([np.median([r["angle"] for r in v]) for v in S.values()]); H = np.log([max(np.median([r[key] for r in v]), 1e-3) / KEPT for v in S.values()]); W = np.sqrt([len(v) for v in S.values()])
    E = [((H - np.log(CURVE[p][np.rint(A * 2).astype(int)])) ** 2 * W).sum() / W.sum() for p in PHI]; return PHI[int(np.argmin(E))], np.sqrt(E)


def turnover(Q):
    """The angle that parts upside down (flatter) from right way up (steeper) best, and how many it parts rightly."""
    P = sorted((r["angle"], r["up"] > 0) for r in Q if abs(r["up"]) > .3)
    if min(sum(p[0] < 12 for p in P), sum(p[0] >= 22 for p in P)) < 3: return np.nan, np.nan, len(P)       # needs three clear ones at flat and at steep angles
    a, u = np.array([p[0] for p in P]), np.array([p[1] for p in P]); s = [(~u[:i]).sum() + u[i:].sum() for i in range(len(P) + 1)]; i = int(np.argmax(s)); return a[0] if i == 0 else a[-1] if i == len(P) else np.sqrt(a[i - 1] * a[i]), max(s) / len(P), len(P)


def read(f): return [{k: v if k in ("place", "deployment", "recording") else float(v) for k, v in r.items()} for r in csv.DictReader(open(f))]


if __name__ == "__main__":
    R = read(sys.argv[1]); rng = np.random.default_rng(1); out = []
    print("height of the copy over that of the click at flat, middle and steep angles (n = steps of whales), and how many are the right way up / upside down\n")
    for p in sorted({r["place"] for r in R}):
        Q = [r for r in R if r["place"] == p]; F = sorted({r["recording"] for r in Q}); Z = [[r for f in rng.choice(F, len(F)) for r in Q if r["recording"] == f] for _ in range(500)]; o = dict(place=p, recordings=len(F), whales=len({(r["recording"], r["whale"]) for r in Q}), steps=len(Q), minutes=int(sum(r["minutes"] for r in Q))); mid = lambda K: np.median(K) if len(K) else np.nan
        for (a, b), name in zip(BANDS, ("flat", "middle", "steep")):
            K = [r for r in Q if a <= r["angle"] < b]; B = [mid([r["height"] for r in z if a <= r["angle"] < b]) / KEPT for z in Z]; o.update({f"{name}_n": len(K), name: mid([r["height"] for r in K]) / KEPT, f"{name}_low": np.nanquantile(B, .05) if K else np.nan, f"{name}_high": np.nanquantile(B, .95) if K else np.nan, f"{name}_tail": mid([r["tail"] for r in K]) / KEPT, f"{name}_up": sum(r["up"] > .3 for r in K), f"{name}_down": sum(r["up"] < -.3 for r in K)})
        for key, name in (("height", "grain"), ("tail", "grain_tail")): m, E = grain(Q, key); B = [grain(z, key)[0] for z in Z]; o.update({name: m, f"{name}_low": np.quantile(B, .05), f"{name}_high": np.quantile(B, .95), f"{name}_misfit": E.min(), f"{name}_misfit_sand": E[list(PHI).index(2.)]})
        t, s, n = turnover(Q); o.update(turns_at=t, turns_right=s, turns_n=n); out.append(o)
        print(f"{p:9s} {o['recordings']:2d} recordings {o['whales']:3d} whales | " + " | ".join(f"{k} n {o[k + '_n']:2d} {o[k]:5.3f} ({o[k + '_low']:.3f} to {o[k + '_high']:.3f}), tail {o[k + '_tail']:.2f}, {o[k + '_up']}/{o[k + '_down']}" for k in ("flat", "middle", "steep")) + f" | grain {o['grain']:.2f} ({o['grain_low']:.2f} to {o['grain_high']:.2f}), misfit {o['grain_misfit']:.2f}, of sand {o['grain_misfit_sand']:.2f}; with tail {o['grain_tail']:.2f} | turns over at {t:.0f} degrees, right for {s:.2f} of {n}")
    with open(sys.argv[2], "w", newline="") as f: w = csv.DictWriter(f, list(out[0])); w.writeheader(); [w.writerow({k: f"{v:.4g}" if isinstance(v, (float, np.floating)) else v for k, v in o.items()}) for o in out]
