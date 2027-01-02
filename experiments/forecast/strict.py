"""The forecasts of forecast.py and learn.py with stricter time windows. Some inputs still use full tracks. After the score and after review.

    python3 strict.py line       straight lines, strict step by step
    python3 strict.py learn      the learner, strict

@siriusfreak found that the frozen programs use three things a forecaster would not have:
1. The bearing. Whether two whales are 15 degrees apart was decided by the whole track, and the speed of another whale was turned to the bearing of the
   foretold minutes. Here the lookup uses the last two minutes. For pace, both cells repeat the track mean.
2. What is usual came from whales of recordings that began before. Here their tracks must also have ended before.
3. The distance. minutes.py leaves out whales whose whole track is on average more than 3.5 km away, and for the sideways speed whales more than 3.5 km away
   in three minutes around. Here the distance in the last two minutes counts, for both whales.
The historical pace output label "bearings of the last two minutes" describes the lookup only.
See ../pace-bearing-scope/README.md for the coverage audit.
What stays: the depth uses a straight line through the distances of the whole track, see depth_checks.py of ../adeon."""
import csv
import gzip
import sys
import warnings

import numpy as np

import forecast as F

FAR = 3500.0
warnings.simplefilter("ignore")


def ranges(name, shape):
    out, key = np.full(shape, np.nan), {}
    for x in csv.DictReader(gzip.open(F.HERE / f"{name}.csv.gz", "rt")):
        i = key.setdefault((x["recording"], x["whale"]), len(key))
        if int(x["minute"]) < 30:
            out[i, int(x["minute"])] = float(x["range"])
    return out


def usual(v, hour, rec, site):
    """as forecast.usual, of whales whose track had ended"""
    own = np.nanmean(v, 1)
    end = hour + np.array([(np.flatnonzero(np.isfinite(x))[-1] + 1) / 60 if np.isfinite(x).any() else 99 for x in v])
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        k = (site == site[i]) & (rec != rec[i]) & (end <= hour[i] + 1e-6) & (hour >= hour[i] - F.SEASON) & np.isfinite(own)
        if k.sum() >= F.FEW:
            out[i] = own[k].mean()
    return out


def cases(kind, names, ended=True, near=True, full=False):
    out = []
    for name in names:
        v, b, _, rec, site = F.table(kind, name)
        hour = F.stamp(rec)
        if kind in ("pace", "depth"):
            v = v - (usual if ended else F.usual)(v, hour, rec, site)[:, None]
        if kind == "pace":
            v = np.clip(v, -F.CUT, F.CUT)
        past, nxt, bp = F.window(v, -2, -1), F.window(v, 1, 2), F.window(b, -2, -1)
        if full:                                                              # both minutes of both windows
            ok = np.isfinite(np.pad(v, ((0, 0), (2, 2)), constant_values=np.nan))
            past = np.where(ok[:, :-4] & ok[:, 1:-3], past, np.nan)
            nxt = np.where(ok[:, 3:-1] & ok[:, 4:], nxt, np.nan)
        if near and kind != "pace":
            past = np.where(F.window(ranges(name, v.shape), -2, -1) <= FAR, past, np.nan)
        day = np.array([s + r.split(".")[1][:8] for s, r in zip(site, rec)])
        for r in np.unique(rec):
            S = np.flatnonzero(rec == r)
            for i in S:
                for m in np.flatnonzero(np.isfinite(past[i]) & np.isfinite(nxt[i])):
                    J = S[(S != i) & np.isfinite(past[S, m])]
                    a = F.turn(bp[J, m] - bp[i, m])
                    J, a = J[abs(a) >= F.APART], a[abs(a) >= F.APART]
                    for j, q in zip(J, a):
                        out.append((name, r, day[i], hour[i], i, m, 1 / len(J), nxt[i, m], past[j, m] * (np.cos(np.radians(q)) if kind == "side" else 1), past[i, m]))
    return {a: np.array(x) for a, x in zip("name rec day hour whale minute share y another own".split(), zip(*out))}


