"""Do killer whales swim off when they hear pilot whales? Rules are in plan.md.
  flight.py calibrate DIR   ordinary swimming only: the steps under and after a sound are blanked on loading
  flight.py score DIR       the planned result
  flight.py selftest        fully made-up whales
DIR holds the supplement of Selbmann et al. 2026 (doi:10.1038/s41598-026-35574-7)."""
import csv, hashlib, itertools, sys
import numpy as np

TRACK = ("41598_2026_35574_MOESM6_ESM.csv", "af1b87edd154a33a6000b469e7d14376f2a5094ab4899617239d11a37fe099c1")
REACT = ("41598_2026_35574_MOESM3_ESM.csv", "973ca45ca6de2f5d9e9ac6f15738161a90bc2938c855ae87433570c532ad4ab6")
W = 3                 # rows of 5 minutes in a 15-minute window
KMS = 1000 / 300.0    # km per 5-minute step -> m/s
FEW = 30              # below this many ordinary windows a whale borrows the pooled spread
DRAWS = 20000
T4 = 2.132            # Student's t, 4 degrees of freedom, 5% in the upper tail


def read(folder, spec):
    raw = open(f"{folder}/{spec[0]}", "rb").read()
    assert hashlib.sha256(raw).hexdigest() == spec[1], "other file version"
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def load(folder):
    """whale -> dict(step = n-1 x 2 array of km, starts = {kind: first sound row})"""
    out = {}
    for name, g in itertools.groupby(read(folder, TRACK), key=lambda r: r["ID"]):
        g = list(g)
        xy = np.array([[np.nan] * 2 if r["x"] in ("", "NA") else [float(r["x"]), float(r["y"])] for r in g])
        starts, prev = {}, "OFF"
        for i, r in enumerate(g):
            if r["PB"] != "OFF" and prev == "OFF":
                starts["Upsweep" if r["PB"] in ("", "NA") else r["PB"]] = i
            prev = r["PB"]
        out[name] = dict(step=np.diff(xy, axis=0), starts=starts)
    return out


def blank(whales):
    """remove every step under a sound and in the 15 minutes after it"""
    out = {}
    for k, w in whales.items():
        s = w["step"].copy()
        for t in w["starts"].values():
            s[t:t + 2 * W] = np.nan
        out[k] = dict(step=s, starts=w["starts"])
    return out


def window(step, t):
    """(made good before, path before, made good during, path during), m/s, for a start at row t"""
    if t < W or t + W > len(step):
        return None
    v = step[t - W:t + W]
    if np.isnan(v).any():
        return None
    net = lambda q: np.hypot(*q.sum(0)) / W * KMS
    path = lambda q: np.hypot(q[:, 0], q[:, 1]).mean() * KMS
    return net(v[:W]), path(v[:W]), net(v[W:]), path(v[W:])


class Ordinary:
    """what each whale does in the next 15 minutes without a sound, given the last 15"""
    def __init__(self, whales):
        self.t, self.mean, self.res, rows = {}, {}, {}, []
        for k, w in blank(whales).items():
            got = [(t, window(w["step"], t)) for t in range(len(w["step"]) + 1)]
            got = [(t, q) for t, q in got if q is not None]
            self.t[k] = [t for t, _ in got]
            a = np.array([q for _, q in got])
            self.mean[k] = a.mean(0)
            rows.append(a - a.mean(0))
        z = np.concatenate(rows)
        self.b = np.linalg.lstsq(z[:, :2], z[:, 2], rcond=None)[0]
        for k, a in zip(self.t, rows):
            self.res[k] = a[:, 2] - a[:, :2] @ self.b
        self.pool = np.concatenate(list(self.res.values()))

    def excess(self, k, step, t):
        q = window(step, t)
        if q is None:
            return np.nan
        m = self.mean[k]
        return q[2] - m[2] - (np.array(q[:2]) - m[:2]) @ self.b

    def draw(self, k, n, rng):
        return rng.choice(self.res[k] if len(self.res[k]) >= FEW else self.pool, n)


def p_two(obs, null):
    return (1 + np.sum(np.abs(null) >= abs(obs) - 1e-12)) / (len(null) + 1)


