"""Does the present movement of the neighbours forecast a whale's next two minutes beyond its own movement and the earlier course of the group?

    python3 score.py PARENT tracks.pkl [tracks.pkl ...] [--skip 20181105 20181106]

PARENT is experiments/adeon of #1254 at commit 3bca269f. Speeds are bearing rate x range over 120 s. Predictors use clicks before the forecast only,
and the outcome uses the range known at the forecast."""
import argparse, datetime as dt, os, pickle, sys
from multiprocessing import Pool
sys.path.insert(0, sys.argv[1])
import numpy as np
from heading import PRIOR, SPREAD, axis, boot
from neighbours import copy_share, separation, sperm

JOBS = int(os.environ.get("JOBS", 8))
W, BACK = 120, (1 / 3, 1.5)          # s, window; h, the earlier course comes from 20 to 90 min before
NAN = (np.nan,) * 4

def slope(x, a, b, H, R=None):
    """Sideways speed m/s, standard error, bearing at b, range at b, from clicks in [a, b)."""
    t = x["t"]; m = (t >= a) & (t < b); n = m.sum()
    if n < .25 * (b - a) or np.ptp(t[m]) < .7 * (b - a): return NAN
    if R is None:
        k = (t < b - 8) & (t >= b - 180); R = np.median(np.sqrt(np.maximum(x["r"][k] ** 2 - (H - x["dep"][k]) ** 2, 0))) if k.sum() > 5 else np.nan
    if not 250 < R < 3500: return NAN
    s, y = t[m] - b, np.unwrap(np.radians(x["raw_az"][m])); g = np.ones(n, bool)
    for _ in range(4):
        p = np.polyfit(s[g], y[g], 1); e = y - np.polyval(p, s); sd = 1.48 * np.median(abs(e[g])) + 1e-6; g = abs(e) < 3 * sd
        if g.sum() < 8: return NAN
    v = p[0] * R
    return (v, sd / np.sqrt(((s[g] - s[g].mean()) ** 2).sum()) * R, p[1], R) if abs(v) <= 3.5 else NAN

def recording(a):
    name, whales, H, station = a
    w = [x for x in whales if sperm(x)]; n = len(w); s = name.split(".")[-2][:15]
    hour = (dt.datetime.strptime(s, "%Y%m%dT%H%M%S") - dt.datetime(2017, 1, 1)).total_seconds() / 3600; end = max([x["t"][-1] for x in w], default=0)
    sep = np.zeros((n, n))
    for i in range(n):
        for j in range(i): sep[i, j] = sep[j, i] = separation(w[i], w[j]) if max(copy_share(w[i]["t"], w[j]["t"]), copy_share(w[j]["t"], w[i]["t"])) < .25 else 0
    T = np.arange(W, end - W * .3, W); past = np.array([[slope(x, t - W, t, H) for t in T] for x in w]).reshape(n, len(T), 4)
    nxt = np.array([[slope(x, t, t + W, H, past[i, k, 3])[0] if np.isfinite(past[i, k, 0]) else np.nan for k, t in enumerate(T)] for i, x in enumerate(w)]).reshape(n, len(T))
    return dict(name=name, station=station, day=station + s[:8], hour=hour + T / 3600, past=past, nxt=nxt, sep=sep)

def load(paths, skip=()):
    jobs = []
    for p in paths:
        with open(p, "rb") as f: d = pickle.load(f)
        jobs += [(k, v[0], d["depth"], d["station"][:3]) for k, v in sorted(d["files"].items()) if k.split(".")[-2][:8] not in skip]
    with Pool(JOBS) as p: return p.map(recording, jobs, chunksize=4)

def solve(v):
    """Common velocity from one row (speed, error, bearing) per whale, shrunk towards zero."""
    v = np.asarray(v).reshape(-1, 3); q, w = axis(v[:, 2]), 1 / (v[:, 1] ** 2 + SPREAD ** 2)
    return np.linalg.solve(np.eye(2) * PRIOR + (q * w[:, None]).T @ q, (q * (w * v[:, 0])[:, None]).sum(0))

