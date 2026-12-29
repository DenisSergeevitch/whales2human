"""Could a turning recorder make our common courses, with the turn counted once?

    python3 once.py pairs       Cape Hatteras and Virginia canyons (T-1976): ../adeon/turn_check.py again
    python3 once.py gulf        inside the Gulf of Maine (T-2233): ../newcomer-course/family.py again
    python3 once.py steady      the same for steady turns of all sizes: ../newcomer-course/allowed.py again
    python3 once.py kinds       the 108 kinds of family.py again, with the shape of the heard drifts kept
    python3 once.py worlds      whales that share nothing at a recorder that turns: how often does each way of counting clear the turn, wrongly?
    python3 once.py recorders   the season of T-1976's test, each recorder with its own ships

@codeproger found in #3667 that our programs count a turn twice. They ask how often whales of other days are as much alike as ours if a common turn is added to
their drifts. But if a recorder turns, the drifts heard from it have such a turn in them already. With another one on top the strangers move more than our whales
did, and the common part is too small beside it. Put right as in ../gulf-ships-again/twice.py of #3667: the whales' own part is made smaller, by one factor for
all, until own part and turn together are as large as what was heard. Large as root mean square (as #3667 has it), or by the middle size, which a few very fast
drifts do not move. After the scores, no vote. Needs numpy, scipy and numba as ../adeon/far.py"""
import collections
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / x) for x in ("adeon", "newcomer-course")]
import far  # noqa: E402

TRIES, WORLDS, SMALL = 4000, 400, (0.1, 0.19, 0.26)
SHIPS = HERE.parent / "recorder-turns" / "stretches.csv"                     # #3294 by @sergey-nechaev, data of @lemonleks
H, V = ["HAT2017-509", "HAT2018-381", "HAT2018-501", "HAT2019-378"], ["VAC2018-510", "VAC2019-510"]
SEASONS = [("Hatteras 2017-2018, the test", "far-first-test", "hat", {"ships of all four": H, "ships of HAT2018-381": H[1:2]}),
           ("Hatteras 2018-2019", "far-test", "hat", {"ships of all four": H, "ships of HAT2018-501": H[2:3]}),
           ("Hatteras 2019-2020", "far-development", "hat", {"ships of all four": H}),
           ("Virginia canyons 2018-2019", "far-test", "vac", {"ships of both": V}),
           ("Virginia canyons 2019-2020", "far-development", "vac", {"ships of both": V})]


def left(heard, turn, how):
    """the factor for the whales' own part. heard: drifts, turn: rates, degrees a minute"""
    if how == "twice":
        return 1.0
    if how == "mean square":
        return np.sqrt(max(1 - np.mean(turn ** 2) / np.mean(heard ** 2), 0))
    lo, hi, rng = 0.0, 1.0, np.random.default_rng(3)                          # middle size: found by halving
    a, t, goal = rng.choice(heard, 40000), rng.choice(turn, 40000), np.median(abs(heard))
    if np.median(abs(t)) >= goal:
        return 0.0
    for _ in range(25):
        c = (lo + hi) / 2
        lo, hi = (c, hi) if np.median(abs(c * a + t)) < goal else (lo, c)
    return (lo + hi) / 2


def raw(w):
    t = (w[:, 0] - w[:, 0].mean()) / 60
    b = (t @ w[:, 1]) / (t @ t)
    r = w[:, 1] - w[:, 1].mean() - b * t
    return b, float(np.sqrt(2 * max((r @ r) / max(len(t) - 2, 1), 0.05**2) / (t @ t)))


def z(rate, err):
    return np.clip(rate / err, -far.CUT, far.CUT)


def value(y):
    return y.sum(0) / abs(y).sum(0)