def straight():
    for kind in ("depth", "side", "rate", "pace"):
        print(kind.upper())
        steps = [("bearings of the last two minutes", dict(ended=False, near=False)), ("and usual from ended tracks", dict(near=False))]
        if kind != "pace":
            steps.append(("and 3.5 km in the last two minutes", {}))
        steps.append(("and both minutes of each window", dict(full=True)))
        for lab, how in steps:
            dev, c = (cases(kind, F.FILES[s][kind == "pace"], **how) for s in ("development", "test"))
            w = F.weights(c)
            guess = {who: F.design(c, who) @ F.fit(dev, who, F.weights(dev)) for who in ("another whale", "its own", F.BOTH)}
            F.say(lab + ": tells", F.skill(c, guess["another whale"], w))
            F.say("    adds to its own", F.skill(c, guess[F.BOTH], w, other=guess["its own"]))


def learner():
    import learn as L

    window, table, plain = F.window, F.table, F.usual
    F.usual = usual
    # The minute lookup still returns the whole-track bearing for pace.
    def of(kind, names, plant=None):
        rows = []
        for name in names:
            tab = [table(k, name) for k in L.KINDS[kind]]
            v0, b, _, rec, site = tab[0]
            hour, V = F.stamp(rec), [t[0] for t in tab]
            for n, k in enumerate(L.KINDS[kind]):
                if k in ("depth", "pace"):
                    V[n] = V[n] - usual(V[n], hour, rec, site)[:, None]
            if kind == "pace":
                V[0] = np.clip(V[0], -F.CUT, F.CUT)
            nxt, last, bp = window(V[0], 1, 2), window(V[0], -2, -1), window(b, -2, -1)
            if kind != "pace":
                last = np.where(window(ranges(name, b.shape), -2, -1) <= FAR, last, np.nan)
            day = np.array([s + r.split(".")[1][:8] for s, r in zip(site, rec)])
            P = {m: np.concatenate([L.past(v, m) for v in V], 1) for m in range(1, 28)}
            rng = np.random.default_rng(2)
            for s in np.unique(site):
                S = np.flatnonzero(site == s)
                for i in S:
                    here = S[(rec[S] == rec[i]) & (S != i)]
                    other = np.unique(rec[S[abs(hour[S] - hour[i]) >= 72]])
                    if not len(here) or not len(other):
                        continue
                    strange = S[rec[S] == rng.choice(other)]
                    for m in range(1, 28):
                        if not (np.isfinite(nxt[i, m]) and np.isfinite(last[i, m])):
                            continue
                        got = []
                        for group in (here, strange):
                            g = group[np.isfinite(last[group, m])]
                            q = F.turn(bp[g, m] - bp[i, m])
                            if group is here:
                                g, q = g[abs(q) >= F.APART], q[abs(q) >= F.APART]
                            if not len(g):
                                break
                            p = P[m][g].copy()
                            if kind == "side":
                                p[:, :4] *= np.cos(np.radians(q))[:, None]
                            near = p[np.argmin(abs(q))]
                            n = np.isfinite(p).sum(0)
                            got.append(np.r_[near, np.where(n, np.nansum(p, 0) / np.maximum(n, 1), np.nan), near - P[m][i], abs(q).min(), len(g)])
                        if len(got) < 2:
                            continue
                        rows.append((name, rec[i], day[i], hour[i], nxt[i, m], last[i, m], np.r_[P[m][i], m], *got))
        c = {a: np.array(x) for a, x in zip("name rec day hour y last own true strange".split(), zip(*rows))}
        return dict(c, share=np.ones(len(c["y"])))

    L.LEARNERS = ("line", "own", "true", "strange")
    for kind in L.KINDS:
        dev, new = F.FILES["development"][kind == "pace"], F.FILES["test"][kind == "pace"]
        c = of(kind, dev + new)
        k = np.isin(c["name"], new)
        g = L.seasons(c, new)
        print(kind.upper(), "companions against strangers", L.more({a: x[k] for a, x in c.items()}, g["true"][k], g["strange"][k]), flush=True)


if __name__ == "__main__":
    straight() if sys.argv[1] == "line" else learner()