def judge(o, steps, pw, noise, rng, draws=DRAWS):
    """the whole decision rule. steps: whale -> steps; pw, noise: whale -> start row"""
    names = list(pw)
    ex = {k: o.excess(k, steps[k], pw[k]) for k in names}
    null = {k: o.draw(k, draws, rng) for k in names}
    r = dict(excess=ex)

    def test(keep, vals=ex):
        keep = [k for k in keep if not np.isnan(vals[k])]
        if not keep:
            return np.nan, 1.0, None, 0
        m, n0 = np.mean([vals[k] for k in keep]), np.mean([null[k] for k in keep], 0)
        return m, p_two(m, n0), (m - np.quantile(n0, .975), m - np.quantile(n0, .025)), len(keep)
    r["main"] = test(names)
    r["drop"] = {k: test([j for j in names if j != k]) for k in names}
    weak = [k for k in names if k not in ("oo23_181b", "oo22_228a")]
    r["strong_tracks"] = test(weak)
    for tag, d in (("earlier", -1), ("later", 1), ("mirror", -W)):
        r[tag] = test(names, {k: o.excess(k, steps[k], pw[k] + d) for k in names})
    m = r["main"][0]
    r["moved"] = (m > 0 and r["main"][1] <= .05 and all(v[0] > 0 and v[1] <= .10 for v in r["drop"].values())
                  and r["strong_tracks"][0] > 0 and r["strong_tracks"][1] <= .10
                  and r["earlier"][0] > 0 and r["later"][0] > 0
                  and not (r["mirror"][1] <= .05 and r["mirror"][0] >= m / 2))
    exn = {k: o.excess(k, steps[k], noise[k]) for k in noise}
    dif = {k: ex[k] - exn[k] for k in noise}
    n0 = np.mean([o.draw(k, draws, rng) - o.draw(k, draws, rng) for k in noise], 0)
    d = np.mean(list(dif.values()))
    r["excess_noise"], r["dif"] = exn, dif
    r["pair"] = (d, p_two(d, n0), (d - np.quantile(n0, .975), d - np.quantile(n0, .025)), len(dif))
    v = np.array(list(dif.values()))
    r["pair_t"] = d / (v.std(ddof=1) / np.sqrt(len(v)))
    r["specific"] = d > 0 and r["pair"][1] <= .05 and r["pair_t"] >= T4
    r["no"] = r["main"][2][1] < .6
    r["verdict"] = ("yes, to pilot whale sound" if r["moved"] and r["specific"] else
                    "yes to a playback, kind open" if r["moved"] else "no" if r["no"] else "undecided")
    return r


def push(step, t, speed, rows=W):
    """add speed (m/s) for some rows in the direction swum in the 15 minutes before"""
    s = step.copy()
    a = np.nansum(s[max(0, t - W):t], 0)
    n = np.hypot(*a)
    s[t:t + rows] += speed / KMS * (a / n if n > 0 else np.array([1., 0.]))
    return s


def trials(whales, n, rng, eff=0., eff_noise=0., spread=0., slow=False, early=False, single=False, draws=1000):
    """made-up experiments: starts put at ordinary moments of the real records"""
    o = Ordinary(whales)
    clean = blank(whales)
    win = {k: {t: window(clean[k]["step"], t) for t in o.t[k]} for k in whales}
    count = dict(moved=0, specific=0, both=0, no=0, naive=0)
    names = [k for k in whales if "PW" in whales[k]["starts"]]
    allsteps = np.concatenate([np.hypot(*c["step"].T) for c in clean.values()])
    allsteps = allsteps[~np.isnan(allsteps)] * KMS
    for _ in range(n):
        steps, pw, noise = {}, {}, {}
        hero = rng.choice(names)
        for k in names:
            t = np.array(o.t[k])
            pool = t
            if slow:      # sounds start only when the whale has just been slow
                v = np.array([win[k][i][0] for i in t])
                pool = t[v <= np.quantile(v, 1 / 3)]
            s = clean[k]["step"]
            a = rng.choice(pool)
            e = max(0, rng.normal(eff, spread)) if eff else 0.
            if single:
                e = 3. if k == hero else 0.
            s2 = push(s, a - W, e, 2 * W) if early else push(s, a, e)
            pw[k] = a
            if "Noise" in whales[k]["starts"]:
                far = pool[np.abs(pool - a) >= 2 * W]
                far = far if len(far) else pool[pool != a]
                b = rng.choice(far)
                eb = max(0, rng.normal(eff_noise, spread)) if eff_noise else 0.
                s2 = push(s2, b, eb)
                noise[k] = b
            steps[k] = s2
        r = judge(o, steps, pw, noise, rng, draws)
        count["moved"] += r["moved"]
        count["specific"] += r["specific"]
        count["both"] += r["moved"] and r["specific"]
        count["no"] += r["verdict"] == "no"
        x = np.concatenate([np.hypot(*steps[k][pw[k]:pw[k] + W].T) for k in names]) * KMS
        z = (x.mean() - allsteps.mean()) / (x.std(ddof=1) / np.sqrt(len(x)))
        count["naive"] += abs(z) > 1.96
    return {k: v / n for k, v in count.items()}


