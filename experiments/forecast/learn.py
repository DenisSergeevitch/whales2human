"""Does a learner that may bend, combine and choose find more in the other whales than a straight line did? See learn-plan.md.

    python3 learn.py development     every week foretold by a learner of the other weeks, and planted reactions
    python3 learn.py test            the planned score, once: every other season or place foretold by a learner of all the rest

Two learners of the same shape see the whale's own past. One also sees the other whales of the recording. The second sees whales of
another day in their place, so it has as many numbers to get lost in. What the true companions are worth is the difference.
A third sees whales heard 20 to 90 minutes earlier, to tell the moment from the hour."""
import sys

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

import forecast as F

SHAPE = dict(learning_rate=.05, max_iter=80, max_leaf_nodes=6, min_samples_leaf=60, l2_regularization=10.0)
SEEDS = 10
KINDS = {"depth": ("depth", "rate", "side"), "side": ("side", "depth", "rate"), "rate": ("rate", "depth", "side"), "pace": ("pace",)}


def past(v, m):
    """last minute, the one before, mean of everything so far, slope of the last four minutes"""
    with np.errstate(all="ignore"):
        one, two = v[:, m - 1], v[:, m - 2] if m > 1 else np.full(len(v), np.nan)
        s = v[:, max(0, m - 4):m]
        n = np.isfinite(s).sum(1)
        t = np.where(np.isfinite(s), np.arange(s.shape[1]), np.nan)
        dt = t - np.where(n, np.nansum(t, 1) / np.maximum(n, 1), np.nan)[:, None]
        slope = np.where(n > 1, np.nansum(dt * np.nan_to_num(s), 1) / np.maximum(np.nansum(dt ** 2, 1), 1e-9), np.nan)
        a = v[:, :m]
        k = np.isfinite(a).sum(1)
        return np.stack([one, two, np.where(k, np.nansum(a, 1) / np.maximum(k, 1), np.nan), slope], 1)


def cases(kind, names, plant=None):
    """one row per whale and minute: what comes, the own past, the companions and the strangers in their place"""
    rows = []
    for name in names:
        tab = [F.table(k, name) for k in KINDS[kind]]
        v0, b, _, rec, site = tab[0]
        hour = F.stamp(rec)
        V = [t[0] for t in tab]
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for n, k in enumerate(KINDS[kind]):
                if k in ("depth", "pace"):
                    V[n] = V[n] - F.usual(V[n], hour, rec, site)[:, None]
            if kind == "pace":
                V[0] = np.clip(V[0], -F.CUT, F.CUT)
            mid = np.nanmedian(b, 1)
            nxt, last = F.window(V[0], 1, 2), F.window(V[0], -2, -1)
        day = np.array([s + r.split(".")[1][:8] for s, r in zip(site, rec)])
        P = {m: np.concatenate([past(v, m) for v in V], 1) for m in range(1, 28)}
        rng = np.random.default_rng(2)
        for s in np.unique(site):
            S = np.flatnonzero(site == s)
            for i in S:
                here = S[(rec[S] == rec[i]) & (S != i) & (abs(F.turn(mid[S] - mid[i])) >= F.APART)]
                if not len(here):
                    continue
                other = np.unique(rec[S[abs(hour[S] - hour[i]) >= 72]])
                strange = S[rec[S] == rng.choice(other)] if len(other) else here[:0]
                back = hour[i] - hour[S]
                before = np.unique(rec[S[(back >= F.HOUR[0]) & (back <= F.HOUR[1])]])
                earlier = S[rec[S] == rng.choice(before)] if len(before) else here[:0]
                for m in range(1, 28):
                    if not (np.isfinite(nxt[i, m]) and np.isfinite(last[i, m])):
                        continue
                    got = []
                    for group in (here, strange, earlier):
                        g = group[np.isfinite(last[group, m])]
                        if not len(g):
                            got.append(None)
                            continue
                        a = abs(F.turn(mid[g] - mid[i]))
                        p = P[m][g].copy()
                        if kind == "side":                                    # speed across, turned into the direction in which whale i would show it
                            p[:, :4] *= np.cos(np.radians(mid[g] - mid[i]))[:, None]
                        near = p[np.argmin(a)]
                        n = np.isfinite(p).sum(0)
                        mean = np.where(n, np.nansum(p, 0) / np.maximum(n, 1), np.nan)
                        got.append(np.r_[near, mean, near - P[m][i], a.min(), len(g)])
                    if got[0] is None or got[1] is None:
                        continue
                    y = nxt[i, m]
                    w = len(V) * 4
                    gap = got[0][0] - P[m][i][0]
                    if plant and np.isfinite(gap):
                        size, rule = plant
                        y = y + size * gap * {"always": 1, "close": got[0][3 * w] < 40, "above": gap > 0}[rule]
                    rows.append((name, rec[i], day[i], hour[i], y, last[i, m], np.r_[P[m][i], m], got[0], got[1], got[2] if got[2] is not None else np.full(len(got[0]), np.nan)))
    k = "name rec day hour y last own true strange earlier".split()
    c = {a: np.array(x) for a, x in zip(k, zip(*rows))}
    c["share"] = np.ones(len(c["y"]))
    return c


