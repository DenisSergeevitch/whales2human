"""The rule of plan.md, and its gates on made-up studies.

    python3 judge.py gates WORK NAME [...]     G5 to G7 on the real listeners with rows of other recordings. No change at a real beginning is computed
    python3 judge.py score WORK NAME [...]     once, after every gate has passed"""
import random
import sys
from pathlib import Path

import numpy as np
from numba import njit

import table as T

turn = T.turn
NARROW, WIDE = 0.04, 0.08
LEAD = {}


class Data:
    """Everything the rule reads, by grid start, in plain arrays"""

    def __init__(s, work, names, only=None):
        R, B, L = T.load(Path(work), names)
        s.rec = sorted({n for _, n in L} if only is None else {n for _, n in L if only(n)})
        at = {n: i for i, n in enumerate(s.rec)}
        m = np.array([T.slow.minute(n) for n in s.rec])
        s.minute, s.sec = m, np.array([R[n] for n in s.rec])
        s.week = np.unique((m // 1440 + 3) // 7, return_inverse=True)[1]               # Monday to Sunday
        s.group = [(n.split(".")[0], R[n] >= 400) for n in s.rec]
        known, s.starts = {}, []
        for k in range(16):
            lr, beat, gid, C, G, who, far = [], [], [], [], [], [], []
            first = np.zeros(len(s.rec) + 1, int)
            bf = np.zeros(len(s.rec) + 1, int)
            b0, b1, steady = [], [], []
            for i, n in enumerate(s.rec):
                rows = B.get((k, n), [])
                for w, c, bt, x, g in L.get((k, n), []):
                    if w != "listener":
                        continue
                    a, near = turn(c - 0.25 * k), known.setdefault(i, [])              # one whale has one number at all starts
                    j = min(range(len(near)), key=lambda q: abs(turn(near[q][0] - a)), default=None)
                    if j is None or abs(turn(near[j][0] - a)) > 7:
                        near.append((a, sum(map(len, known.values()))))
                        j = len(near) - 1
                    lr.append(i), beat.append(bt >= T.BEAT), gid.append(near[j][1])
                    far.append(all(abs(turn(c - v["bearing"])) > 15 for v in rows))
                    C.append(np.pad(x, (0, 130 - len(x)))), G.append(np.pad(g, (0, 130 - len(g))))
                first[i + 1] = len(lr)
                for v in T.beginnings(rows, 1e9):
                    b0.append(v["begin"]), b1.append(v["end"]), steady.append(v["scatter"] < T.STEADY)
                bf[i + 1] = len(b0)
            s.starts.append(dict(first=first, beat=np.array(beat, bool), gid=np.array(gid, int), rec=np.array(lr, int), far=np.array(far, bool), C=np.array(C, np.int64).reshape(-1, 130),
                                 G=np.array(G, np.int64).reshape(-1, 130), bf=bf, b0=np.array(b0), b1=np.array(b1), steady=np.array(steady, bool)))
        s.whales = sum(map(len, known.values()))

    def cases(s, k, donor, kind=0, hit=None, true=None, seed=0, window=60):
        """Columns: week, change, steady row, beat, clicks before, listener, beginning. donor[i] gives the rows to recording i, -1 none"""
        q = s.starts[k]
        hit = np.zeros(len(q["rec"]), bool) if hit is None else hit
        true = np.ones(len(q["b0"]), bool) if true is None else true
        return kernel(q["first"], q["beat"], q["C"], q["G"], q["bf"], q["b0"], q["b1"], q["steady"], donor, s.sec, s.week, kind, hit, true, seed, window)

    def own(s):
        return np.arange(len(s.rec))

    def moved(s, rng):
        """Rule 8: names in order inside a recorder and a class of length, moved round by one offset that is not zero"""
        d = np.full(len(s.rec), -1)
        for g in sorted(set(s.group)):
            i = np.array([j for j, x in enumerate(s.group) if x == g])
            if len(i) > 1:
                d[i] = np.roll(i, rng.randint(1, len(i) - 1))
        return d


@njit(cache=True)
def kernel(first, beat, C, G, bf, b0, b1, steady, donor, sec, week, kind, hit, true, seed, window):
    np.random.seed(seed)
    K = window // 5
    out = []
    for i in range(len(sec)):
        D = donor[i]
        if D < 0:
            continue
        for b in range(bf[D], bf[D + 1]):
            if b0[b] < window or b0[b] > sec[i] - window:
                continue
            at, step, last = int(np.round(b0[b] / 5)), int(b0[b] // 5), int(b1[b] // 5)
            for l in range(first[i], first[i + 1]):
                x = C[l].copy()
                extra = 0.0
                if kind == 1 and hit[l] and true[b]:                 # silence of 65 s, and off the list if too little is left
                    gone = 0
                    for j in range(step, min(step + 13, 130)):
                        x[j] = 0
                        gone += G[l, j]
                    if x.sum() < 30 or G[l].sum() - gone < 20:
                        continue
                elif kind == 2:                                      # a slow click hides 30 and 13 in 100 clicks of the two quarter seconds after it, one in 5 s
                    for j in range(step, min(last + 1, 130)):
                        for _ in range(x[j]):
                            x[j] -= np.random.random() < 0.0215
                elif kind == 3 and hit[l]:
                    extra = -0.044
                elif kind == 4 and hit[l]:                           # the noise rises: a fifth of the faintest third is lost from here on
                    for j in range(step, 130):
                        for _ in range(x[j]):
                            x[j] -= np.random.random() < 1 / 15
                u = v = 0.0
                n = 0
                for j in range(at):
                    n += x[j]
                for j in range(K):
                    u += x[at - K + j] >= 2
                    v += x[at + j] >= 2
                out.append((float(week[i]), (v - u) / K + extra, 1.0 if steady[b] else 0.0, 1.0 if beat[l] else 0.0, float(n), float(l), float(b), u / K))
    return np.array(out) if out else np.zeros((0, 8))


def draws(n):
    """How often each week is drawn in 4,000 draws, as slow.interval() with seed 0"""
    if n not in LEAD:
        k = np.random.default_rng(0).integers(0, n, (4000, n))
        LEAD[n] = np.array([np.bincount(r, minlength=n) for r in k], float)
    return LEAD[n]


def interval(week, d):
    if not len(d):
        return -9.0, 9.0
    w = week.astype(int)
    M = np.bincount(w).astype(float)
    N, u = np.bincount(w, d), M > 0
    W = draws(u.sum())
    return tuple(np.percentile((W @ N[u]) / (W @ M[u]), [2.5, 97.5]))


inside = lambda c, m: c[0] > -m and c[1] < m
apart = lambda c: c[0] > 0 or c[1] < 0


def verdict(get, band):
    """Rule 11. get(k) gives the cases at grid start k"""
    x = get(0)
    S, I = x[:, 1].mean(), interval(x[:, 0], x[:, 1])
    parts = [interval(x[x[:, j] > 0, 0], x[x[:, j] > 0, 1]) for j in (2, 3)]
    outside = S < band[0] or S > band[1]
    more = dict(S=S, I=I, steady=parts[0], beat=parts[1], outside=outside, n=len(x))
    first = apart(I) and outside and not inside(I, NARROW)
    second = inside(I, NARROW) and all(inside(c, WIDE) for c in parts)
    if not first and not second:
        return "undecided", more
    X = [x] + [get(k) for k in range(1, 16)]
    means = np.array([v[:, 1].mean() for v in X])
    order = np.argsort(means, kind="stable")
    mid = X[order[7]]
    more["S16"], more["I16"], more["starts"] = np.median(means), interval(mid[:, 0], mid[:, 1]), sum(inside(interval(v[:, 0], v[:, 1]), NARROW) for v in X)
    if first:
        return ("refuted" if np.sign(more["S16"]) == np.sign(S) and apart(more["I16"]) else "undecided"), more
    return ("not refuted" if more["starts"] >= 12 else "undecided"), more


def band(D):
    v = [D.cases(0, D.moved(random.Random(i)))[:, 1].mean() for i in range(400)]
    return np.array(v)


def limits(v, S):
    """Lowest and highest 2.5% of the 401 sets, S counted in"""
    a = np.sort(np.r_[v, S])
    return a[10], a[-11]


def study(D, B, seed, what, share=0.0, tries=None):
    """One made-up study: rows moved, then the world put in. The word, and what was seen"""
    r, rng = random.Random(10_000 + seed), np.random.default_rng(seed)
    donor = D.moved(r) if what != "other season" else across(D, rng)
    U, V, Wk = rng.random(D.whales), rng.random(len(D.rec)), rng.random(len(D.rec))
    v = 0.15 ** 2
    if what == "B":
        q = share * (1 - share) / v - 1
        part = rng.beta(share * q, (1 - share) * q, D.week.max() + 1)[D.week]

    def get(k):
        q = D.starts[k]
        if what == "A":
            x = D.cases(k, donor, 1, U[q["gid"]] < share)
        elif what == "B":
            x = D.cases(k, donor, 1, (V < part)[q["rec"]])
        elif what == "masking":
            x = D.cases(k, donor, 2, seed=seed)
        elif what == "caller leaks":
            x = D.cases(k, donor, 3, U[q["gid"]] < 0.05)
        elif what == "noise":
            x = D.cases(k, donor, 4, (V < 0.1)[q["rec"]], seed=seed)
        elif what == "chance rows":
            own = np.repeat(np.arange(len(D.rec)), np.diff(q["bf"]))
            x = D.cases(k, donor, 1, U[q["gid"]] < 0.3, (Wk < 0.5)[own])
        else:
            x = D.cases(k, donor)
        if what == "hindsight":                                      # 16 in 100 have under 30 clicks before: others are dropped until that is so
            few = x[:, 4] < 30
            keep = few.sum() * 0.84 / 0.16
            if len(x) and keep < (~few).sum():
                x = x[few | (rng.random(len(x)) < keep / (~few).sum())]
        return x
    return verdict(get, B)


def across(D, rng):
    """Rows from the other recorder, same class of length, at most one hour apart on the clock"""
    h = D.minute % 1440 / 60
    out = np.full(len(D.rec), -1)
    for i, g in enumerate(D.group):
        gap = abs((h - h[i] + 12) % 24 - 12)
        j = [q for q in np.flatnonzero(gap <= 1) if D.group[q][0] != g[0] and D.group[q][1] == g[1]]
        if j:
            out[i] = rng.choice(j)
    return out


STATE = {}


def run(a):
    return study(STATE["D"], STATE["B"], *a)


def gates(work, names, n=2000):
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    D = Data(work, names)
    v = band(D)
    B = limits(v, v.mean())
    print(f"{len(D.rec)} recordings with a row at any start. Moved rows: mean {v.mean():+.4f}, 95% of 400 between {B[0]:+.4f} and {B[1]:+.4f}")
    base = np.concatenate([D.cases(0, D.moved(random.Random(i))) for i in range(50)])
    print(f"listeners with under 30 clicks before, at moved rows: {(base[:, 4] < 30).mean():.3f}")
    STATE.update(D=D, B=B)
    draws(int(D.week.max()) + 1)
    todo = [("none", 0)] + [(m, s) for m in "AB" for s in (0.1, 0.15, 0.2, 0.3)] + [(w, 0) for w in ("masking", "hindsight", "caller leaks", "noise", "chance rows", "other season")]
    print(f"{n} studies a row\nworld             share   refuted  not ref.  undecided   mean change  s.e. of it  half-width   gate")
    done = {}
    with ProcessPoolExecutor(4, mp_context=get_context("fork")) as p:
        for what, share in todo:
            r = list(p.map(run, [(i, what, share) for i in range(n)], chunksize=25))
            c = {w: sum(x[0] == w for x in r) / n for w in ("refuted", "not refuted", "undecided")}
            s = np.array([x[1]["S"] for x in r])
            half = np.median([(x[1]["I"][1] - x[1]["I"][0]) / 2 for x in r])
            ok = {"none": c["refuted"] <= 0.05 and c["not refuted"] >= 0.8, "chance rows": None}.get(what, c["refuted"] >= 0.8 if (what in "AB" and share == 0.2) else None if what in "AB" else c["refuted"] <= 0.05)
            done[what, share] = ok
            print(f"{what:16s} {share:5.0%} {c['refuted']:9.1%} {c['not refuted']:9.1%} {c['undecided']:9.1%} {s.mean():+13.4f} {s.std():11.4f} {half:11.4f}   {'' if ok is None else 'passed' if ok else 'FAILED'}", flush=True)
    bad = [k for k, q in done.items() if q is False]
    print("GATES", "passed" if not bad else f"FAILED at {bad}")
    for share in (0.1, 0.2, 0.3):                                    # what really arrives of a planted silence
        rng, z = np.random.default_rng(1), []
        for i in range(200):
            d, u = D.moved(random.Random(i)), rng.random(D.whales)
            a, b = D.cases(0, d), D.cases(0, d, 1, u[D.starts[0]["gid"]] < share)
            h = u[D.starts[0]["gid"]][a[:, 5].astype(int)] < share
            z.append((h.mean(), b[:, 1].mean() - a[:, 1].mean(), 1 - (len(b) - (~h).sum()) / max(h.sum(), 1)))
        z = np.mean(z, 0)
        print(f"planted in {share:.0%}: {z[0]:.1%} of the cases, {100 * z[1]:+.1f} points arrive, {z[2]:.1%} of the silenced leave the list")


def line(name, x):
    if len(x) < 2:
        return print(f"  {name:58s} {len(x)} cases")
    c = interval(x[:, 0], x[:, 1])
    print(f"  {name:58s} {x[:, 1].mean():+.4f}  95% [{c[0]:+.4f}, {c[1]:+.4f}]  {len(x)} cases, {len(set(x[:, 0]))} weeks")


def score(work, names):
    D = Data(work, names)
    x = D.cases(0, D.own())
    v = band(D)
    B = limits(v, x[:, 1].mean())
    word, m = verdict(lambda k: D.cases(k, D.own()), B)
    line("all listeners", x)
    line("steady rows", x[x[:, 2] > 0])
    line("listeners with a beat", x[x[:, 3] > 0])
    print(f"  moved rows {v.mean():+.4f}, limits {B[0]:+.4f} to {B[1]:+.4f}, score {'outside' if m['outside'] else 'inside'}. Clicking before: {x[:, 7].mean():.3f} of the time")
    for k in range(16):
        line(f"grid start {k}", D.cases(k, D.own()))
    print({k: q for k, q in m.items() if k in ("S16", "I16", "starts")})
    print("VERDICT:", word)
    print("Without a vote")
    line("both parts", x[(x[:, 2] > 0) & (x[:, 3] > 0)])
    line("listener more than 15 degrees from every row", x[D.starts[0]["far"][x[:, 5].astype(int)]])
    for w in (30, 120):
        line(f"{w} s before and after", D.cases(0, D.own(), window=w))
    rec = D.starts[0]["rec"][x[:, 5].astype(int)]
    for a in sorted({g[0] for g in D.group}):
        line(a, x[np.array([D.group[i][0] == a for i in rec])])
    return D, x


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    {"gates": gates, "score": score}[what](a[0], a[1:])