def gee(y, X, ids):
    b = np.linalg.solve(X.T @ X, X.T @ y)
    e = y - X @ b
    U = [X[ids == i].T @ e[ids == i] for i in np.unique(ids)]
    A = np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(A @ sum(np.outer(u, u) for u in U) @ A))
    return b, se


def react_design(rows):
    rows = [r for r in rows if r["Stimuli"] != "Upsweep"]
    X = np.array([[1, r["Stimuli"] == "PW", r["Order"] == "#2"] for r in rows], float)
    return rows, X, np.array([r["ID"] for r in rows])


def calibrate(folder):
    whales = load(folder)
    o = Ordinary(whales)
    print("weights of made-good and path speed before", o.b.round(3), "spread left", round(o.pool.std(), 3), "m/s")
    for k, w in whales.items():
        print(k, "rows", len(w["step"]) + 1, w["starts"], "ordinary windows", len(o.t[k]),
              "made good %.2f" % o.mean[k][2], "spread left %.2f" % o.res[k].std())
    rng = np.random.default_rng(20261224)
    plans = [("nothing", {}), ("nothing, sounds start when slow", dict(slow=True))]
    plans += [(f"pilot +{e}, noise 0, spread {s}", dict(eff=e, spread=s)) for e in (.3, .5, .7, 1.0, 1.2) for s in (0, .6)]
    plans += [(f"any sound +{e}, spread {s}", dict(eff=e, eff_noise=e, spread=s)) for e in (.7, 1.2) for s in (0, .6)]
    plans += [("+1.0 begun 15 min before the sound", dict(eff=1., early=True)), ("one whale +3, others 0", dict(single=True))]
    print("share of made-up experiments: moved | pilot over noise | both | no | plain 24-step test")
    for name, kw in plans:
        c = trials(whales, 1000, rng, **kw)
        print(f"{name:40s}", " ".join(f"{c[x]:.3f}" for x in ("moved", "specific", "both", "no", "naive")), flush=True)
    rows, X, ids = react_design(read(folder, REACT))      # design only; the scores are not used here
    hit = []
    for sd in (0., 1.):
        bad = 0
        for _ in range(5000):
            y = rng.normal(size=len(rows)) + sd * np.array([dict(zip(np.unique(ids), rng.normal(size=8)))[i] for i in ids])
            b, se = gee(y, X, ids)
            bad += abs(b[1] / se[1]) > 1.96
        hit.append(bad / 5000)
    print("published kind of test (stimulus + order), no effect: false yes %.3f, %.3f" % tuple(hit), "without / with whale differences")


def score(folder):
    whales = load(folder)
    o = Ordinary(whales)
    rng = np.random.default_rng(1)
    steps = {k: w["step"] for k, w in whales.items()}
    pw = {k: w["starts"]["PW"] for k, w in whales.items()}
    noise = {k: w["starts"]["Noise"] for k, w in whales.items() if "Noise" in w["starts"]}
    r = judge(o, steps, pw, noise, rng, 200000)
    show = lambda q: "%+.2f m/s, p %.4f, 95%% %+.2f to %+.2f, n %d" % (q[0], q[1], q[2][0], q[2][1], q[3])
    print("VERDICT:", r["verdict"], "| moved", r["moved"], "| pilot over noise", r["specific"])
    print("main", show(r["main"]))
    for k in pw:
        q = window(steps[k], pw[k])
        print(" ", k, "before %.2f during %.2f (path %.2f -> %.2f) excess %+.2f" % (q[0], q[2], q[1], q[3], r["excess"][k]),
              "share of own ordinary windows at least this high %.3f" % np.mean(o.res[k] >= r["excess"][k]),
              "| noise %s" % ("%+.2f" % r["excess_noise"][k] if k in noise else "none"))
    e = np.array(list(r["excess"].values()))
    print("whale-to-whale 95%% (t, 7 df): %+.2f to %+.2f" % tuple(e.mean() + s * 2.365 * e.std(ddof=1) / 8 ** .5 for s in (-1, 1)))
    for k, q in r["drop"].items():
        print("  without", k, show(q))
    for k in ("strong_tracks", "earlier", "later", "mirror"):
        print(k, show(r[k]))
    print("pilot minus noise", show(r["pair"]), {k: round(v, 2) for k, v in r["dif"].items()}, "t %.2f" % r["pair_t"])
    e = np.array(list(r["dif"].values()))
    print("whale-to-whale 95%% (t, 4 df): %+.2f to %+.2f" % tuple(e.mean() + s * 2.776 * e.std(ddof=1) / 5 ** .5 for s in (-1, 1)))
    print("5-minute blocks: made-good speed along the way, mean over whales, minus what is usual after the same 15 min before")
    for kind, st in (("PW", pw), ("Noise", noise)):
        for lag in range(0, 6):
            obs, null = [], []
            for k, t in st.items():
                if t + lag >= len(steps[k]) or np.isnan(steps[k][t - W:t + lag + 1]).any():
                    continue
                f, v = block(o, whales, k, lag)
                obs.append(np.hypot(*steps[k][t + lag]) * KMS - f(window2(steps[k], t)))
                null.append(rng.choice(v, 20000))
            n0 = np.mean(null, 0)
            print("  %s block %d (%d-%d min): %+.2f m/s, p %.4f, n %d, above zero in %d" %
                  (kind, lag + 1, lag * 5, lag * 5 + 5, np.mean(obs), p_two(np.mean(obs), n0), len(obs), sum(x > 0 for x in obs)), np.round(obs, 2))
    rows, X, ids = react_design(read(folder, REACT))
    y = np.array([float(q["MovRS"]) for q in rows])
    b, se = gee(y, X, ids)
    print("published direction score: pilot mean %.1f, noise mean %.1f; coefficients" % (y[X[:, 1] == 1].mean(), y[X[:, 1] == 0].mean()), b.round(1), "se", se.round(1))
    pairs = [(y[(ids == k) & (X[:, 1] == 1)][0] - y[(ids == k) & (X[:, 1] == 0)][0]) for k in noise]
    flips = [abs(np.dot(s, pairs)) for s in itertools.product((-1, 1), repeat=5)]
    print("pairs", np.round(pairs, 1), "mean %.1f, exact swap p %.3f" % (np.mean(pairs), np.mean(np.array(flips) >= abs(sum(pairs)) - 1e-9)))