def line(c):
    """straight line in the own past, the start of every learner"""
    return np.c_[np.nan_to_num(c["own"]), c["last"]]


def learn(tr, te, what):
    """straight line in the own past, then trees on what is left"""
    w = F.weights(tr)
    w = w / w.mean()
    X = line(tr)
    b = np.linalg.solve((X * w[:, None]).T @ X + 1e-3 * len(X) * np.diag(X.var(0) + 1e-9), (X * w[:, None]).T @ tr["y"])
    base, left = line(te) @ b, tr["y"] - X @ b
    if what == "line":
        return base
    see = lambda c: c["own"] if what == "own" else np.c_[c["own"], c[what]]
    out = np.zeros(len(te["y"]))
    rng = np.random.default_rng(3)
    g = np.unique(tr["rec"], return_inverse=True)[1]
    for n in range(SEEDS):                                                    # every learner on recordings drawn anew, the mean of all
        draw = np.bincount(rng.integers(g.max() + 1, size=g.max() + 1), minlength=g.max() + 1)[g]
        k = draw > 0
        out += HistGradientBoostingRegressor(random_state=n, early_stopping=False, **SHAPE).fit(see(tr)[k], left[k], (w * draw)[k]).predict(see(te)) / SEEDS
    return base + out


LEARNERS = ("line", "own", "true", "strange", "earlier")


def seasons(c, new):
    """every set of new foretold by a learner of all other sets"""
    out = {w: np.full(len(c["y"]), np.nan) for w in LEARNERS}
    for n in new:
        k = c["name"] == n
        tr, te = ({a: x[q] for a, x in c.items()} for q in (~k, k))
        for w in LEARNERS:
            out[w][k] = learn(tr, te, w)
    return out


def cross(c):
    week = np.array([f"{a} {int(h // 168)}" for a, h in zip(c["name"], c["hour"])])
    u = np.unique(week)
    fold = np.random.default_rng(4).permutation(len(u)) % 8
    fold = fold[np.searchsorted(u, week)]
    out = {w: np.zeros(len(week)) for w in LEARNERS}
    for f in range(8):
        k = fold == f
        tr, te = ({a: x[q] for a, x in c.items()} for q in (~k, k))
        for w in out:
            out[w][k] = learn(tr, te, w)
    return out


def more(c, a, b, k=None, reps=4000):
    """how much more of the squared error a takes away than b, with 95 and 99% intervals, whole days drawn"""
    k = np.ones(len(c["y"]), bool) if k is None else k
    w = F.weights({n: x[k] for n, x in c.items()})
    y, a, b = c["y"][k], a[k], b[k]
    g = np.unique(c["day"][k], return_inverse=True)[1]
    d, n = np.bincount(g, w * ((y - b) ** 2 - (y - a) ** 2)), np.bincount(g, w * y ** 2)
    r = np.random.default_rng(0).integers(len(n), size=(reps, len(n)))
    v = 100 * d[r].sum(1) / n[r].sum(1)
    q = np.percentile(v, [2.5, 97.5, .5, 99.5])
    return f"{100 * d.sum() / n.sum():+5.1f}% ({q[0]:+.1f} to {q[1]:+.1f}, 99%: {q[2]:+.1f} to {q[3]:+.1f}), {k.sum()} forecasts, {len(n)} days"


def report(c, g):
    z = np.zeros(len(c["y"]))
    print("  own past, straight line                 ", more(c, g["line"], z))
    print("  own past, learner                       ", more(c, g["own"], z))
    print("  COMPANIONS AGAINST STRANGERS            ", more(c, g["true"], g["strange"]))
    print("  companions against nobody               ", more(c, g["true"], g["own"]))
    k = np.isfinite(c["earlier"]).any(1)
    print("  whales of the hour against strangers    ", more(c, g["earlier"], g["strange"], k))
    print("  companions against whales of the hour   ", more(c, g["true"], g["earlier"], k))


if __name__ == "__main__":
    for kind in KINDS:
        dev = F.FILES["development"][kind == "pace"]
        c = cases(kind, dev)
        print(f"{kind.upper()}: {len(c['y'])} forecasts of {len(set(c['rec']))} recordings to learn from")
        if sys.argv[1] == "development":
            report(c, cross(c))
            for size, rule in ((.2, "always"), (.4, "close"), (.4, "above")):
                d = cases(kind, dev, (size, rule))
                g = cross(d)
                print(f"  planted {size:.0%} of the gap, {rule:12s}     ", more(d, g["true"], g["strange"]))
        else:
            new = F.FILES["test"][kind == "pace"]
            c = cases(kind, dev + new)
            k = np.isin(c["name"], new)
            g = seasons(c, new)
            report({a: x[k] for a, x in c.items()}, {w: x[k] for w, x in g.items()})
            for n in new:
                q = c["name"] == n
                print(f"  companions against strangers, {n:12s}", more(c, g["true"], g["strange"], q))