class Season:
    """All whales of a place and season, and the pairs of T-1976: heard together for two minutes or more, 12 degrees apart or more. Strangers of a whale: heard on other
    days by the same recorder within 20 degrees of it. Bearings of two recorders cannot be compared (turn_check.py still did that, #3294 had corrected it)"""

    def __init__(self, path, site, only=None):
        F = far.read(str(HERE.parent / "adeon" / f"{path}.csv.gz"))[0]
        F = {k: [np.array(x) for x in (v.values() if isinstance(v, dict) else v)] for k, v in F.items() if k[1].startswith(site) and (only is None or k[0].startswith(only))}
        rec, ear, day, bearing, drifts, P = [], [], [], [], [], []
        for r, ((name, d), v) in enumerate(F.items()):
            first = len(rec)
            for w in v:
                rec.append(r), ear.append(name.split(".")[0]), day.append(d), bearing.append(w[:, 1].mean()), drifts.append(raw(w))
            for i, a in enumerate(v):
                for j, b in enumerate(v[:i]):
                    lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
                    if hi - lo < far.OVERLAP:
                        continue
                    p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (a, b))
                    g = float(far.turn(p[:, 1].mean() - q[:, 1].mean()))
                    if len(p) >= 4 and len(q) >= 4 and abs(g) >= far.APART:
                        P.append((r, first + i, first + j, np.cos(np.radians(g)), *raw(p), *raw(q), p[:, 1].mean(), q[:, 1].mean()))
        self.rec, self.ear, self.day, self.bearing = map(np.array, (rec, ear, day, bearing))
        self.rate, self.err = np.array(drifts).T
        self.P = np.array(P)
        self.r, self.a, self.b = self.P[:, :3].astype(int).T
        self.cos, self.xa, self.ea, self.xb, self.eb = self.P[:, 3:8].T
        self.near = [(self.like(i, x), self.like(j, y)) for i, j, x, y in zip(self.a, self.b, self.P[:, 8], self.P[:, 9])]
        self.heard = np.r_[self.xa, self.xb]
        self.real = value(self.cos * z(self.xa, self.ea) * z(self.xb, self.eb))
        self.days = len(set(self.day[self.a]))

    def like(self, i, bearing):
        return np.flatnonzero((self.day != self.day[i]) & (self.ear == self.ear[i]) & (abs(far.turn(self.bearing - bearing)) < 20))

    def tries(self, R, c, n=TRIES, seed=1, by_pair=False):
        """one whale of each pair replaced by a stranger, the own drifts of both times c, and one turn for a recording, or one for each pair as in turn_check.py"""
        rng = np.random.default_rng(seed)
        T = rng.choice(R, (len(self.P) if by_pair else self.rec.max() + 1, n))
        y = np.zeros((len(self.P), n))
        for k, near in enumerate(self.near):
            t = T[k if by_pair else self.r[k]]
            o = [(keep, m) for keep, m in (((self.xb[k], self.eb[k]), near[0]), ((self.xa[k], self.ea[k]), near[1])) if len(m)]
            if not o:
                continue
            side = rng.integers(len(o), size=n)
            for j, ((x, e), m) in enumerate(o):
                i = m[rng.integers(len(m), size=n)]
                y[k] += (side == j) * self.cos[k] * z(c * x + t, e) * z(c * self.rate[i] + t, self.err[i])
        return value(y)

    def share(self, R, how, real=None, part=1.0, **more):
        """how often strangers are as much alike as the whales, and the factor for their own part"""
        c = left(self.heard, R * part, how)
        return (self.tries(R * part, c, **more) >= (self.real if real is None else real)).mean(), c


def ships():
    rate = collections.defaultdict(list)
    for r in csv.DictReader(open(SHIPS)):
        if float(r["by_wrong_place"]) < 0.2 and abs(float(r["left_over"])) < 3:
            rate[r["recorder"]].append(float(r["left_over"]))
    return rate


def turns(which):
    rate, g = ships(), np.random.default_rng(9).normal(size=4000)
    return {**{k: np.array(sum((rate[x] for x in v), [])) for k, v in which.items()}, **{f"made up, {s}": g * s for s in SMALL}}


def passages(names):
    """lists of rates, one list for a ship in a recording"""
    P = collections.defaultdict(list)
    for r in csv.DictReader(open(SHIPS)):
        if float(r["by_wrong_place"]) < 0.2 and abs(float(r["left_over"])) < 3 and r["recorder"] in names:
            P[r["recorder"], r["recording"], r["ship"]].append(float(r["left_over"]))
    return list(P.values())


