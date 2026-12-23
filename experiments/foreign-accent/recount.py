"""Independent recount of plan.md, written from the plan text alone.

  recount.py --test    synthetic checks only, never opens the real table
  recount.py --score   the real score, the plan's extra reports, and alternative readings
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import csv, datetime, math, re, sys
from collections import Counter, defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ISO = re.compile(r"\d{4}-\d{2}-\d{2}")
EPS = 1e-9


def load(path):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["clan_name"] == "#N/A" or not ISO.fullmatch(r["date"]):
                continue
            rows.append((r["clan_name"], r["loc"], datetime.date.fromisoformat(r["date"]).toordinal(),
                         float(r["latitude"]), float(r["longitude"]), (r["nclicks"], r["coda_type"])))
    return rows


class Day:
    __slots__ = "clan loc t lat lon forms n py".split()


def make_days(rows, least):
    groups = defaultdict(list)
    for r in rows:
        groups[r[0], r[1], r[2]].append(r)
    out = []
    for (clan, loc, t), g in sorted(groups.items()):
        if len(g) < least:
            continue
        d = Day()
        d.clan, d.loc, d.t, d.n = clan, loc, t, len(g)
        d.lat = sum(r[3] for r in g) / len(g)
        d.lon = sum(r[4] for r in g) / len(g)
        d.forms = Counter(r[5] for r in g)
        d.py = (datetime.date.fromordinal(t).year, loc)
        out.append(d)
    return out


def dist(a, b):
    dlon = abs(a.lon - b.lon)
    dlon = min(dlon, 360 - dlon)
    dx = dlon * math.cos(math.radians((a.lat + b.lat) / 2))
    return 111.2 * math.hypot(a.lat - b.lat, dx)


class Table:
    def __init__(self, rows, least=10, drop_py=None):
        self.rows = rows
        self.days = make_days(rows, least)
        self.every = make_days(rows, 1)
        self.F = len({r[5] for r in rows})
        self.clans = sorted({d.clan for d in self.days})
        self.drop_py = drop_py          # place-year also kept out of all profiles
        self.memo = {}

    def profile(self, clan, py):
        """form -> share, plus the share of an unseen form"""
        if (clan, py) not in self.memo:
            use = [d for d in self.days if d.clan == clan and d.py != py and d.py != self.drop_py]
            if not use:
                raise ValueError("no profile for %s without %s" % (clan, py))
            tot = defaultdict(float)
            for d in use:
                for f, k in d.forms.items():
                    tot[f] += k / d.n
            m = len(use)
            self.memo[clan, py] = ({f: (50 * v / m + 1 / self.F) / 51 for f, v in tot.items()}, (1 / self.F) / 51)
        return self.memo[clan, py]

    def lean(self, forms, other, own, py):
        p, p0 = self.profile(other, py)
        q, q0 = self.profile(own, py)
        n = sum(forms.values())
        return sum(k * math.log(p.get(f, p0) / q.get(f, q0)) for f, k in forms.items()) / n


def find_cases(T, window=7, km=300, loose=False, sameday_anywhere=False, only=None):
    """loose: a neighbour day with fewer than ten codas also spoils a case (same day / both sides)."""
    cases = []
    for d in T.days:
        if only and d.clan != only:
            continue
        for c in T.clans:
            if c == d.clan:
                continue
            near = [e for e in T.days if e.clan == c and abs(e.t - d.t) <= window and dist(d, e) <= km]
            seen = near
            if loose:
                seen = [e for e in T.every if e.clan == c and abs(e.t - d.t) <= window and dist(d, e) <= km]
            if sameday_anywhere:
                seen = seen + [e for e in T.days if e.clan == c and e.t == d.t]
            earlier = any(e.t < d.t for e in seen)
            later = any(e.t > d.t for e in seen)
            if not near or any(e.t == d.t for e in seen) or (earlier and later):
                continue
            pooled = Counter()
            for e in near:
                pooled.update(e.forms)
            cases.append(dict(day=d, nb=c, after=earlier, pooled=pooled,
                              near=near, v=T.lean(d.forms, c, d.clan, d.py),
                              target=T.lean(pooled, c, d.clan, d.py)))
    return cases


class Swaps:
    """contrast for the real sides (row 0) and every whole-place-year swap"""

    def __init__(self, after, pair, py):
        self.after = np.array(after, bool)
        self.pair = np.unique(np.array([repr(x) for x in pair]), return_inverse=True)[1]
        self.py = np.unique(np.array([repr(x) for x in py]), return_inverse=True)[1]
        self.m = self.py.max() + 1
        self.P = self.pair.max() + 1
        self.S = ((np.arange(2 ** self.m)[:, None] >> np.arange(self.m)) & 1).astype(float)
        one = np.ones(len(self.after))
        nA, nB = self._sides(one)
        self.nA, self.nB = nA, nB
        with np.errstate(invalid="ignore", divide="ignore"):
            self.w = np.where((nA > 0) & (nB > 0), nA * nB / (nA + nB), 0.0)
        self.W = self.w.sum(1)

    def _sides(self, v):
        A = np.zeros((self.m, self.P)); B = np.zeros((self.m, self.P))
        np.add.at(A, (self.py[self.after], self.pair[self.after]), v[self.after])
        np.add.at(B, (self.py[~self.after], self.pair[~self.after]), v[~self.after])
        return (1 - self.S) @ A + self.S @ B, (1 - self.S) @ B + self.S @ A

    def contrast(self, v):
        a, b = self._sides(np.asarray(v, float))
        with np.errstate(invalid="ignore", divide="ignore"):
            diff = np.where(self.w > 0, a / np.maximum(self.nA, 1) - b / np.maximum(self.nB, 1), 0.0)
            return (diff * self.w).sum(1) / self.W      # nan if no pair has both sides


def one_contrast(v, after, pair):
    num = den = 0.0
    for p in set(pair):
        a = [x for x, s, q in zip(v, after, pair) if q == p and s]
        b = [x for x, s, q in zip(v, after, pair) if q == p and not s]
        if a and b:
            w = len(a) * len(b) / (len(a) + len(b))
            num += w * (sum(a) / len(a) - sum(b) / len(b)); den += w
    return num / den if den else float("nan")


def tails(c):
    ok = ~np.isnan(c)
    return (np.sum(c[ok] >= c[0] - EPS) / ok.sum(), np.sum(c[ok] <= c[0] + EPS) / ok.sum())


def limits(sw, v, target, lo=-3.0, hi=0.99, step=0.01):
    """All crossings of 5% by the upper-tail p (lower limit) and the lower-tail p (upper limit)."""
    v, target = np.asarray(v, float), np.asarray(target, float)

    def p(f):
        x = v.copy(); a = sw.after
        x[a] = (v[a] - f * target[a]) / (1 - f)
        return tails(sw.contrast(x))
    grid = np.append(np.arange(lo, hi, step), hi)
    P = np.array([p(f) for f in grid])
    res = []
    for k in (0, 1):
        got = []
        keep = P[:, k] > 0.05
        for i in np.nonzero(keep[1:] != keep[:-1])[0]:
            a, b = grid[i], grid[i + 1]
            for _ in range(20):
                mid = (a + b) / 2
                if (p(mid)[k] > 0.05) == keep[i]:
                    a = mid
                else:
                    b = mid
            got.append((a + b) / 2)
        res.append((got, bool(keep[0]), bool(keep[-1])))
    return res


def score(cases, with_limits=True):
    v = [c["v"] for c in cases]; tg = [c["target"] for c in cases]
    after = [c["after"] for c in cases]
    pair = [(c["day"].clan, c["nb"]) for c in cases]; py = [c["day"].py for c in cases]
    sw = Swaps(after, pair, py)
    c = sw.contrast(v)
    full = one_contrast([t if s else x for x, t, s in zip(v, tg, after)], after, pair)
    out = dict(n=len(cases), days=len({(x["day"].clan, x["day"].loc, x["day"].t) for x in cases}),
               after=sum(after), before=len(after) - sum(after), py=sw.m, pairs=sw.P,
               informative=int((sw.w[0] > 0).sum()), contrast=c[0], full=full, share=c[0] / full,
               p=tails(c)[0], p_low=tails(c)[1], undefined=int(np.isnan(c).sum()), swaps=len(c))
    assert abs(c[0] - one_contrast(v, after, pair)) < 1e-9
    if with_limits:
        L = limits(sw, v, tg)
        out["lower"], out["upper"] = L
    return out


def drop_each(cases):
    out = {}
    for py in sorted({c["day"].py for c in cases}):
        k = [c for c in cases if c["day"].py != py]
        a = [c["after"] for c in k]; pr = [(c["day"].clan, c["nb"]) for c in k]
        con = one_contrast([c["v"] for c in k], a, pr)
        full = one_contrast([c["target"] if c["after"] else c["v"] for c in k], a, pr)
        out[py] = (con, con / full, len(cases) - len(k))
    return out


def absent(T, cases, by_days=False):
    src = T.days if by_days else T.every
    here = defaultdict(set)
    for d in src:
        here[d.py].add(d.clan)
    A, single = [], []
    for c in cases:
        d = c["day"]
        for x in T.clans:
            if x not in here[d.py]:
                single.append((d, c["nb"], x, c["after"], T.lean(d.forms, x, d.clan, d.py)))
    by = defaultdict(list)
    for d, nb, x, s, v in single:
        by[d.clan, d.loc, d.t, nb].append((v, s))
    vals = [(np.mean([a for a, _ in g]), g[0][1], (k[0], k[3])) for k, g in by.items()]
    r = {"mean over absent clans per case, original pairs": one_contrast(*zip(*vals))}
    r["each (listener, neighbour, absent clan) a stratum"] = one_contrast(
        [s[4] for s in single], [s[3] for s in single], [(s[0].clan, s[1], s[2]) for s in single])
    r["each (listener, absent clan) a pair"] = one_contrast(
        [s[4] for s in single], [s[3] for s in single], [(s[0].clan, s[2]) for s in single])
    each = {}
    for x in T.clans:
        k = [s for s in single if s[2] == x]
        if k:
            each[x] = one_contrast([s[4] for s in k], [s[3] for s in k], [(s[0].clan, s[1]) for s in k])
    good = [z for z in each.values() if not math.isnan(z)]
    r["contrast per absent clan, then plain mean"] = float(np.mean(good))
    return r, each, len(by)


def reading(s, loo, absent_mean):
    up = s["upper"][0][-1] if s["upper"][0] else (float("inf") if s["upper"][2] else float("-inf"))
    if s["p"] <= .05 and min(x[0] for x in loo.values()) > 0 and s["contrast"] > absent_mean:
        return "Carried over"
    return "No borrowing as large as 25%" if up < .25 else "Undetermined"


# ------------------------------------------------------------------ synthetic
def world(rng, planted, n_py=10, reps=3, codas=40, clans=5, forms=25):
    """Listener days, one neighbour visit, listener days again. A share of codas after it is copied."""
    prof = rng.dirichlet(np.full(forms, .4), clans)
    rows = []
    for c in range(clans):                      # every clan also has two days far away in other years
        for k in range(2):
            rows += [("c%d" % c, "H%d" % c, datetime.date(1980 + k, 5, 1).toordinal(), 30.0, 10.0 + 9 * c, (str(f % 7), str(f)))
                     for f in rng.choice(forms, codas, p=prof[c])]
    for y in range(n_py):
        L, N = rng.choice(clans, 2, replace=False) if y >= 4 else (y % 2, 1 - y % 2)
        t0 = datetime.date(1990 + y, 3, 1).toordinal()
        loc = "P%d" % (y % 3)
        heard = rng.choice(forms, codas, p=prof[N])
        rows += [("c%d" % N, loc, t0 + 7, 0.1, -90.0, (str(f % 7), str(f))) for f in heard]
        sides = [(t0 + i, False) for i in range(1, 1 + reps)] + [(t0 + 7 + i, True) for i in range(1, 1 + reps)]
        if y % 5 == 3:
            sides = [s for s in sides if s[1]]
        if y % 5 == 4:
            sides = [s for s in sides if not s[1]]
        for t, aft in sides:
            f = rng.choice(forms, codas, p=prof[L])
            if aft:
                m = rng.random(codas) < planted
                f = np.where(m, rng.choice(heard, codas), f)
            rows += [("c%d" % L, loc, t, 0.0, -90.0, (str(g % 7), str(g))) for g in f]
    return rows


def test():
    # 1. hand-made table with leans worked out on paper
    t = datetime.date(2000, 6, 10).toordinal()
    X, Y = ("5", "a"), ("6", "b")
    rows = []
    def put(clan, loc, day, forms, lat=0.0, lon=0.0):
        rows.extend((clan, loc, day, lat, lon, f) for f in forms)
    put("A", "Q", t - 2000, [X] * 10); put("B", "Q", t - 1000, [Y] * 10)       # profiles come from here
    put("A", "Z", t, [X] * 8 + [Y] * 2)                                        # after B only
    put("B", "Z", t - 7, [Y] * 10, 0, 2.6)                                     # 289 km, 7 days: in
    put("A", "Z", t - 14, [X] * 10)                                            # before B only
    put("A", "Z", t + 1, [Y] * 10)                                             # 8 days: no case
    put("B", "Z", t - 14, [Y] * 9, 0, 0)                                       # nine codas: not a day
    put("B", "Z", t - 3, [Y] * 10, 0, 2.8)                                     # 311 km: out
    T = Table(rows); cs = find_cases(T)
    hi, lo = (50 + .5) / 51, .5 / 51; r = math.log(hi / lo)
    got = {(c["day"].clan, c["day"].t - t): (c["after"], c["v"], c["target"]) for c in cs}
    assert T.F == 2 and got[("A", 0)][0] is True and got[("A", -14)][0] is False
    assert abs(got[("A", 0)][1] - (-.6 * r)) < 1e-12 and abs(got[("A", -14)][1] + r) < 1e-12
    assert abs(got[("A", 0)][2] - r) < 1e-12 and ("A", 1) not in got
    assert ("B", -7) not in got                                                # A on both sides of it
    a = [c for c in cs if c["day"].clan == "A"]
    assert abs(one_contrast([c["v"] for c in a], [c["after"] for c in a], [0] * len(a)) - .4 * r) < 1e-12
    print("hand-made table: ok; planted 2 of 10 codas gives share", .4 * r / (2 * r))
    # 2. fast swaps against a plain loop
    rng = np.random.default_rng(1)
    n = 40; af = rng.random(n) < .5; pr = [int(x) for x in rng.integers(0, 6, n)]; py = [int(x) for x in rng.integers(0, 6, n)]
    v = rng.normal(size=n); sw = Swaps(af, pr, py); c = sw.contrast(v); order = sorted(set(py), key=repr)
    for k in range(len(c)):
        fl = [bool(s) ^ bool(k >> order.index(q) & 1) for s, q in zip(af, py)]
        z = one_contrast(v, fl, pr)
        assert (np.isnan(z) and np.isnan(c[k])) or abs(z - c[k]) < 1e-9
    print("swaps against a plain loop: ok,", len(c), "swaps")
    # 3. planted shares
    for planted in (0, .1, .25, .5, 1.0):
        W = [score(find_cases(Table(world(rng, planted)))) for _ in range(30)]
        s = np.array([w["share"] for w in W]); single = [w for w in W if len(w["lower"][0]) == 1 and len(w["upper"][0]) == 1]
        below = np.mean([w["lower"][0][0] <= planted + 1e-9 for w in single]) if single else np.nan
        above = np.mean([w["upper"][0][-1] >= planted - 1e-9 for w in single]) if single else np.nan
        print("planted %.2f: share median %.3f, mean %.3f, sd %.3f; p<=.05 in %.2f; lower limit holds %.2f, upper %.2f of %d; cases %d-%d"
              % (planted, np.median(s), s.mean(), s.std(), np.mean([w["p"] <= .05 for w in W]), below, above, len(single),
                 min(w["n"] for w in W), max(w["n"] for w in W)))


# ----------------------------------------------------------------------- real
def show(tag, s):
    f = lambda L: ",".join("%.4f" % x for x in L[0]) or ("none on the grid (kept at both ends: %s %s)" % L[1:])
    print("%-46s cases %d days %d after %d before %d py %d pairs %d/%d contrast %.5f full %.5f share %.4f p %.5f (other tail %.5f) lower %s upper %s undefined swaps %d/%d"
          % (tag, s["n"], s["days"], s["after"], s["before"], s["py"], s["informative"], s["pairs"], s["contrast"], s["full"],
             s["share"], s["p"], s["p_low"], f(s["lower"]), f(s["upper"]), s["undefined"], s["swaps"]))


def real():
    T = Table(load(os.path.join(HERE, "in", "pacific_coda_data.csv")))
    print("kept codas", len(T.rows), "forms", T.F, "days", len(T.days), "clans", len(T.clans))
    cs = find_cases(T); S = score(cs)
    print("cases per place-year", dict(sorted(Counter(c["day"].py for c in cs).items())))
    print("neighbour days outside the listener's place-year:", sum(e.py != c["day"].py for c in cs for e in c["near"]))
    show("MAIN", S)
    loo = drop_each(cs)
    for k, x in loo.items():
        print("  without", k, "(%d cases) contrast %.5f share %.4f" % (x[2], x[0], x[1]))
    ab, each, n = absent(T, cs)
    for k, x in ab.items():
        print("  absent clans | %s: %.5f" % (k, x))
    print("  cases with an absent clan", n, {k: round(x, 4) for k, x in each.items()})
    ab2 = absent(T, cs, by_days=True)
    print("  absent = no day of ten codas:", {k: round(x, 5) for k, x in ab2[0].items()})
    print("READING", reading(S, loo, ab["mean over absent clans per case, original pairs"]),
          "| with each absent-clan variant:", {reading(S, loo, x) for x in list(ab.values()) + list(ab2[0].values())})
    print("\nreported, never in a reading")
    for tag, kw in (("window 3", dict(window=3)), ("window 14", dict(window=14)), ("100 km", dict(km=100))):
        show(tag, score(find_cases(T, **kw)))
    for c in T.clans:
        k = [x for x in cs if x["day"].clan == c]; m = len({x["day"].py for x in k})
        if m >= 5:
            show("listener " + c, score(k))
        else:
            print("listener", c, "place-years", m, "cases", len(k))
    print("\nother readings of the plan")
    def alt(tag, T2, **kw):
        c2 = find_cases(T2, **kw); s2 = score(c2); show(tag, s2)
        l2 = drop_each(c2)
        a2 = absent(T2, c2)[0]["mean over absent clans per case, original pairs"]
        print("    -> min leave-one-out %.5f, absent %.5f, reading: %s" % (min(x[0] for x in l2.values()), a2, reading(s2, l2, a2)))
    alt("small neighbour days also spoil a case", T, loose=True)
    alt("same day anywhere spoils a case", T, sameday_anywhere=True)
    print("leave one out with that place-year out of the profiles too")
    for py in loo:
        k = [c for c in find_cases(Table(T.rows, drop_py=py)) if c["day"].py != py]
        z = drop_each(k + [dict(k[0], day=_fake(k[0]["day"]))])[(0, "none")]
        print("  without", py, "contrast %.5f share %.4f" % z[:2])


def _fake(d):
    e = Day()
    for a in Day.__slots__:
        setattr(e, a, getattr(d, a))
    e.py = (0, "none")
    return e


if __name__ == "__main__":
    {"--test": test, "--score": real}[sys.argv[1]]()
