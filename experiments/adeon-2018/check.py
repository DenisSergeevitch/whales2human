"""Second implementation of parts A and B, written before any test track existed. Shares only the track files with score.py.

    python3 check.py tracks.pkl [tracks.pkl ...] [--skip 20181105 20181106] [--wide 5]"""
import argparse, math, pickle
from collections import defaultdict
from datetime import datetime
import numpy as np

def regular(t):
    if len(t) < 60: return False
    gap = np.diff(t); mid = np.array([np.median(gap[max(0, i - 3):i + 4]) for i in range(len(gap))])
    return np.median(gap) > .4 and np.mean(np.abs(np.log(gap / mid)) < .12) > .4

def drift(w, start, stop, H, fixed=None):
    """(speed, error, bearing at stop, range) or None"""
    t = w["t"]; inside = [i for i in range(len(t)) if start <= t[i] < stop]
    if len(inside) < .25 * (stop - start) or t[inside[-1]] - t[inside[0]] < .7 * (stop - start): return None
    if fixed is None:
        flat = [math.sqrt(max(w["r"][i] ** 2 - (H - w["dep"][i]) ** 2, 0)) for i in range(len(t)) if stop - 180 <= t[i] < stop - 8]
        if len(flat) < 6: return None
        fixed = float(np.median(flat))
    if not 250 < fixed < 3500: return None
    z = np.exp(1j * np.radians(w["raw_az"][inside])); turn = np.cumsum(np.r_[np.angle(z[0]), np.angle(z[1:] / z[:-1])]); x = t[inside] - stop; keep = np.ones(len(x), bool)
    for _ in range(4):
        X = np.c_[x[keep], np.ones(keep.sum())]; k, c = np.linalg.solve(X.T @ X, X.T @ turn[keep]); off = turn - k * x - c; s = 1.48 * np.median(np.abs(off[keep])) + 1e-6; keep = np.abs(off) < 3 * s
        if keep.sum() < 8: return None
    if abs(k * fixed) > 3.5: return None
    return k * fixed, s / math.sqrt(((x[keep] - x[keep].mean()) ** 2).sum()) * fixed, c, fixed

def angle(a, b):
    lo, hi = max(a["t"][0], b["t"][0]), min(a["t"][-1], b["t"][-1])
    if hi - lo < 20: return 0.
    g = np.linspace(lo, hi, 25); u = []
    for w in (a, b): az, el = (np.radians(np.interp(g, w["t"], w[k])) for k in ("az", "el")); u.append(np.c_[np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
    return float(np.degrees(np.median(np.arccos(np.clip((u[0] * u[1]).sum(1), -1, 1)))))

def copies(a, b):
    """Largest share of b's clicks within 60 s that keep one lag to a click of a."""
    best = 0.; edges = np.arange(-2.6, 2.604, .004); s = max(a[0], b[0])
    while s < min(a[-1], b[-1]):
        x, y = b[(b >= s) & (b < s + 60)], a[(a >= s - 3) & (a < s + 63)]
        if len(x) >= 20 and len(y) >= 20: d = np.subtract.outer(y, x).ravel(); h = np.histogram(d[np.abs(d) < 2.6], edges)[0]; best = max(best, max(h[:-1] + h[1:]) / len(x))
        s += 60.
    return best

def velocity(obs):
    """Ridge solution, obs = [(speed, error, bearing, weight factor)]"""
    M, b = np.diag([2.16, 2.16]), np.zeros(2)
    for v, e, a, f in obs: q = np.array([-math.sin(a), math.cos(a)]); w = f / (e * e + .49); M = M + w * np.outer(q, q); b = b + w * v * q
    return np.linalg.inv(M) @ b

def main():
    p = argparse.ArgumentParser(); p.add_argument("tracks", nargs="+"); p.add_argument("--skip", nargs="*", default=[]); p.add_argument("--wide", type=float, default=5); a = p.parse_args(); seen, recs = defaultdict(list), []
    for path in a.tracks:
        with open(path, "rb") as f: d = pickle.load(f)
        site, H = d["station"][:3], d["depth"]
        for name in sorted(d["files"]):
            s = name.split(".")[-2]
            if s[:8] in a.skip: continue
            W = [w for w in d["files"][name][0] if regular(w["t"])]
            if not W: continue
            h0 = datetime.strptime(s[:15], "%Y%m%dT%H%M%S").timestamp() / 3600; past, ahead = {}, {}
            for i, w in enumerate(W):
                t = 120.
                while t < max(x["t"][-1] for x in W) - 36:
                    q = drift(w, t - 120, t, H)
                    if q: past[i, t] = q; seen[site].append((h0 + t / 3600, name, i, q)); n = drift(w, t, t + 120, H, q[3]); ahead[i, t] = n[0] if n else None
                    t += 120
            far = {(i, j): min(angle(W[i], W[j]), 999 if max(copies(W[i]["t"], W[j]["t"]), copies(W[j]["t"], W[i]["t"])) < .25 else 0) for i in range(len(W)) for j in range(len(W)) if i != j}
            recs.append((site + s[:8], site, h0, past, ahead, far))
    rows = []
    for day, site, h0, past, ahead, far in recs:
        for (j, t), me in past.items():
            if ahead[j, t] is None: continue
            near = [(*past[i, u][:3], 1) for i, u in past if u == t and i != j and far[i, j] >= a.wide]
            if not near: continue
            now = h0 + t / 3600; groups = defaultdict(list)
            for h, name, i, q in seen[site]:
                if now - 1.5 <= h <= now - 1 / 3: groups[name, i].append(q)
            q = np.array([-math.sin(me[2]), math.cos(me[2])]); before = past.get((j, t - 120.), me)[0]
            old = velocity([(*o[:3], 1 / len(g)) for g in groups.values() for o in g]) @ q if groups else np.nan
            rows.append((day, *np.clip([ahead[j, t], me[0], before - me[0], velocity(near) @ q, old], -2.5, 2.5)))
    day = np.array([r[0] for r in rows]); z = np.array([r[1:] for r in rows], float)
    for part, use, cols in (("A", np.ones(len(z), bool), [1, 2]), ("B", np.isfinite(z[:, 4]), [1, 2, 4])):
        X, y, n = z[use][:, cols], z[use, 0], z[use, 3]; P = np.eye(len(X)) - X @ np.linalg.pinv(X); r = (P @ y) * (P @ n) / ((P @ y).std() * (P @ n).std()); D = sorted(set(day[use])); sums = np.array([[r[day[use] == d].sum(), (day[use] == d).sum()] for d in D])
        jack = np.array([(sums.sum(0) - s)[0] / (sums.sum(0) - s)[1] for s in sums]); se = math.sqrt((len(D) - 1) / len(D) * ((jack - jack.mean()) ** 2).sum()); print(f"{part} {r.mean():+.4f} on {len(y)} forecasts, {len(D)} station-days, delete-one-day error {se:.4f}, range without one day {jack.min():+.3f} to {jack.max():+.3f}")

if __name__ == "__main__": main()