def again(job):
    D, L, k = job
    rng = np.random.default_rng([5, k])
    return D.share(np.concatenate([L[i] for i in rng.integers(len(L), size=len(L))]), "mean square", n=500, seed=k)[0]


def one_season(k):
    name, path, site, which = SEASONS[k]
    D = Season(path, site)
    out = [f"{name}: {len(D.P)} pairs, {D.days} days, likeness {D.real:+.2f}. Strangers without a turn as high in {(D.tries(np.zeros(1), 1.0) >= D.real).mean():.2%}"]
    for t, R in turns(which).items():
        cells = [f"as in turn_check.py {D.share(R, 'twice', by_pair=True)[0]:.2%}", f"one turn for a recording {D.share(R, 'twice')[0]:.2%}"]
        for how in ("mean square", "middle"):
            s, c = D.share(R, how)
            cells.append(f"counted once, {how} {s:.2%} (own part {c:.2f})")
        cells += [f"only {p:.0%} of it a turn {D.share(R, 'mean square', part=p)[0]:.2%}" for p in (0.75, 0.5)]
        if t in which:
            p = [again((D, passages(which[t]), i)) for i in range(200)]
            cells.append(f"passages of ships drawn again: middle {np.median(p):.1%}, 95% below {np.percentile(p, 95):.1%}")
        out.append(f"    {t}, {np.sqrt((R ** 2).mean()):.2f}: " + "; ".join(cells))
    return "\n".join(out)


def one_world(k):
    """whales that share nothing, each with the drift of a stranger made smaller, either way round, at a recorder that turns as ships say.
    A turn makes all their likeness. How often does each way of counting say, at 5%, that it does not?"""
    name, path, site, which = SEASONS[k]
    D, out = Season(path, site), [name]
    mine = [m if len(m) else np.flatnonzero(D.ear == D.ear[i]) for i, m in enumerate(D.like(i, D.bearing[i]) for i in range(len(D.rec)))]
    for t, R in turns(which).items():
        if t not in which:
            continue
        truth, rng, low, kept = left(D.heard, R, "middle"), np.random.default_rng(21), collections.Counter(), (D.rate, D.xa, D.xb, D.heard)
        for w in range(WORLDS):
            T = rng.choice(R, D.rec.max() + 1)[D.rec]
            h = truth * kept[0][[m[rng.integers(len(m))] for m in mine]] * rng.choice([-1, 1], len(D.rec)) + T
            D.rate, D.xa, D.xb = h, h[D.a], h[D.b]
            D.heard = np.r_[D.xa, D.xb]
            s = value(D.cos * z(D.xa, D.ea) * z(D.xb, D.eb))
            low["as in turn_check.py"] += D.share(R, "twice", s, n=400, seed=w, by_pair=True)[0] < 0.05
            for how in ("twice", "mean square", "middle"):
                low["one turn for a recording" if how == "twice" else f"counted once, {how}"] += D.share(R, how, s, n=400, seed=w)[0] < 0.05
            D.rate, D.xa, D.xb, D.heard = kept
        out.append(f"    {t}: " + "; ".join(f"{k} {v / WORLDS:.0%}" for k, v in low.items()))
    return "\n".join(out)


def gulf_kind(job):
    """a kind of turn, as in family.py: a share of the recordings turns, at one rate, either way round"""
    share, v, how = job
    x, one, two, lone, P, pr, pe, q, sizes = G_
    r = np.unique(x[:, 1], return_inverse=True)[1]
    rng = np.random.default_rng([7, int(share * 1000), int(v * 1000)])
    kind = lambda g, n: v * g.choice([-1, 1], n) * (g.random(n) < share)      # noqa: E731
    c_there, c_here = (left(h, kind(np.random.default_rng(4), 40000), how) for h in sizes)
    y = x.copy()
    y[:, [4, 6]] *= c_there
    A = []
    for _ in range(300):
        t = kind(rng, r.max() + 1)[r]
        s = rng.choice([-1, 1], size=(2, len(x)))
        k = [i for i in lone if rng.random() < 0.5]
        s[1, k] = -s[0, k] * np.sign(x[k, 4] * x[k, 6])
        A.append((W.mean(W.alike(y, t, s), x[:, 8]), W.mean(M.strong(y, t, s), x[:, 8])))
    m = np.mean(A, 0)
    Q = [(key, c, (a[0] * c_here, a[1]), (b[0] * c_here, b[1]), near) for key, c, a, b, near in P]
    high = (G.tries(Q, pr * c_here, pe, lambda g: float(kind(g, 1)[0]), 1000, 71) >= q).mean()
    return share, v, m[0] <= one[3], m[1] <= two[3], high, c_there, c_here


