"""Independent recount of plan.md ("The steady follower"), development season 2018-2019. Written by a fresh agent of the same model from the plan
and the tables. It had not seen follow.py, learner.py or any of our numbers for the steady follower.

    python recount.py lines | speed | learner | readings | why

Straight lines: everything written here, nothing imported from the published programs.
Learner: learn(), past(), more() of ../forecast/learn.py; the rows and the planted whales are written here."""
import csv, gzip, sys, warnings
from collections import defaultdict
from pathlib import Path
import numpy as np

warnings.simplefilter("ignore", RuntimeWarning)
HERE = Path(__file__).resolve().parent
NAME, T = "2018-2019", 30
nan = np.nan


# ---------- reading ----------
def wrap(a):
    return (a + 180) % 360 - 180


def straighten(b):
    """cut the circle in the widest hole so that plain means of one track are right"""
    b = b.copy()
    k = np.isfinite(b)
    if k.any() and np.ptp(b[k]) > 180:
        s = np.sort(b[k] % 360)
        hole = np.diff(np.r_[s, s[0] + 360])
        n = int(hole.argmax())
        start = s[(n + 1) % len(s)]
        b[k] = start + (b[k] - start) % 360
    return b


class Season:
    def __init__(self, name=NAME):
        rows = list(csv.DictReader(gzip.open(HERE.parent / "forecast" / f"{name}.csv.gz", "rt")))
        ids = {}
        for r in rows:
            ids.setdefault((r["recording"], r["whale"]), len(ids))
        n = len(ids)
        self.raw = {k: np.full((n, T), nan) for k in ("depth", "rate", "side", "bearing")}
        place = [None] * n
        for r in rows:
            i, m = ids[r["recording"], r["whale"]], int(r["minute"])
            place[i] = r["site"] + r["recording"].split(".")[0]
            for k in self.raw:
                if r[k] != "" and m < T:
                    self.raw[k][i, m] = float(r[k])
        self.n, self.place, self.rec = n, np.array(place), np.array([k[0] for k in ids])
        s = [k[0].split(".")[1] for k in ids]
        t = np.array([f"{a[:4]}-{a[4:6]}-{a[6:8]}T{a[9:11]}:{a[11:13]}:{a[13:15]}" for a in s], "datetime64[s]")
        self.hour = (t - np.datetime64("2017-01-01")) / np.timedelta64(1, "h")
        self.day = np.array([p + a[:8] for p, a in zip(place, s)])
        self.week = np.array([int(h // 168) for h in self.hour])
        self.allb = np.array([straighten(b) for b in self.raw["bearing"]])

    def usual(self, v):
        mean, out = np.nanmean(v, 1), np.full(self.n, nan)
        for i in range(self.n):
            back = self.hour[i] - self.hour
            k = (self.place == self.place[i]) & (back > 1e-6) & (back <= 720) & np.isfinite(mean)
            if k.sum() >= 5:
                out[i] = mean[k].mean()
        return out

    def get(self, kind):
        """values (depth less usual), bearings where this kind is measured, middle bearing"""
        v = self.raw[kind].copy()
        b = np.array([straighten(x) for x in np.where(np.isfinite(v), self.raw["bearing"], nan)])
        if kind == "depth":
            v = v - self.usual(v)[:, None]
        return v, b, np.nanmedian(b, 1)


def two(v, a, b):
    """mean of v at minutes m+a, m+b for every m, one is enough"""
    p = np.concatenate([np.full(v.shape[:-1] + (9,), nan), v, np.full(v.shape[:-1] + (9,), nan)], -1)
    s = np.stack([p[..., 9 + a:9 + a + T], p[..., 9 + b:9 + b + T]])
    return np.nanmean(s, 0)


def straight(v):
    """line between measured minutes, nothing outside"""
    k = np.flatnonzero(np.isfinite(v))
    out = np.full(T, nan)
    if len(k):
        t = np.arange(k[0], k[-1] + 1)
        out[t] = np.interp(t, k, v[k])
    return out


# ---------- the steady follower ----------
def strength(share, minutes=3):
    return 1 - (1 - share) ** (1 / minutes)


def follow(x, z, r, lag=0):
    """u by minute. lag 0: the pull of minute t is in the value of minute t. lag 1: it shows one minute later"""
    u, now = np.zeros(T), 0.
    for t in range(T):
        if lag:
            u[t] = now
        gap = z[t] - x[t] - now
        if np.isfinite(gap):
            now += r * gap
        if not lag:
            u[t] = now
    return u


def speed_of(u, how="central"):
    """m/s that belong to u (m), by minute"""
    p = np.r_[0., u, u[-1]]
    return (p[2:] - p[:-2]) / 120 if how == "central" else (p[1:-1] - p[:-2]) / 60


# ---------- straight lines ----------
def pairs(S, kind):
    """one row per whale, companion and minute, as recorded"""
    v, b, mid = S.get(kind)
    past, nxt, bp, bn = two(v, -2, -1), two(v, 1, 2), two(b, -2, -1), two(b, 1, 2)
    R = defaultdict(list)
    for i in range(S.n):
        mates = np.flatnonzero((S.rec == S.rec[i]) & (S.place == S.place[i]) & (np.abs(wrap(mid - mid[i])) >= 15))
        mates = mates[mates != i]
        for m in range(T):
            if not (np.isfinite(past[i, m]) and np.isfinite(nxt[i, m])):
                continue
            J = mates[np.isfinite(past[mates, m])]
            for j in J:
                c = np.cos(np.radians(bp[j, m] - bn[i, m])) if kind == "side" else 1.
                for k, a in zip("i j m share y own z".split(), (i, j, m, 1 / len(J), nxt[i, m], past[i, m], past[j, m] * c)):
                    R[k].append(a)
    R = {k: np.array(a) for k, a in R.items()}
    R["rec"], R["day"], R["week"] = S.rec[R["i"]], S.day[R["i"]], S.week[R["i"]]
    g = np.unique(R["rec"], return_inverse=True)[1]
    R["w"] = R["share"] / np.bincount(g, R["share"])[g]
    R["v"], R["b"], R["mid"] = v, b, mid
    return R


def published(R, share):
    return {**R, "y": R["y"] + share * (R["z"] - R["own"])}


def offsets(S, R, kind, r, lag=0, lines=True, turned="lines", bearings="kind"):
    """u by minute for every pair that is asked"""
    L = np.array([straight(a) for a in R["v"]]) if lines else R["v"]
    b = R["b"] if bearings == "kind" else S.allb
    B = np.array([straight(a) for a in b]) if kind == "side" else None
    U = {}
    for i, j in set(zip(R["i"].tolist(), R["j"].tolist())):
        z = L[j]
        if kind == "side":
            if turned == "lines":
                z = z * np.cos(np.radians(B[j] - B[i]))
            else:                                                   # turned where measured, then a line
                z = straight(R["v"][j] * np.cos(np.radians(R["b"][j] - B[i])))
        U[i, j] = follow(L[i], z, r, lag)
    return U


def steady(S, R, kind, share, r=None, **how):
    U = offsets(S, R, kind, strength(share) if r is None else r, **how)
    out = {**R, "y": R["y"].copy(), "own": R["own"].copy(), "U": U}
    P = {}
    for n, (i, j, m) in enumerate(zip(R["i"].tolist(), R["j"].tolist(), R["m"].tolist())):
        if (i, j) not in P:
            f = R["v"][i] + U[i, j]
            P[i, j] = two(f, -2, -1), two(f, 1, 2)
        out["own"][n], out["y"][n] = P[i, j][0][m], P[i, j][1][m]
    return out


def leave_week(R, X, ridge=0.):
    out = np.full(len(R["y"]), nan)
    for k in np.unique(R["week"]):
        te = R["week"] == k
        A, y, w = X[~te], R["y"][~te], R["w"][~te]
        out[te] = X[te] @ np.linalg.solve((A.T * w) @ A + ridge * np.eye(A.shape[1]), (A.T * w) @ y)
    return out


def score(R, a, b):
    """how much more of the squared error a takes away than b, in % of that of the usual; whole days drawn"""
    g = np.unique(R["day"], return_inverse=True)[1]
    d = np.bincount(g, R["w"] * ((R["y"] - b) ** 2 - (R["y"] - a) ** 2))
    n = np.bincount(g, R["w"] * R["y"] ** 2)
    r = np.random.default_rng(0).integers(len(n), size=(4000, len(n)))
    q = np.percentile(100 * d[r].sum(1) / n[r].sum(1), [2.5, 97.5])
    return 100 * d.sum() / n.sum(), q[0], q[1], len(R["y"]), len(n)


def adds(R):
    return score(R, leave_week(R, np.c_[R["own"], R["z"]]), leave_week(R, R["own"][:, None]))


def adds_speed(S, R, how="central"):
    """the form of depth.py: own depth, own speed, own absolute depth and its bends"""
    rate, deep = two(S.raw["rate"], -2, -1), two(S.raw["depth"], -2, -1)
    v, a = rate[R["i"], R["m"]].copy(), deep[R["i"], R["m"]].copy()
    if "U" in R:
        has = np.isfinite(S.raw["depth"])
        memo = {}
        for n, (i, j, m) in enumerate(zip(R["i"].tolist(), R["j"].tolist(), R["m"].tolist())):
            u = R["U"][i, j]
            if (i, j) not in memo:
                own = lambda q: two(np.where(has[i], q, nan), -2, -1)
                memo[i, j] = own(u), own(speed_of(u, "back" if how == "back" else "central"))
            a[n] += memo[i, j][0][m]
            if how == "letter":                                     # u(m+1) - u(m-1) with the m of the forecast
                v[n] += (u[min(m + 1, T - 1)] - u[m - 1]) / 120
            elif how != "none":
                v[n] += memo[i, j][1][m]
    a = a / 500
    X = np.c_[np.ones(len(a)), R["own"], v, a, np.minimum(a, .6), a ** 2, v * a]
    assert np.isfinite(X).all()
    return score(R, leave_week(R, np.c_[X, R["z"]], 1e-9), leave_week(R, X, 1e-9))


def say(label, s):
    print(f"  {label:66s} {s[0]:+6.2f}% ({s[1]:+.2f} to {s[2]:+.2f}), {s[3]} forecasts, {s[4]} days", flush=True)


# ---------- learner ----------
def published_learner():
    sys.path.insert(0, str(HERE.parent / "forecast"))
    import forecast as F
    import learn as L
    return F, L


class Learner:
    """rows of published learn.cases("depth"), written anew; same random numbers, so the same strangers"""
    def __init__(self, S):
        self.F, self.L = published_learner()
        self.S = S
        d, b, self.mid = S.get("depth")
        self.V = [d, S.raw["rate"], S.raw["side"]]
        self.lines = np.array([straight(a) for a in d])
        self.P = {m: np.concatenate([self.L.past(v, m) for v in self.V], 1) for m in range(1, 28)}
        last, nxt = two(d, -2, -1), two(d, 1, 2)
        rng, again = np.random.default_rng(2), np.random.default_rng(12)
        self.rows, self.mates = [], {}
        for s in np.unique(S.place):
            I = np.flatnonzero(S.place == s)
            for i in I:
                here = I[(S.rec[I] == S.rec[i]) & (I != i) & (np.abs(wrap(self.mid[I] - self.mid[i])) >= 15)]
                if not len(here):
                    continue
                self.mates[i] = here
                other = np.unique(S.rec[I[np.abs(S.hour[I] - S.hour[i]) >= 72]])
                strange = I[S.rec[I] == rng.choice(other)] if len(other) else here[:0]
                back = S.hour[i] - S.hour[I]
                self.F.draw(rng, again, back, lambda k: np.unique(S.rec[I[k]]))     # the whale of the hour, drawn only to keep the random numbers in step
                for m in range(1, 28):
                    if not (np.isfinite(nxt[i, m]) and np.isfinite(last[i, m])):
                        continue
                    g, q = here[np.isfinite(last[here, m])], strange[np.isfinite(last[strange, m])]
                    if len(g) and len(q):
                        self.rows.append((i, m, g, q))

    def whale(self, i, size, rule, minutes=2.5, lag=0, higher="follower", nearest="minute"):
        """u of whale i behind its nearest companion"""
        here = self.mates[i]
        ang = np.abs(wrap(self.mid[here] - self.mid[i]))
        here, ang = here[np.argsort(ang, kind="stable")], np.sort(ang, kind="stable")
        ok = np.isfinite(ang)
        here, ang = here[ok], ang[ok]
        r, u, now = strength(size, minutes), np.zeros(T), 0.
        for t in range(T):
            if lag:
                u[t] = now
            x = self.lines[i, t]
            z = self.lines[here, t]
            k = np.flatnonzero(np.isfinite(z)) if nearest == "minute" else np.flatnonzero(np.isfinite(z[:1]))
            if np.isfinite(x) and len(k):
                n = k[0]
                gap = z[n] - x - now
                go = {"always": True, "close": ang[n] < 40, "above": (gap if higher == "follower" else z[n] - x) > 0}[rule]
                if go:
                    now += r * gap
            if not lag:
                u[t] = now
        return u

    def table(self, plant=None, old=False, speed="central", **how):
        S, out, memo = self.S, defaultdict(list), {}
        d = self.V[0]
        for i, m, g, q in self.rows:
            if i not in memo:
                u = self.whale(i, *plant, **how) if plant and not old else np.zeros(T)
                own = d[i] + u
                rate = self.V[1][i] + (speed_of(u, speed) if speed != "none" else 0)
                memo[i] = own, rate, two(own, -2, -1), two(own, 1, 2)
            own, rate, last, nxt = memo[i]
            me = np.concatenate([self.L.past(v[None], m)[0] for v in (own, rate, self.V[2][i])])
            y = nxt[m]
            for key, grp in (("true", g), ("strange", q)):
                p = self.P[m][grp]
                a = np.abs(wrap(self.mid[grp] - self.mid[i]))
                near = p[a.argmin()]
                out[key].append(np.r_[near, np.nanmean(p, 0), near - me, a.min(), len(grp)])
                if key == "true" and plant and old:
                    gap = near[0] - me[0]
                    if np.isfinite(gap) and {"always": True, "close": a.min() < 40, "above": gap > 0}[plant[1]]:
                        y = y + plant[0] * gap
            out["y"].append(y); out["last"].append(last[m]); out["own"].append(np.r_[me, m])
            out["rec"].append(S.rec[i]); out["day"].append(S.day[i]); out["hour"].append(S.hour[i]); out["name"].append(NAME)
        c = {k: np.array(v) for k, v in out.items()}
        c["share"] = np.ones(len(c["y"]))
        return c

    def run(self, c):
        week = np.array([f"{a} {int(h // 168)}" for a, h in zip(c["name"], c["hour"])])
        u, at = np.unique(week, return_inverse=True)
        fold = (np.random.default_rng(4).permutation(len(u)) % 8)[at]
        g = {w: np.zeros(len(week)) for w in ("true", "strange")}
        for f in range(8):
            k = fold == f
            tr, te = {a: x[~k] for a, x in c.items()}, {a: x[k] for a, x in c.items()}
            for w in g:
                g[w][k] = self.L.learn(tr, te, w)
        return self.L.more(c, g["true"], g["strange"])


PLANTS = ((.2, "always"), (.4, "close"), (.4, "above"))

if __name__ == "__main__":
    what = sys.argv[1]
    S = Season()
    if what == "lines":
        for kind, shares in (("depth", (.1, .2)), ("rate", (.1, .2)), ("side", (.2,))):
            R = pairs(S, kind)
            print(kind.upper())
            say("no plant", adds(R))
            for s in shares:
                say(f"published plant {s:.0%}", adds(published(R, s)))
                say(f"steady follower {s:.0%}", adds(steady(S, R, kind, s)))
    if what == "speed":
        R = pairs(S, "depth")
        print("DEPTH BESIDE OWN DEPTH AND OWN SPEED")
        say("no plant", adds_speed(S, R))
        for s in (.1, .2):
            say(f"published plant {s:.0%}", adds_speed(S, published(R, s)))
            Q = steady(S, R, "depth", s)
            say(f"steady {s:.0%}, speed (u(t+1)-u(t-1))/2 of each own minute t", adds_speed(S, Q))
            say(f"steady {s:.0%}, speed by the letter, u(m+1)-u(m-1) of the forecast m", adds_speed(S, Q, "letter"))
            say(f"steady {s:.0%}, speed u(t)-u(t-1), nothing after m-1", adds_speed(S, Q, "back"))
            say(f"steady {s:.0%}, own speed left as recorded", adds_speed(S, Q, "none"))
    if what == "learner":
        E = Learner(S)
        print("LEARNER, DEPTH, companions against strangers")
        print("  no plant                ", E.run(E.table()), flush=True)
        for p in PLANTS:
            print(f"  published {p[0]:.0%} {p[1]:8s}  ", E.run(E.table(p, old=True)), flush=True)
            print(f"  steady    {p[0]:.0%} {p[1]:8s}  ", E.run(E.table(p)), flush=True)
