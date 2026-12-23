"""Do companions take turns at the surface? python dive_in_turns.py DIR [--plan]
DIR holds accessory.csv.zip of doi:10.5441/001/1.rj857167. --plan never prints how the real whales relate."""
import sys, os, zipfile
import numpy as np, pandas as pd

GROUP = ["4405963", "4405841", "4405843", "4400837"]          # tagged 27 March 2007
FAR = ["4400829", "4405883", "4405910", "4405922"]            # tagged 2 April 2007, 963 is over 40 km away
T0, T1 = 1175022000.0, 1175212800.0                           # 27 March 19:00 to 30 March 00:00 UTC
DEEP, SURF, REST, SHIFT, STEP = 100, 10, 20 * 60, 40 * 60, 10


def load(d):
    c = os.path.join(d, "depth.npz")
    if not os.path.exists(c):
        z = zipfile.ZipFile(os.path.join(d, "accessory.csv.zip"))
        n = [x for x in z.namelist() if x.endswith("accessory.csv") and "MACOSX" not in x][0]
        w, t, v = "individual-local-identifier", "timestamp", "bar:barometric-depth"
        out = {}
        for q in pd.read_csv(z.open(n), usecols=[w, t, v], dtype={w: str, t: str}, chunksize=2_000_000):
            s = pd.to_datetime(q[t], format="%Y-%m-%d %H:%M:%S.%f").to_numpy().astype("datetime64[ms]").astype("int64") / 1000
            for k, i in q.groupby(w).indices.items():
                out.setdefault(k, []).append((s[i], -q[v].to_numpy(float)[i]))
        np.savez(c, **{f"{k}_{j}": np.concatenate([x[m] for x in v]) for k, v in out.items() for m, j in enumerate("tz")})
    f = np.load(c)
    return {k[:-2]: (f[k], f[k[:-2] + "_z"]) for k in f.files if k.endswith("_t")}


def dives(t, z, deep=DEEP, surf=SURF):
    """start and end of every dive deeper than `deep`, cut at `surf`"""
    e = np.flatnonzero(np.diff(np.r_[0, (z > surf).astype(int), 0]))
    return np.array([(t[a], t[b - 1] + 1) for a, b in zip(e[::2], e[1::2]) if z[a:b].max() > deep and a > 0 and b < len(z)])


def bouts(d, t0, t1, rest=REST):
    """runs of deep dives with rests of at most `rest`, at least three dives, inside the window"""
    d = d[(d[:, 0] >= t0) & (d[:, 1] <= t1)]
    if len(d) < 3:
        return []
    cut = np.flatnonzero(d[1:, 0] - d[:-1, 1] > rest) + 1
    return [b for b in np.split(d, cut) if len(b) >= 3]


def paint(bs, sh, t0, n, step=STEP):
    """per time step: 0 not in a bout, 1 down, 2 up between two deep dives"""
    x = np.zeros(n, np.int8)
    for b, s in zip(bs, sh):
        k = np.clip(((b + s - t0) / step).round().astype(int), 0, n)
        x[k[0, 0]:k[-1, 1]] = 2
        for i, j in k:
            x[i:j] = 1
    return x


def score(xs):
    """both up at once beyond what the two shares of time up predict, in minutes per hour of joint hunting"""
    num = tot = 0.0
    for i in range(len(xs)):
        for j in range(i + 1, len(xs)):
            m = (xs[i] > 0) & (xs[j] > 0)
            n = m.sum()
            if n:
                a, b = xs[i][m] == 2, xs[j][m] == 2
                num += (a & b).sum() - a.sum() * b.sum() / n
                tot += n
    return 60 * num / tot if tot else np.nan


def test(B, rng, perms, t0=T0, t1=T1, shift=SHIFT, pairs=None):
    """every bout of every whale is moved as a whole by its own amount"""
    n = int((t1 - t0) / STEP)
    f = score if pairs is None else (lambda xs: pairs(xs))
    real = f([paint(b, [0] * len(b), t0, n) for b in B])
    null = np.array([f([paint(b, rng.uniform(-shift, shift, len(b)), t0, n) for b in B]) for _ in range(perms)])
    lo, hi = (1 + (null <= real).sum()) / (perms + 1), (1 + (null >= real).sum()) / (perms + 1)
    return real, null, lo, hi