def gulf():
    global G, W, M, G_
    import family as M
    import ships_gulf as G
    import still as W
    P, pr, pe, q = G.together()
    print(f"inside the Gulf: {len(P)} pairs, likeness {q:+.3f}")
    for near, half in ((90.0, False), (30.0, False), (90.0, True)):
        W.NEAR = near
        x = W.pairs(W.GROUPS["entrance"])
        one, two = M.limit(x, W.alike(x)), M.limit(x, M.strong(x))
        lone = np.flatnonzero(x[:, 8] == 1) if half else []
        G_ = x, one, two, lone, P, pr, pe, q, (np.r_[x[:, 4], x[:, 6]], np.array([a[0] for p in P for a in p[2:4]]))
        print(f"entrance, {len(x)} pairs less than {near:.0f} degrees apart" + (", half of the lone ones opposite" if half else ""))
        for how in ("twice", "mean square", "middle"):
            with Pool(4) as pool:
                L = pool.map(gulf_kind, [(s, v, how) for s in M.SHARES for v in M.RATES], chunksize=2)
            fits = [k for k in L if k[5] > 0 and k[6] > 0]                    # a turn larger than all that was heard cannot be there
            hidden = [k for k in fits if k[2] and k[3]]
            w = max(hidden, key=lambda k: k[4])
            mean_only = max((k for k in fits if k[2]), key=lambda k: k[4])
            print(f"    counted {'twice' if how == 'twice' else 'once, ' + how:18s}: {len(fits):3d} of {len(L)} kinds small enough, {len(hidden)} hidden at the entrance. At worst {w[4]:.1%} ({w[0]:.1%} of recordings at {w[1]} degrees a minute, "
                  f"own part there {w[5]:.2f}, here {w[6]:.2f}), hidden from the mean alone {mean_only[4]:.1%} ({mean_only[0]:.1%} at {mean_only[1]})", flush=True)


class Turn:
    """a kind of turn: normal rates of size v in all recordings (share None), or as in family.py a share of the recordings at v, either way round"""

    def __init__(self, share, v):
        self.share, self.v = share, v

    def draw(self, rng, shape):
        return rng.normal(0, self.v, shape) if self.share is None else self.v * rng.choice([-1, 1], shape) * (rng.random(shape) < self.share)

    def density(self, x):
        bell = lambda y, w: np.exp(-0.5 * (y / w) ** 2)                       # noqa: E731
        return bell(x, self.v) if self.share is None else (1 - self.share) * bell(x, 0.02) + self.share / 2 * (bell(x - self.v, 0.02) + bell(x + self.v, 0.02))


