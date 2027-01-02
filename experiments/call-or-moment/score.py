#!/usr/bin/env python3
"""The call, held against moments of other hours that sounded alike before (plan.md).

    python3 score.py blind DATA      everything that can be known without looking at what follows a call
    python3 score.py open DATA       the count

As it stands it does what the third part of plan.md asks. AS_FIRST=1 in the environment gives the first counts, with the two faults named there. MEND=sound or MEND=blocks gives one mend alone.
"""
import csv, datetime, os, pathlib, sys
import numpy as np
from scipy.stats import spearmanr
import flow as L
from front import REPO
LEAST, K = 7., 12.                                               # score of a ridge; four ridges a minute, so 12 is the 3 of T-4386
FROM, TO = 360., 1080.
PAST = 2190.
NEIGHBOURS, FEWEST, HOURS, DAYS = 8, 5, 4., 60.
GAP = (-2400., 1200.)                                            # no mark of a coda so long before and after a moment of the pool
ASCENT = 4                                                       # rising ridges in the last 15 minutes: a whale was heard coming up
PLACE = {"dep03_s1": "S1m", "dep03_s3": "S3m", "dep04_s3": "S3m", "dep03_s9": "S9m", "dep04_s9": "S9m"}
NULL = np.array([-48, -45, -42, -39, -36, 42, 45, 48, 51, 54]) * 60.
THEIRS = np.r_[np.arange(-48, -14, 3), np.arange(15, 55, 3)] * 60.
DRAWS = 10000
MEND = "none" if os.environ.get("AS_FIRST") else os.environ.get("MEND", "both")
LINE, HALF = (65., 33.) if MEND in ("both", "sound") else (30., 30.)   # s before the moment: middle of the last line, end of the last half minute
OUT = {int(r["block"]) for r in csv.DictReader(open(pathlib.Path(__file__).parent / "screen.csv")) if r["out"] == "1"} if MEND in ("both", "blocks") else set()
NAMES = ("way before, 15 min", "way before, 15 to 36 min", "lines, last 6 min", "lines, 6 to 12 min before", "low rising lines, 15 min", "loud clicks, last 3 min", "clicks, 3 to 15 min before", "noise, last 3 min")


class Sound:
    def __init__(s, path):
        z = np.load(path); r = z["ridges"]; s.r = r[r[:, 3] >= LEAST]; b = z["back"]; s.b = b[b[:, 3] >= LEAST]; s.holes, s.clicks, s.loud, s.noise, s.half = (z[k] for k in ("holes", "clicks", "loud", "noise", "half")); s.codas = z["codas"]; s.dep = str(z["dep"]); s.zero = float(z["zero"])
    def whole(s, a, b): return a >= s.half[0] and b <= s.half[-1] + 30 and not ((s.holes[:, 1] > a) & (s.holes[:, 0] < b)).any()
    def way(s, a, b, r=None, steep=False):
        r = s.r if r is None else r; q = r[(r[:, 0] > a) & (r[:, 0] <= b)]; w = q[:, 2]
        if steep: t = np.maximum(L.TURN, L.NEARER * q[:, 1]) - 1e-4; return float(((w >= t).sum() - (w <= -t).sum()) / (len(w) + K))
        return L.net(w, K)
    def after(s, m): return s.way(m + FROM, m + TO)
    def before(s, m):
        t, w, d = s.r[:, 0], s.r[:, 2], s.r[:, 1]; e, u = m - LINE, m - HALF; n = lambda a, b: int(((t > a) & (t <= b)).sum()); h = lambda v, a, b: v[(s.half >= a) & (s.half + 30 <= b)]
        return [s.way(m - 900, e), s.way(m - PAST, m - 900), np.log1p(n(m - 360, e)), np.log1p(n(m - 720, m - 360)), np.log1p(((t > m - 900) & (t <= e) & (w <= -L.TURN) & (d <= 120)).sum()), np.log1p(h(s.loud, m - 180, u).sum()), np.log1p(h(s.clicks, m - 900, m - 180).sum()), float(np.nanmedian(h(s.noise, m - 180, u)))]
    def ascent(s, m): t, w = s.r[:, 0], s.r[:, 2]; return int(((t > m - 900) & (t <= m - LINE) & (w <= -L.TURN + 1e-4)).sum()) >= ASCENT
    def marked(s, m, sure=False): c = s.codas; return bool(((c[:, 0] > m + GAP[0]) & (c[:, 0] < m + GAP[1]) & ((c[:, 5] > 0) | (not sure))).any())