def rows(F, wide=5.0):
    """day, next, last, older - last, neighbours, earlier course, change of the neighbours, recording, whale"""
    out, old = [], {}
    for f in F:                                                              # one median speed per whale and recording for the earlier course
        for i in range(len(f["past"])):
            for k in range(len(f["hour"])):
                if np.isfinite(f["past"][i, k, 0]): old.setdefault(f["station"], []).append((f["hour"][k], *f["past"][i, k, :3], hash((f["name"], i))))
    old = {s: np.array(sorted(v)) for s, v in old.items()}
    for r, f in enumerate(F):
        P = f["past"]
        for k, h in enumerate(f["hour"]):
            o = old.get(f["station"], np.zeros((0, 5))); o = o[(o[:, 0] >= h - BACK[1]) & (o[:, 0] <= h - BACK[0])]
            course = np.full(2, np.nan)
            if len(o):
                _, c = np.unique(o[:, 4], return_inverse=True); c = np.bincount(c)[c]; q, w = axis(o[:, 3]), 1 / (o[:, 2] ** 2 + SPREAD ** 2) / c
                course = np.linalg.solve(np.eye(2) * PRIOR + (q * w[:, None]).T @ q, (q * (w * o[:, 1])[:, None]).sum(0))
            for j in range(len(P)):
                if not np.isfinite([P[j, k, 0], f["nxt"][j, k]]).all(): continue
                near = [i for i in range(len(P)) if i != j and f["sep"][i, j] >= wide and np.isfinite(P[i, k, 0])]
                if not near: continue
                q = axis(P[j, k, 2]); prev = P[j, k - 1, 0] if k and np.isfinite(P[j, k - 1, 0]) else P[j, k, 0]
                now = solve(P[near, k, :3]) @ q; both = [i for i in near if k and np.isfinite(P[i, k - 1, 0])]
                turn = (solve(P[both, k, :3]) - solve(P[both, k - 1, :3])) @ q if both else np.nan
                out.append((f["day"], f["nxt"][j, k], P[j, k, 0], prev - P[j, k, 0], now, course @ q, turn, r, j))
    z = np.array([x[1:] for x in out], float).reshape(-1, 8); z[:, :6] = np.clip(z[:, :6], -2.5, 2.5); return np.array([x[0] for x in out]), z

def partial(x, y, q):
    fit = lambda v: v - x @ np.linalg.lstsq(x, v, rcond=None)[0]
    a, b = fit(y), fit(q); return a * b, np.full(len(a), a.std() * b.std())

def show(label, day, x, y, q):
    if len(set(day)) < 3: print(f"  {label:44s} too few days"); return np.nan
    s, ci, n, each, share, u = boot(day, *partial(x, y, q), reps=10000)
    print(f"  {label:44s} {s:+.3f}  95% [{ci[0]:+.3f}, {ci[1]:+.3f}]  {len(y)} forecasts, {n} station-days, {(each > 0).sum()} positive, largest {u[share.argmax()]} {share.max():.0%}"); return s

def moments(F):
    """Variance per component of a course shared by the group, how it fades, and what each whale adds."""
    same, late, own, var, err = [], [], [], [], []
    for f in F:
        P = f["past"]
        for k in range(len(f["hour"])):
            g = [i for i in range(len(P)) if np.isfinite(P[i, k, 0])]; var += [P[i, k, 0] ** 2 for i in g]; err += [P[i, k, 1] ** 2 for i in g]
            own += [P[i, k, 0] * P[i, k - 1, 0] for i in g if k and np.isfinite(P[i, k - 1, 0])]
            same += [(np.cos(P[i, k, 2] - P[j, k, 2]), P[i, k, 0] * P[j, k, 0]) for i in g for j in g if i < j and f["sep"][i, j] >= 5]
    pt = [(f["station"], f["hour"][k], *f["past"][i, k, [0, 2]]) for f in F for i in range(len(f["past"])) for k in range(len(f["hour"])) if np.isfinite(f["past"][i, k, 0])]
    H = np.array([p[1] for p in pt]); V = np.array([p[2] for p in pt]); A = np.array([p[3] for p in pt]); S = np.array([p[0] for p in pt])
    for i in range(len(pt)):
        m = (S == S[i]) & (H >= H[i] - BACK[1]) & (H <= H[i] - BACK[0]); late += list(zip(np.cos(A[m] - A[i]), V[m] * V[i], H[i] - H[m]))
    a, b = np.array(same), np.array(late); u = max((a[:, 0] * a[:, 1]).sum() / (a[:, 0] ** 2).sum(), 0); l = max((b[:, 0] * b[:, 1]).sum() / (b[:, 0] ** 2).sum(), 1e-3)
    tau = b[:, 2].mean() / np.log(max(u / l, 1.05)); d = max(np.mean(own) - u, 0); return dict(group=u, later=l, hours=tau, whale=d, window=max(np.mean(var) - np.mean(err) - u - d, 0))