class Kept:
    """the whales' own drifts, such that own drift and turn together have the *shape* of the heard ones, not only their size: most whales drift little and a few
    a lot. The own drifts are sought on a grid (each heard drift hands its weight to the own drifts that could have made it, 300 rounds)"""
    GRID = np.arange(-4, 4.001, 0.02)

    def __init__(self, heard, turn):
        self.turn, h = turn, np.clip(np.r_[heard, -heard], -4, 4)
        here, times = np.unique(np.round(h, 2), return_counts=True)
        L, w = turn.density(here[:, None] - self.GRID) + 1e-300, np.full(len(self.GRID), 1 / len(self.GRID))
        for _ in range(300):
            p = L * w
            w = (p / p.sum(1, keepdims=True) * times[:, None]).sum(0) / len(h)
        self.w = w
        both = np.convolve(w, turn.density(np.arange(-4, 4.001, 0.02)), "same")
        self.gap = abs(np.cumsum(both / both.sum())[None] - np.searchsorted(np.sort(h), self.GRID + 0.0101)[None] / len(h)).max()      # largest gap to the heard drifts

    def of(self, x, rng):
        """a likely own drift for each heard drift of x (any shape): drawn from what could have made it"""
        out, flat = np.empty(x.size), x.ravel()
        there, back = np.unique(flat, return_inverse=True)
        for i, k in enumerate(np.split(np.argsort(back, kind="stable"), np.cumsum(np.bincount(back))[:-1])):
            h = np.clip(there[i], -4, 4)
            p = np.cumsum((self.turn.density(np.round(h, 2) - self.GRID) + 1e-300) * self.w)
            out[k] = self.GRID[np.minimum(np.searchsorted(p / p[-1], rng.random(len(k))), len(p) - 1)] + there[i] - h
        return out.reshape(x.shape)


def own_part(heard, turn, how):
    """from heard drifts to the whales' own, by one factor or by shape. Second: can such a turn be in these drifts at all?"""
    if how == "shape":
        k = Kept(heard, turn)
        return k.of, k.gap < 1.36 / np.sqrt(len(heard))
    c = left(heard, turn.draw(np.random.default_rng(4), 40000), how)
    return (lambda x, rng: c * x), c > 0


def there(job):
    """likeness that whales at the entrance would have in the mean, sharing nothing but such turns. half: in half of the lone pairs a common way hides the turn"""
    turn, how, near, half = job
    x = X_[near]
    r, rng, n = np.unique(x[:, 1], return_inverse=True)[1], np.random.default_rng([8, int(turn.v * 1000), int((turn.share or 0) * 1000)]), 1000
    own, can = own_part(x[:, [4, 6]].ravel(), turn, how)
    y = own(np.broadcast_to(x[:, [4, 6]], (n, len(x), 2)), rng) * rng.choice([-1, 1], (n, len(x), 2))
    if half:
        flip = (x[:, 8] == 1) & (rng.random((n, len(x))) < 0.5) & (y.prod(2) > 0)
        y[..., 1] *= np.where(flip, -1, 1)
    z = np.clip((y + turn.draw(rng, (n, r.max() + 1))[:, r, None]) / x[:, [5, 7]], -W.CUT, W.CUT)
    return float((z.prod(2) @ x[:, 8]).mean() / x[:, 8].sum()), can


def here(job):
    """how often strangers inside the Gulf with such turns are as much alike as our whales"""
    turn, how, n = job
    P, pr, pe, q = P_
    rng = np.random.default_rng([9, int(turn.v * 1000), int((turn.share or 0) * 1000)])
    (mine, a), (theirs, b) = own_part(np.array([d[0] for p in P for d in p[2:4]]), turn, how), own_part(pr, turn, how)
    if how != "shape":
        theirs = mine
    rates, y = {}, []
    for key, cos, one, two, near in P:
        o = [(keep, m) for keep, m in ((two, near[0]), (one, near[1])) if len(m)]
        if not o:
            continue
        t = rates.setdefault(key, turn.draw(rng, n))
        side, z = rng.integers(len(o), size=n), np.zeros(n)
        for j, (keep, m) in enumerate(o):
            k = m[rng.integers(len(m), size=n)]
            z += (side == j) * np.clip((mine(np.full(n, keep[0]), rng) + t) / keep[1], -W.CUT, W.CUT) * np.clip((theirs(pr[k], rng) + t) / pe[k], -W.CUT, W.CUT)
        y.append(cos * z)
    return float((value(np.array(y)) >= q).mean()), a and b


def load():
    global G, W, M, X_, P_
    import family as M
    import ships_gulf as G
    import still as W
    P_, X_, most = G.together(), {}, {}
    for near in (90.0, 45.0, 30.0):
        W.NEAR = near
        X_[near] = W.pairs(W.GROUPS["entrance"])
        most[near] = M.limit(X_[near], W.alike(X_[near]))[3]
    print(f"inside the Gulf: {len(P_[0])} pairs, likeness {P_[3]:+.3f}")
    return most