def date(c): return int(c // 86400)
def dayhour(c): return c / 86400 % 365.25, c / 3600 % 24
def near(a, b, n): d = np.abs(a - b); return np.minimum(d, n - d)


def pool(data):
    R = []
    for f in sorted((data / "ridges").glob("pool_*.npz")):
        b = int(f.stem[5:])
        if b in OUT: continue
        s = Sound(f)
        for m in np.arange(s.half[0] // 180 * 180, s.half[-1], 180.):
            if s.whole(m - PAST, m + TO + 30): R.append(dict(block=b, m=m, clock=s.zero + m, date=date(s.zero + m), place=PLACE.get(s.dep, s.dep[6:8]), dep=s.dep, x=s.before(m), y=s.after(m), steep=s.way(m + FROM, m + TO, steep=True), back=s.way(m + FROM, m + TO, s.b), marked=s.marked(m), up=s.ascent(m), n=int(((s.r[:, 0] > m + FROM) & (s.r[:, 0] <= m + TO)).sum())))
    return {k: np.array([r[k] for r in R]) for k in R[0]}


def match(q, P, ok, S):
    """The nearest moments of other dates, one of a block: same place, hour and season."""
    d, h = dayhour(q["clock"]); D, H = dayhour(P["clock"]); k = np.flatnonzero(ok & (P["up"] == q["up"]) & (P["place"] == q["place"]) & (near(H, h, 24) <= HOURS) & (near(D, d, 365.25) <= DAYS) & (P["date"] != q["date"]))
    if not len(k): return k
    v = (P["x"][k] - q["x"]) ; g = np.einsum("ij,jk,ik->i", v, S, v); o = []; seen = set()
    for i in np.argsort(g, kind="stable"):
        if P["block"][k[i]] in seen: continue
        seen.add(P["block"][k[i]]); o.append(k[i])
        if len(o) == NEIGHBOURS: break
    return np.array(o, int)


def fit(P, ok):
    """What the minutes before foretell, learned from the pool only: a line in the eight numbers and a constant for each place."""
    u = sorted(set(P["place"])); f = lambda x, p: np.column_stack([x] + [(np.asarray(p) == q).astype(float) for q in u]); X = f(P["x"], P["place"]); A = X[ok].T @ X[ok] + 1e-3 * np.eye(X.shape[1]); b = np.linalg.solve(A, X[ok].T @ P["y"][ok]); return lambda x, p: f(np.atleast_2d(x), np.atleast_1d(p)) @ b


def weigh(g, dates): u, i = np.unique(dates, return_inverse=True); return g.multinomial(len(u), np.full(len(u), 1 / len(u)), DRAWS)[:, i].astype(float)


def compare(name, Q, P, F, what="y", show=True):
    """Q: cases with their controls. Difference less what is foretold for what is still unlike before; limits by drawing dates of cases and of the pool anew."""
    Q = [q for q in Q if len(q["with"]) >= FEWEST]
    if len(Q) < 10: print(f"{name}: {len(Q)} cases, too few"); return None
    a = np.array([q[what] for q in Q]); I = np.zeros((len(Q), NEIGHBOURS), int); V = np.zeros((len(Q), NEIGHBOURS))
    for i, q in enumerate(Q): I[i, :len(q["with"])] = q["with"]; V[i, :len(q["with"])] = 1
    fa = F(np.array([q["x"] for q in Q]), [q["place"] for q in Q]); fp = F(P["x"], P["place"]); y = P[what][I] + (fa[:, None] - fp[I]); plain = (a - (P[what][I] * V).sum(1) / V.sum(1)).mean(); d = a - (y * V).sum(1) / V.sum(1); g = np.random.default_rng(5); wq = weigh(g, [q["date"] for q in Q]); u, inv = np.unique(P["date"], return_inverse=True); wp = g.multinomial(len(u), np.full(len(u), 1 / len(u)), DRAWS).astype(float); D = np.zeros(DRAWS)
    top, low = np.zeros((DRAWS, len(Q))), np.zeros((DRAWS, len(Q)))
    for j in range(NEIGHBOURS): w = wp[:, inv[I[:, j]]] * V[:, j]; top += w * y[:, j]; low += w
    e = np.where(low > 0, a - top / np.maximum(low, 1e-9), 0.); w = wq * (low > 0); D = (w * e).sum(1) / np.maximum(w.sum(1), 1); lo, hi = np.percentile(D, [2.5, 97.5]); r = dict(n=len(Q), dates=len({q["date"] for q in Q}), case=a.mean(), control=a.mean() - d.mean(), d=d.mean(), lo=lo, hi=hi, se=D.std(), plain=plain, all=D, sd=d.std())
    if show: print(f"{name}: {r['n']} cases on {r['dates']} dates, {r['case']:+.3f} and {r['control']:+.3f} after like moments, difference {r['d']:+.3f} ({lo:+.3f} to {hi:+.3f}), standard error {r['se']:.3f}; without the correction {plain:+.3f}")
    return r


def unlike(Q, P, sd):
    Q = [q for q in Q if len(q["with"]) >= FEWEST]; return np.array([(np.array(q["x"]) - P["x"][q["with"]].mean(0)) / sd for q in Q]).mean(0)


def cases(data, m=0., blind=True):
    """The 160 encounters at m seconds from the call. Blind: nothing later than the call is taken along unless the moment is far from it."""
    R = []
    for i, r in enumerate(csv.DictReader(open(data / "cases.csv"))):
        f = data / "ridges" / f"case_{i}.npz"
        if not f.exists(): continue
        s = Sound(f)
        if not s.whole(m - 1140, m + TO + 30): continue                        # as in T-4386: 19 min before, 18 after
        if not s.whole(m - PAST, m + TO + 30): continue
        c = s.zero + m; q = dict(i=i, set=r["set"], kind=r["kind"], clock=c, date=date(c), place=PLACE.get(s.dep, s.dep[6:8]), dep=s.dep, x=np.array(s.before(m)), up=s.ascent(m), s=s, m=m)
        if not blind or m in NULL: q.update(y=s.after(m), steep=s.way(m + FROM, m + TO, steep=True), back=s.way(m + FROM, m + TO, s.b), n=int(((s.r[:, 0] > m + FROM) & (s.r[:, 0] <= m + TO)).sum()))
        R.append(q)
    return R


def prepare(data):
    P = pool(data); ok = ~P["marked"]; sd = P["x"][ok].std(0); sd[sd < 1e-6] = 1e9; S = np.linalg.inv(np.cov((P["x"][ok]).T) + 1e-6 * np.eye(P["x"].shape[1])); return P, ok, sd, S, fit(P, ok)


def give(Q, P, ok, S):
    for q in Q: q["with"] = match(q, P, ok, S)
    return Q


def theirs():
    M = {}
    for s in ("known", "new"):
        for i, r in enumerate(csv.DictReader(open(REPO / f"experiments/group-turns/{s}/moments.csv"))):
            if int(r["moment"]) and r["whole"] == "1": M.setdefault((s, int(r["encounter"])), {})[int(r["moment"])] = float(r["net"])
    return M


def verdict(d, lo, hi, reproduced, carried):
    """Plan, rule of the verdict. d, lo, hi: the primary difference; reproduced: call less other moments of the encounter has a lower limit above 0; carried: in the pool what was heard before foretells what comes."""
    if d >= .5 * TARGET and lo > 0: return "the call adds"
    if hi < .5 * TARGET and reproduced and carried: return "the moment is enough"
    return "undecided"


TARGET = .094                                                    # .12 in the units of T-4386, by the blind gate 3


def blind(data):
    P, ok, sd, S, F = prepare(data); y = P["y"]; print(f"POOL: {len(y)} moments in {len(set(P['block']))} blocks on {len(set(P['date']))} dates, {ok.sum()} without a mark from 40 min before to 20 min after, in {len(set(P['block'][ok]))} blocks; net way {y[ok].mean():+.3f}, spread {y[ok].std():.3f}; time turned round {P['back'][ok].mean():+.3f}; no line after: {(P['n'][ok] == 0).mean():.0%}")
    u = np.unique(P["date"]); part = np.random.default_rng(1).integers(0, 10, len(u))[np.searchsorted(u, P["date"])]; e = np.zeros(len(y))
    for k in range(10): G = fit(P, ok & (part != k)); j = part == k; e[j] = y[j] - G(P["x"][j], P["place"][j])
    print(f"what was heard before foretells {1 - (e[ok] ** 2).sum() / ((y[ok] - y[ok].mean()) ** 2).sum():.1%} of the net way on other dates")
    g = np.random.default_rng(2); low = P["x"][:, 2] <= np.median(P["x"][ok & P["up"], 2]); a, b = ok & P["up"] & low, ok & ~P["up"]; w = g.multinomial(len(u), np.full(len(u), 1 / len(u)), 4000)[:, np.searchsorted(u, P["date"])].astype("f4"); m = lambda k: w[:, k] @ y[k] / np.maximum(w[:, k].sum(1), 1); D = m(a) - m(b); lo, hi = np.percentile(D, [2.5, 97.5]); print(f"came up and now quiet {y[a].mean():+.3f} ({a.sum()} moments), nothing came up {y[b].mean():+.3f} ({b.sum()}), difference {y[a].mean() - y[b].mean():+.3f} ({lo:+.3f} to {hi:+.3f})"); carried = lo > 0
    M = theirs(); A = {m: {} for m in THEIRS}; X = []; C0 = list(csv.DictReader(open(data / "cases.csv")))
    for i, r in enumerate(C0):
        f = data / "ridges" / f"case_{i}.npz"
        if f.exists():
            s = Sound(f); X += [(s.after(m), v) for m, v in M.get((r["set"], int(r["encounter"])), {}).items()]
    X = np.array(X); print(f"T-4386 at its {len(X)} moments that are no call: Spearman {spearmanr(*X.T)[0]:.2f}, Pearson {np.corrcoef(X.T)[0, 1]:.2f}, means {X[:, 0].mean():+.3f} (ours) and {X[:, 1].mean():+.3f}, spreads {X[:, 0].std():.3f} and {X[:, 1].std():.3f}: one of our units is {X[:, 1].std() / X[:, 0].std():.2f} of theirs")
    Q = give(cases(data), P, ok, S); use = [q for q in Q if len(q["with"]) >= FEWEST]; up = [q for q in use if q["up"]]; print(f"CASES: {len(Q)} with whole sound, {len(use)} with five or more like moments, {len(up)} of them after a heard ascent, on {len({q['date'] for q in up})} dates; like moments each {np.mean([len(q['with']) for q in up]):.1f}")
    for name, V in (("all", use), ("after an ascent", up)): print(f" still unlike, {name}, in spreads: " + ", ".join(f"{n} {v:+.2f}" for n, v in zip(NAMES, unlike(V, P, sd))))
    N = give([q for m in NULL for q in cases(data, m)], P, ok, S); compare("NULL, moments of the cases 36 to 48 min before and 42 to 54 after the call", N, P, F)
    for m in NULL: compare(f"  {m / 60:+.0f} min", [q for q in N if q["m"] == m], P, F)
    compare("  after an ascent only", [q for q in N if q["up"]], P, F)
    return P, ok, sd, S, F, up


def trial(data, draws=300):
    """What the rule says of moments of the pool that are no call, with and without a planted addition."""
    global DRAWS
    P, ok, sd, S, F = prepare(data); up = [q for q in give(cases(data), P, ok, S) if q["up"] and len(q["with"]) >= FEWEST]; n = len(up); g = np.random.default_rng(9); DRAWS = 400; k = np.flatnonzero(ok & P["up"]); o = {t: {} for t in (0., .25, .5, 1.)}; se = []; unit = TARGET
    M = {}
    for _ in range(draws):
        Q = []
        for i in g.permutation(k):
            if len(Q) == n: break
            if P["block"][i] in {q["block"] for q in Q}: continue
            if i not in M: q = dict(clock=P["clock"][i], date=P["date"][i], place=P["place"][i], up=P["up"][i], x=P["x"][i], y=P["y"][i], block=P["block"][i]); M[i] = q | {"with": match(q, P, ok & (P["block"] != q["block"]), S)}
            if len(M[i]["with"]) >= FEWEST: Q.append(M[i])
        r = compare("", Q, P, F, show=False); se.append((r["d"], r["se"]))
        for t in o: v = verdict(r["d"] + t * unit, r["lo"] + t * unit, r["hi"] + t * unit, True, True); o[t][v] = o[t].get(v, 0) + 1
    se = np.array(se); print(f"TRIAL with {n} moments of the pool after an ascent, {draws} times: mean {se[:, 0].mean():+.4f}, spread {se[:, 0].std():.3f}, standard error as given {se[:, 1].mean():.3f}")
    for t in o: print(f"  planted {t * unit:+.3f}: " + ", ".join(f"{k} {v / draws:.0%}" for k, v in sorted(o[t].items())))


def nulls(text):
    """The null for all and after an ascent, as blind() prints them; the first counts took .016 and .029."""
    return (.016, .029) if MEND == "none" else tuple(float(text.split(a)[1].split("difference")[1].split("(")[0]) for a in ("54 after the call", "after an ascent only"))


def opened(data):
    P, ok, sd, S, F = prepare(data); Q = give(cases(data, 0., False), P, ok, S); O = {}
    for m in THEIRS:
        for q in cases(data, m, False): O.setdefault(q["i"], []).append(q["y"])
    E = [q for q in Q if len(O.get(q["i"], [])) >= 5]; g = np.random.default_rng(3); print("1. THE FINDING FROM OUR OWN SOUND: the call less the other moments of its encounter")
    def inside(name, E):
        d = np.array([q["y"] - np.mean(O[q["i"]]) for q in E]); w = weigh(g, [q["date"] for q in E]); D = (w * d).sum(1) / w.sum(1); lo, hi = np.percentile(D, [2.5, 97.5]); print(f"   {name}: {len(E)} encounters, {np.mean([q['y'] for q in E]):+.3f} and {np.mean([np.mean(O[q['i']]) for q in E]):+.3f}, difference {d.mean():+.3f} ({lo:+.3f} to {hi:+.3f})"); return lo
    lo = inside("all", E); inside("known", [q for q in E if q["set"] == "known"]); inside("new", [q for q in E if q["set"] == "new"]); inside("after an ascent", [q for q in E if q["up"]])
    print("2. AGAINST LIKE MOMENTS OF OTHER HOURS"); up = [q for q in Q if q["up"]]; r = compare("PRIMARY, after a heard ascent", up, P, F)
    import io, contextlib
    b = io.StringIO()
    with contextlib.redirect_stdout(b): blind(data)
    carried = "came up and now quiet" in b.getvalue() and float(b.getvalue().split("nothing came up")[1].split("difference")[1].split("(")[1].split(" to")[0]) > 0
    OFF = nulls(b.getvalue())[1]; v = verdict(r["d"], r["lo"], r["hi"], lo > 0, carried), verdict(r["d"] - OFF, r["lo"] - OFF, r["hi"] - OFF, lo > 0, carried); print(f"   VERDICT: {v[0]}; with the null of {OFF:+.3f} taken off: {v[1]}; so {v[0] if v[0] == v[1] else 'undecided'}"); compare("all calls", Q, P, F); compare("calls without a heard ascent", [q for q in Q if not q["up"]], P, F)
    for name, f in (("known", lambda q: q["set"] == "known"), ("new", lambda q: q["set"] == "new"), ("fast", lambda q: q["kind"] == "fast"), ("slower", lambda q: q["kind"] != "fast")): compare("  ascent, " + name, [q for q in up if f(q)], P, F); compare("  all, " + name, [q for q in Q if f(q)], P, F)
    print("3. WITHOUT A VOTE"); everyone = ok.copy(); g = np.random.default_rng(4)
    for what in ("steep", "back"): compare("ascent, " + what, up, P, lambda x, p: np.zeros(len(np.atleast_2d(x))), what); compare("all, " + what, Q, P, lambda x, p: np.zeros(len(np.atleast_2d(x))), what)
    for p in sorted(set(P["place"])): compare(f"  ascent, without {p}", [q for q in up if q["place"] != p], P, F); 
    d = np.array([(q["y"] - P["y"][q["with"]].mean()) if len(q["with"]) >= FEWEST else 0 for q in up]); k = np.argsort(-np.abs(d)); compare("ascent, without the ten that weigh most", [q for j, q in enumerate(up) if j not in k[:10]], P, F)
    with open(data / "scores.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow("case set kind clock place ascent after like like_moments others".split()); W.writerows([q["i"], q["set"], q["kind"], round(q["clock"], 1), q["place"], int(q["up"]), round(q["y"], 4), round(float(P["y"][q["with"]].mean()), 4) if len(q["with"]) else "", len(q["with"]), round(float(np.mean(O[q["i"]])), 4) if q["i"] in O else ""] for q in Q)


if __name__ == "__main__": {"blind": blind, "trial": trial, "open": opened}[sys.argv[1]](pathlib.Path(sys.argv[2]))