def shared_only(a):
    """The same whales, times and bearings, moving with a slowly changing shared course plus their own way. Nobody reacts."""
    F, m, seed, wide = a; rng = np.random.default_rng(seed); G, walk = [], {}
    for s in {f["station"] for f in F}:
        t = np.unique(np.concatenate([np.r_[f["hour"], f["hour"] + W / 3600] for f in F if f["station"] == s and len(f["hour"])]).round(4)); u = np.zeros((len(t), 2)); u[0] = rng.normal(0, m["group"] ** .5, 2)
        for i in range(1, len(t)): c = np.exp(-(t[i] - t[i - 1]) / m["hours"]); u[i] = c * u[i - 1] + rng.normal(0, (m["group"] * (1 - c * c)) ** .5, 2)
        walk[s] = t, u
    for f in F:
        P, N = f["past"].copy(), f["nxt"].copy(); t, u = walk[f["station"]]
        for i in range(len(P)):
            own = rng.normal(0, m["whale"] ** .5, 2); e = rng.normal(0, m["window"] ** .5, len(f["hour"]) + 1)
            for k, h in enumerate(f["hour"]):
                q = axis(P[i, k, 2]); now, then = u[np.searchsorted(t, h - 1e-3).clip(0, len(t) - 1)], u[np.searchsorted(t, h + W / 3600 - 1e-3).clip(0, len(t) - 1)]
                se = P[i, k, 1]
                if np.isfinite(se): P[i, k, 0] = (now + own) @ q + e[k] + rng.normal(0, se); N[i, k] = (then + own) @ q + e[k + 1] + rng.normal(0, se) if np.isfinite(N[i, k]) else np.nan
        G.append(dict(f, past=P, nxt=N))
    day, z = rows(G, wide); g = np.isfinite(z[:, 4]); r = lambda x, k: (lambda n, d: n.sum() / d.sum())(*partial(x, z[k, 0], z[k, 3]))
    return r(z[:, 1:3], np.ones(len(z), bool)), r(z[g][:, [1, 2, 4]], g)

def report(F, wide, draws=200):
    day, z = rows(F, wide); own = z[:, 1:3]; g = np.isfinite(z[:, 4]); e = z[:, [1, 2, 4]]; c = np.isfinite(z[:, 5])
    print(f"neighbours at least {wide:.0f} degrees away"); a = show("A neighbours, given own movement", day, own, z[:, 0], z[:, 3])
    b = show("B neighbours, given own and earlier course", day[g], e[g], z[g, 0], z[g, 3]); show("  earlier course, given own", day[g], own[g], z[g, 0], z[g, 4])
    show("D change of the neighbours, given own", day[c], own[c], z[c, 0], z[c, 5]); m = moments(F)
    with Pool(JOBS) as p: sim = np.array(p.map(shared_only, [(F, m, s, wide) for s in range(draws)], chunksize=5))
    print("  shared course only:", {k: round(float(v), 3) for k, v in m.items()})
    for n, v, s in (("A", a, sim[:, 0]), ("B", b, sim[:, 1])): print(f"C {n} observed {v:+.3f}, whales that only share a course {s.mean():+.3f} (95% {np.percentile(s, 2.5):+.3f} to {np.percentile(s, 97.5):+.3f}), share at or above observed {(s >= v).mean():.3f}")

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("parent"); p.add_argument("tracks", nargs="+"); p.add_argument("--skip", nargs="*", default=[]); a = p.parse_args(); F = load(a.tracks, a.skip)
    print(len(F), "recordings,", sum(len(f["past"]) for f in F), "whales,", sum(np.isfinite(f["past"][..., 0]).sum() for f in F), "two-minute speeds")
    for wide in (5.0, 15.0): report(F, wide)