SAY = {"twice": "counted twice", "mean square": "counted once, mean square", "middle": "counted once, middle", "shape": "counted once, shape kept"}


def steady():
    most = load()
    print("steady turns in every recording, rates normal, root mean square in degrees a minute")
    sizes = (0.05, 0.1, 0.125, 0.15, 0.175, 0.2, 0.225, 0.25, 0.275, 0.3)
    with Pool(4) as pool:
        for near, half in ((90.0, False), (45.0, False), (30.0, False), (90.0, True)):
            A = np.reshape([a for a, _ in pool.map(there, [(Turn(None, v), h, near, half) for h in SAY for v in sizes])], (len(SAY), -1))
            top = [float(np.interp(most[near], a, sizes)) for a in A]
            hit = pool.map(here, [(Turn(None, v), h, 4000 if h == "shape" else 20000) for v, h in zip(top, SAY)])
            print(f"entrance, {len(X_[near])} pairs less than {near:.0f} degrees apart" + (", half of the lone ones opposite" if half else "") + ": " + "; ".join(f"{h}, up to {v:.2f} hidden there, our likeness here in {p:.1%}" for h, v, (p, _) in zip(SAY.values(), top, hit)), flush=True)
        for v in (0.1, 0.15, 0.2, 0.25, 0.3):
            print(f"    turns of {v}: " + ", ".join(f"{h} {p:.1%}" for h, (p, _) in zip(SAY.values(), pool.map(here, [(Turn(None, v), h, 4000) for h in SAY]))), flush=True)


def kinds():
    most = load()
    print("the 108 kinds of family.py, hidden at the entrance by the mean of all pairs")
    T = [Turn(s, v) for s in M.SHARES for v in M.RATES]
    with Pool(4) as pool:
        for how in ("mean square", "shape"):
            H = pool.map(here, [(t, how, 2000) for t in T], chunksize=2)
            for near, half in ((90.0, False), (30.0, False), (90.0, True)):
                A = pool.map(there, [(t, how, near, half) for t in T], chunksize=2)
                fit = [k for k in range(len(T)) if A[k][1] and H[k][1]]
                hid = sorted((k for k in fit if A[k][0] <= most[near]), key=lambda k: -H[k][0])
                print(f"less than {near:.0f} degrees apart" + (", half of the lone ones opposite" if half else "") + f", {SAY[how]}: {len(fit)} kinds can be in the drifts, {len(hid)} hidden. At worst "
                      + ", ".join(f"{H[k][0]:.1%} ({T[k].share:.1%} of recordings at {T[k].v})" for k in hid[:3]), flush=True)


if __name__ == "__main__":
    if sys.argv[1] in ("gulf", "steady", "kinds"):
        sys.exit({"gulf": gulf, "steady": steady, "kinds": kinds}[sys.argv[1]]())
    if sys.argv[1] == "recorders":
        for who, own in (("AMAR381", ["HAT2018-381"]), ("AMAR509", ["HAT2017-509"])):
            D = Season("far-first-test", "hat", who)
            for label, names in (("its own ships", own), ("ships of all four", H)):
                L = passages(names)
                R = np.concatenate(L)
                p = [again((D, L, i)) for i in range(400)]
                print(f"Hatteras 2017-2018, {who}: {len(D.P)} pairs, {D.days} days, likeness {D.real:+.2f}. {label}, {len(R)} stretches of {len(L)} passages, {np.sqrt((R ** 2).mean()):.2f}: "
                      + "; ".join(f"{how} {D.share(R, how)[0]:.2%}" for how in ("twice", "mean square", "middle")) + f"; passages drawn again: middle {np.median(p):.1%}, 95% below {np.percentile(p, 95):.1%}, 5% or more in {np.mean(np.array(p) >= 0.05):.0%}", flush=True)
        sys.exit()
    with Pool(4) as pool:
        for t in pool.imap({"pairs": one_season, "worlds": one_world}[sys.argv[1]], range(len(SEASONS))):
            print(t, flush=True)
