"""The learner of T-2331 and a whale that follows its companion all the time. See plan.md.

    python3 learner.py check depth|pace     the rows are those of ../forecast/learn.py, without a plant and with the published one
    python3 learner.py score depth|pace     the planned score, once: published plant and steady follower, development seasons

Seeds, strangers, folds, shape and score are those of learn.py. Only the planted whale is another one."""
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "forecast"))
import forecast as F                                                        # noqa: E402
import learn as L                                                           # noqa: E402

import follow as W                                                          # noqa: E402

SPAN = 2.5                                                                  # minutes from m-1 to the middle of m+1, m+2
FOUND = {"depth": 0.1, "pace": 1.0}                                         # upper ends of companions against strangers in the test seasons
PLANTS = ((.2, "always"), (.4, "close"), (.4, "above"))


HELD = False                                                                # after the score: follow a silent companion to its last value


def steady(lines, angle, share, rule):
    """what following adds to every minute of a whale. lines: own value, then those of its companions, filled between measured minutes.
    The nearest companion that can be followed in a minute is followed"""
    x, C = lines[0], [W.hold(c) for c in lines[1:]] if HELD else lines[1:]
    rate, u, now = W.per_minute(share, SPAN), np.zeros(len(x)), 0.0
    for m in range(len(x)):
        u[m] = now
        k = [n for n in range(len(C)) if np.isfinite(C[n][m])]
        if not k or not np.isfinite(x[m]):
            continue
        n = min(k, key=lambda q: angle[q])
        gap = C[n][m] - x[m] - now
        if rule == "always" or rule == "close" and angle[n] < 40 or rule == "above" and gap > 0:
            now += rate * gap
    return u


def cases(kind, names, plant=None, how="published", seed=2):
    """learn.cases with one change (and another seed for the strangers, if asked): with how="steady" the planted whale has followed since the first minute, in all that is known of it"""
    rows = []
    for name in names:
        tab = [F.table(k, name) for k in L.KINDS[kind]]
        v0, b, _, rec, site = tab[0]
        hour, V = F.stamp(rec), [t[0] for t in tab]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            V[0] = V[0] - F.usual(V[0], hour, rec, site)[:, None]
            if kind == "pace":
                V[0] = np.clip(V[0], -F.CUT, F.CUT)
            mid = np.nanmedian(b, 1)
            nxt, last = F.window(V[0], 1, 2), F.window(V[0], -2, -1)
        day = np.array([s + r.split(".")[1][:8] for s, r in zip(site, rec)])
        P = {m: np.concatenate([L.past(v, m) for v in V], 1) for m in range(1, 28)}
        rng, again = np.random.default_rng(seed), np.random.default_rng(12)
        for s in np.unique(site):
            S = np.flatnonzero(site == s)
            for i in S:
                here = S[(rec[S] == rec[i]) & (S != i) & (abs(F.turn(mid[S] - mid[i])) >= F.APART)]
                if not len(here):
                    continue
                other = np.unique(rec[S[abs(hour[S] - hour[i]) >= 72]])
                strange = S[rec[S] == rng.choice(other)] if len(other) else here[:0]
                F.draw(rng, again, hour[i] - hour[S], lambda k: np.unique(rec[S[k]]))      # keeps the draws of learn.py in step
                mine, came, before = {m: P[m][i] for m in P}, nxt[i], last[i]
                if plant and how in ("steady", "full") and np.isfinite(V[0][i]).any():
                    see = [j for j in here if np.isfinite(V[0][j]).any()]
                    u = steady([W.fill(V[0][i])] + [W.fill(V[0][j]) for j in see], abs(F.turn(mid[see] - mid[i])), *plant)
                    own = [V[0][i] + u] + [v[i] for v in V[1:]]
                    if kind == "depth":                                                    # m/s, the next one is the speed up or down
                        own[1] = own[1] + np.gradient(u) / 60
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        mine = {m: np.concatenate([L.past(v[None], m) for v in own], 1)[0] for m in P}
                        came, before = F.window(own[0][None], 1, 2)[0], F.window(own[0][None], -2, -1)[0]
                for m in range(1, 28):
                    if not (np.isfinite(nxt[i, m]) and np.isfinite(last[i, m])):
                        continue
                    got = []
                    for group in (here, strange):
                        g = group[np.isfinite(last[group, m])]
                        if not len(g):
                            break
                        a, p = abs(F.turn(mid[g] - mid[i])), P[m][g]
                        near = p[np.argmin(a)]
                        n = np.isfinite(p).sum(0)
                        got.append(np.r_[near, np.where(n, np.nansum(p, 0) / np.maximum(n, 1), np.nan), near - mine[m], a.min(), len(g)])
                    if len(got) < 2:
                        continue
                    y, gap = came[m], got[0][0] - mine[m][0]
                    if plant and how == "full":                                            # own past as steady, then the whole share as published
                        y = nxt[i, m] + before[m] - last[i, m]
                    if plant and how in ("published", "full") and np.isfinite(gap):
                        y = y + plant[0] * gap * {"always": 1, "close": got[0][3 * len(V) * 4] < 40, "above": gap > 0}[plant[1]]
                    rows.append((name, rec[i], day[i], hour[i], y, before[m], np.r_[mine[m], m], got[0], got[1]))
    c = {a: np.array(x) for a, x in zip("name rec day hour y last own true strange".split(), zip(*rows))}
    c["share"] = np.ones(len(c["y"]))
    return c


def cross(c):
    """learn.cross for the two learners that are compared"""
    week = np.array([f"{a} {int(h // 168)}" for a, h in zip(c["name"], c["hour"])])
    u = np.unique(week)
    fold = (np.random.default_rng(4).permutation(len(u)) % 8)[np.searchsorted(u, week)]
    out = {w: np.zeros(len(week)) for w in ("true", "strange")}
    for f in range(8):
        k = fold == f
        tr, te = ({a: x[q] for a, x in c.items()} for q in (~k, k))
        for w in out:
            out[w][k] = L.learn(tr, te, w)
    return out


if __name__ == "__main__":
    kind = sys.argv[2]
    dev = F.FILES["development"][kind == "pace"]
    if sys.argv[1] == "check":
        for plant in (None, *PLANTS):
            a, b, z = L.cases(kind, dev, plant), cases(kind, dev, plant), cases(kind, dev, plant and (0.0, plant[1]), "steady")
            print(kind, plant, len(a["y"]), "rows, the same:", all(np.array_equal(a[k], b[k], equal_nan=a[k].dtype.kind == "f") for k in b),
                  "| steady with 0%, the same as no plant:", all(np.allclose(z[k], L0[k], equal_nan=True) for k in ("y", "own", "true", "strange")) if plant else "")
            L0 = a if plant is None else L0
    else:
        print(f"{kind.upper()}: in the test seasons companions beat strangers by at most {FOUND[kind]}%")
        for how in ("published", "steady"):
            for plant in PLANTS:
                c = cases(kind, dev, plant, how)
                g = cross(c)
                text = L.more(c, g["true"], g["strange"])
                v = [float(x) for x in (text.split("%")[0], text.split("(")[1].split(" to ")[0], text.split(" to ")[1].split(",")[0])]
                print(f"  {how:10s} {plant[0]:.0%} of the gap, {plant[1]:7s} {W.grade(v, FOUND[kind]):18s} {text}", flush=True)