def simulate(B, rng, q, kind):
    """whales redraw their own dives and rests inside randomly moved bouts; with chance q they react.
    turns: a whale due up while a companion is up stays down until it has left.
    together: a whale that is up leaves when a companion leaves."""
    P = [(np.concatenate([b[:, 1] - b[:, 0] for b in w]), np.concatenate([b[1:, 0] - b[:-1, 1] for b in w])) for w in B]
    todo = sorted(((b[0, 0] + rng.uniform(-SHIFT, SHIFT), b[-1, 1] - b[0, 0], i) for i, w in enumerate(B) for b in w))
    out = [[] for _ in B]
    live = []                                   # [next time, whale, state, end, dives, start of the dive]
    free = [0.0] * len(B)
    for s, l, i in todo:
        s = max(s, free[i]); free[i] = s + l + 1200
        live.append([s, i, "go", s + l, [], None])
    up = {}                                     # whale -> time it leaves
    while live:
        e = min(live, key=lambda v: v[0])
        t, i, st, end, ds, a = e
        if st == "go":
            up.pop(i, None)
            if kind == "together":
                for o in live:
                    if o[1] in up and o[1] != i and o[2] == "go" and rng.random() < q:
                        o[0] = t + 1
            e[5] = t; e[2] = "rise"; e[0] = t + rng.choice(P[i][0])
        else:
            if kind == "turns" and up and st == "rise" and rng.random() < q:
                e[0] = max(up.values()) + 1; e[2] = "late"
                continue
            ds.append((e[5], t))
            if t > end:
                if len(ds) >= 3:
                    out[i].append(np.array(ds))
                live.remove(e)
            else:
                e[0] = t + rng.choice(P[i][1]); e[2] = "go"; up[i] = e[0]
    return out


def main():
    d = load(sys.argv[1])
    B = [bouts(dives(*d[w]), T0, T1) for w in GROUP]
    for w, b in zip(GROUP, B):
        r = np.concatenate([x[1:, 0] - x[:-1, 1] for x in b]) / 60
        print(w, "bouts", len(b), "dives", sum(map(len, b)), "hours", round(sum(x[-1, 1] - x[0, 0] for x in b) / 3600, 1), "median rest min", round(np.median(r), 1))
    X = [paint(b, [0] * len(b), T0, int((T1 - T0) / STEP)) > 0 for b in B]
    print("joint hunting hours by pair", {GROUP[i][-3:] + "-" + GROUP[j][-3:]: round((X[i] & X[j]).sum() * STEP / 3600, 1) for i in range(4) for j in range(i + 1, 4)})
    if "--plan" in sys.argv:
        from concurrent.futures import ProcessPoolExecutor
        jobs = [(k, q) for k, q in (("none", 0), ("turns", .3), ("turns", .5), ("turns", .8), ("together", .3), ("together", .5))]
        with ProcessPoolExecutor(6) as x:
            for (k, q), r in zip(jobs, x.map(power, [(B, k, q) for k, q in jobs])):
                print(f"planted {k:8s} {q}: called turns {r[0]:.0%}, together {r[1]:.0%}, mean score {r[2]:+.2f}")
        return
    rng = np.random.default_rng(20261222)
    s, null, lo, hi = test(B, rng, 9999)
    p = min(1, 2 * min(lo, hi))
    v = "not shown" if p > .05 else "turns" if lo < hi else "together"
    print(f"score {s:+.2f} min per joint hour, chance {null.mean():+.2f} ({np.percentile(null, 2.5):+.2f} to {np.percentile(null, 97.5):+.2f}), p {p:.4f} -> {v}")


def power(a):
    B, k, q = a
    rng = np.random.default_rng([7, int(q * 10), len(k)])
    r = []
    for _ in range(120):
        s, _, lo, hi = test(simulate(B, rng, q, k), rng, 199)
        r.append((lo <= .025, hi <= .025, s))
    return np.nanmean(np.array(r, float), 0)


if __name__ == "__main__":
    main()