def window2(step, t):
    v = step[t - W:t]
    return np.hypot(*v.sum(0)) / W * KMS, np.hypot(v[:, 0], v[:, 1]).mean() * KMS


_cache = {}
def block(o, whales, k, lag):
    """expected speed in one later 5-minute step given the 15 minutes before, and the ordinary leftovers of whale k"""
    if (id(o), lag) not in _cache:
        data = {}
        for j, w in blank(whales).items():
            s = w["step"]
            q = [(*window2(s, t), np.hypot(*s[t + lag]) * KMS) for t in range(W, len(s) - lag) if not np.isnan(s[t - W:t + lag + 1]).any()]
            data[j] = np.array(q) if q else np.empty((0, 3))
        z = np.concatenate([a - a.mean(0) for a in data.values() if len(a)])
        b = np.linalg.lstsq(z[:, :2], z[:, 2], rcond=None)[0]
        res = {j: (a - a.mean(0))[:, 2] - (a - a.mean(0))[:, :2] @ b for j, a in data.items() if len(a)}
        _cache[(id(o), lag)] = (data, b, res)
    data, b, res = _cache[(id(o), lag)]
    a = data[k] if len(data[k]) else np.concatenate(list(data.values()))
    m = a.mean(0)
    left = res.get(k, np.empty(0))
    return (lambda q: m[2] + (np.array(q) - m[:2]) @ b), (left if len(left) >= FEW else np.concatenate(list(res.values())))


def made_up(rng, eff):
    """eight invented whales with slow drifting speed and heading"""
    out = {}
    for i in range(8):
        n = 200
        v, h = np.zeros(n), np.zeros(n)
        for t in range(1, n):
            v[t] = .85 * v[t - 1] + rng.normal(0, .3)
            h[t] = h[t - 1] + rng.normal(0, .5)
        s = (np.exp(v - .3) / KMS)[:, None] * np.c_[np.cos(h), np.sin(h)]
        st = dict(PW=30, Noise=60) if i < 5 else dict(PW=30)
        out["w%d" % i] = dict(step=push(s, 30, eff), starts=st)
    return out


def selftest():
    rng = np.random.default_rng(7)
    for eff in (0., 1.5):
        n = 0
        for _ in range(200):
            w = made_up(rng, eff)
            r = judge(Ordinary(w), {k: q["step"] for k, q in w.items()}, {k: 30 for k in w},
                      {k: 60 for k in w if "Noise" in w[k]["starts"]}, rng, 1000)
            n += r["moved"]
        print("invented whales, added speed", eff, "-> moved in", n / 200)


if __name__ == "__main__":
    selftest() if sys.argv[1] == "selftest" else {"calibrate": calibrate, "score": score}[sys.argv[1]](sys.argv[2])
