#!/usr/bin/env python3
"""After a call, do the whales below go down? The counts of plan.md.

    python3 turn.py lines KEEP calls.csv around.csv FOLDER     every minute of an echo line and every whale that leaves the surface, from the sound that around.py kept: FOLDER/encounters.csv, pieces.csv, turned.csv and leaving.csv
    python3 turn.py learn FOLDER weights.csv                   the weights of the forecast from the whales' own past, from the encounters that were known before
    python3 turn.py moments FOLDER weights.csv                 what every count sees at the call and at the other moments: FOLDER/moments.csv
    python3 turn.py count FOLDER                               the counts

FOLDER: known (the encounters of T-2886) or new.
"""
import csv, pathlib, sys
from multiprocessing import Pool
import numpy as np

import sea
import after as a
import leaving as l
from score import DEPTH, PLACES, key, load

BEFORE, LONG = a.BEFORE, a.LONG                  # s of sound before the call, and all of it
NEXT, OFF, BEND = 95., 14., 1.                   # two pieces are one line: at most so many s apart, so many ms beside the way, ways so many ms/s apart
SLOPE = .3                                       # ms/s: from here on a piece rises or sinks
FROM, TO = 360., 1080.                           # s after the moment: what is counted
BESIDE, FURTHER = 60., 180.                      # ms and s: what is left out with the longest sinking line
OTHERS = np.r_[np.arange(-48, -14, 3), np.arange(15, 55, 3)] * 60.           # the other moments, s from the call
PAST, SPAN, KNOWN = 6, 360., 30.                 # spans of s before a moment, known half a minute before it
EARLY = -1800.                                   # the past reaches back 36 min, so its count begins 30 min before the call
LEAVE = 360., 720.                               # s after the moment: the whales that leave the surface
LEAST, DRAWS = 5, 100000                         # other moments that an encounter needs, draws by lot
RIDGE = 300.
NEARER = 2. / 1000.                              # 1/s: a whale that swims straight at the microphone with 2 m/s from 1,000 m away shortens the way by this share; its echo comes later by the same share


# ---------------------------------------------------------------- from sound to lines
def pieces(A, N):
    """Every straight minute of an echo line (rule 2): s from the call, delay in ms, way in ms/s, score."""
    B, W = a.best(A, N, a.WAYS); k, d = np.nonzero(B >= a.LEAST); used = np.zeros(B.shape, bool); out = []
    for i in np.argsort(-B[k, d], kind="stable"):
        x, y = k[i], d[i]
        if not used[x, y]: out.append((x * l.COLUMN + 30. - BEFORE, y * l.BIN, float(W[x, y]), float(B[x, y]))); used[max(0, x - 5):x + 6, max(0, y - a.NEXT):y + a.NEXT + 1] = True
    return np.array(sorted(out)).reshape(-1, 4)


def lines(P):
    """The line to which every piece belongs (rule 3), named by the first of its pieces."""
    up = list(range(len(P)))
    def root(i):
        while up[i] != i: i = up[i]
        return i
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            wait = P[j, 0] - P[i, 0]
            if wait > NEXT: break
            if wait > 0 and abs(P[i, 2] - P[j, 2]) <= BEND + 1e-6 and abs(P[j, 1] - P[i, 1] - (P[i, 2] + P[j, 2]) / 2 * wait) <= OFF + 1e-6: p, q = root(i), root(j); up[max(p, q)] = min(p, q)
    return np.array([root(i) for i in range(len(P))], int)


def mirrored(B, P):
    """Pieces of the sound turned round that lie where a piece P of the sound as it is lies: an echo so loud that it is a click itself, with its own click before it."""
    return np.array([bool((np.abs(P[k, 1] + P[k, 2] * (b[0] - P[k, 0]) - b[1]) <= OFF + 1.).any()) for b in B for k in [np.abs(P[:, 0] - b[0]) <= 60]], bool)


def one(job):
    r, path = job; y = np.load(path); z = {k: y[k] for k in ("L", "t", "s")}; n = int(LONG / l.COLUMN); hole = np.array([(q == 0).mean() > .95 for q in np.array_split(z["L"], n)]); o = []
    for sign in (1, -1): A, N = l.table(z, LONG, sign); o.append((pieces(A, N), [(x[0] * l.COLUMN - BEFORE, x[1]) for x in l.whales(A, N, DEPTH[r["deployment"]] - 10)] if sign > 0 else []))
    return r, np.flatnonzero(hole), np.histogram(z["t"] - BEFORE, np.arange(-BEFORE, LONG - BEFORE + 1, 30.))[0], o


def write(path, head, rows):
    with open(path, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(head); W.writerows(rows)


def make(keep, calls, around, folder):
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); clock = {key(r): l.middle(r) for r in load(calls)}; kept = {}; E, P, T, G = [], [], [], []
    for f in pathlib.Path(keep).glob(f"*_{BEFORE:.0f}.npz"): d, c, _ = f.stem.rsplit("_", 2); kept.setdefault(d, []).append((float(c), f))
    J = [(r, min(kept[r["deployment"]], key=lambda x: abs(x[0] - clock[r["call"]]))) for r in csv.DictReader(open(around))]; assert all(abs(x[0] - clock[r["call"]]) < .1 for r, x in J)
    with Pool(4) as pool:
        for n, (r, hole, clicks, ((p, gone), (back, _))) in enumerate(pool.imap(one, [(r, x[1]) for r, x in J], chunksize=1)):
            E.append([n, r["call"], r["deployment"], r["kind"], round(clock[r["call"]], 3), " ".join(map(str, hole)), " ".join(map(str, clicks))]); short = lambda x: [n, int(x[0]), round(x[1], 1), round(x[2], 1), round(x[3], 1)]; P += map(short, p); T += map(short, back); G += [[n, int(x), round(float(s), 2)] for x, s in gone]
    for name, head, rows in (("encounters", "encounter call deployment kind clock holes clicks", E), ("pieces", "encounter at ms way score", P), ("turned", "encounter at ms way score", T), ("leaving", "encounter at score", G)): write(folder / f"{name}.csv", head.split(), rows)
    print(len(E), "encounters,", len(P), "pieces of lines,", len(T), "with time turned round,", len(G), "whales that leave the surface")


# ---------------------------------------------------------------- what every count sees
def net(way): return float(((way >= SLOPE - 1e-6).sum() - (way <= -SLOPE + 1e-6).sum()) / (len(way) + 3))


def steep(ms, way):
    """The net way, but a piece sinks or rises only if it is too steep for a whale that just swims nearer or away (rule 4)."""
    least = np.maximum(SLOPE, NEARER * ms) - 1e-6; return float(((way >= least).sum() - (way <= -least).sum()) / (len(way) + 3))


def others(P, n, k):
    """The net way of the window k without the longest sinking line and what lies near its path (rule 6)."""
    sink = {i: int(((n == i) & k & (P[:, 2] >= SLOPE - 1e-6)).sum()) for i in np.unique(n[k])}; best = max(sink, key=lambda i: (sink[i], -i), default=None)
    if best is None or not sink[best]: return net(P[k, 2])
    at = np.unique(P[n == best, 0]); ms = np.array([P[(n == best) & (P[:, 0] == t), 1].mean() for t in at]); first, last = [P[(n == best) & (P[:, 0] == t), 2].mean() for t in (at[0], at[-1])]; t = P[:, 0]
    path = np.where(t < at[0], ms[0] + first * (t - at[0]), np.where(t > at[-1], ms[-1] + last * (t - at[-1]), np.interp(t, at, ms))); near = (np.abs(P[:, 1] - path) <= BESIDE) & (t >= at[0] - FURTHER) & (t <= at[-1] + FURTHER)
    return net(P[k & ~near & (n != best), 2])


def past(P, clicks, m):
    """What was heard before the moment m, in six spans of six minutes: share rising, share sinking, ln(1 + pieces), ln(1 + clicks)."""
    o = []
    for b in range(PAST):
        hi = m - KNOWN - b * SPAN; w = P[(P[:, 0] > hi - SPAN) & (P[:, 0] <= hi), 2]; q = int(round((hi - SPAN + BEFORE) / 30.)); c = clicks[max(0, q):max(0, q + int(SPAN / 30.))].sum(); o += [(w <= -SLOPE + 1e-6).sum() / (len(w) + 3), (w >= SLOPE - 1e-6).sum() / (len(w) + 3), np.log1p(len(w)), np.log1p(c)]
    return np.array(o, float)


def read(folder):
    """Every encounter: its row, the holes in its sound, its clicks in half minutes, its pieces with their lines, the same with time turned round and without mirror images, and the whales that leave the surface."""
    folder = pathlib.Path(folder); E = list(csv.DictReader(open(folder / "encounters.csv"))); part = lambda name, keys: {n: np.array([[float(r[k]) for k in keys] for r in rows]) for n, rows in groups(csv.DictReader(open(folder / f"{name}.csv"))).items()}; P, T, G = part("pieces", ("at", "ms", "way", "score")), part("turned", ("at", "ms", "way", "score")), part("leaving", ("at",)); none = np.zeros((0, 4))
    for r in E: n = r["encounter"]; p, t = P.get(n, none), T.get(n, none); r.update(holes=np.array([int(x) for x in r["holes"].split()], int), clicks=np.array([int(x) for x in r["clicks"].split()], int), pieces=p, lines=lines(p), turned=t[~mirrored(t, p)], leave=G.get(n, np.zeros((0, 1)))[:, 0])
    return E


def groups(rows):
    G = {}
    for r in rows: G.setdefault(r["encounter"], []).append(r)
    return G


def whole(r, a, b): return not ((r["holes"] * l.COLUMN - BEFORE + l.COLUMN > a) & (r["holes"] * l.COLUMN - BEFORE < b)).any()


def learn(folder, out):
    """Ridge regression of the net way on the past, at the other moments only."""
    X, Y, which = [], [], []
    for i, r in enumerate(read(folder)):
        P = r["pieces"]
        for m in OTHERS:
            if m >= EARLY and whole(r, m - 2190., m + TO): X.append(past(P, r["clicks"], m)); Y.append(net(P[(P[:, 0] > m + FROM) & (P[:, 0] <= m + TO), 2])); which.append(i)
    X, Y, which = np.array(X), np.array(Y), np.array(which); mean, sd = X.mean(0), X.std(0); Z = (X - mean) / sd; fit = lambda k: (Y[k].mean(), np.linalg.solve(Z[k].T @ Z[k] + RIDGE * np.eye(Z.shape[1]), Z[k].T @ (Y[k] - Y[k].mean()))); c, w = fit(np.ones(len(Y), bool)); left = np.zeros(len(Y))
    for i in np.unique(which): c1, w1 = fit(which != i); left[which == i] = Y[which == i] - c1 - Z[which == i] @ w1
    write(out, ["what", "minutes_before", "mean", "sd", "weight"], [["constant", "", 0, 1, round(float(c), 6)]] + [[k, f"{b * 6 + .5:g} to {b * 6 + 6.5:g}", round(float(mean[4 * b + j]), 5), round(float(sd[4 * b + j]), 5), round(float(w[4 * b + j]), 6)] for b in range(PAST) for j, k in enumerate(("share rising", "share sinking", "ln(1 + pieces)", "ln(1 + clicks)"))])
    print(f"{len(Y)} moments of {len(np.unique(which))} encounters. With the encounter itself left out, the past explains {1 - (left ** 2).sum() / ((Y - Y.mean()) ** 2).sum():.1%} of the net way 6 to 18 minutes later")


def moments(folder, weights):
    W = list(csv.DictReader(open(weights))); mean, sd, w = [np.array([float(r[k]) for r in W]) for k in ("mean", "sd", "weight")]; o = []
    for r in read(folder):
        P, G = r["pieces"], r["leave"]
        for m in sorted([0., *OTHERS]):
            k = (P[:, 0] > m + FROM) & (P[:, 0] <= m + TO); v = P[k, 2]; early = m < EARLY; q = r["turned"]; q = q[(q[:, 0] > m + FROM) & (q[:, 0] <= m + TO), 2]
            o.append([r["encounter"], int(m), int(whole(r, m - 1140., m + TO)), int(not early and whole(r, m - 2190., m + TO)), int((v <= -SLOPE + 1e-6).sum()), int((np.abs(v) < SLOPE - 1e-6).sum()), int((v >= SLOPE - 1e-6).sum()), round(net(v), 4), "" if early else round(float(w[0] + ((past(P, r["clicks"], m) - mean[1:]) / sd[1:]) @ w[1:]), 4), round(others(P, r["lines"], k), 4), round(steep(P[k, 1], v), 4), round(net(q), 4), int(((G > m + LEAVE[0]) & (G <= m + LEAVE[1])).sum())])
    write(pathlib.Path(folder) / "moments.csv", "encounter moment whole past_whole rising level sinking net foretold others steep turned leave".split(), o); print(len(o), "rows")


# ---------------------------------------------------------------- the counts
def table(folder, column, counts="whole", less=None):
    """For every encounter that counts: the value at the call, those at its other moments, and these moments."""
    T = {}
    for r in csv.DictReader(open(pathlib.Path(folder) / "moments.csv")):
        if r[counts] == "1": T.setdefault(r["encounter"], {})[int(r["moment"])] = float(r[column]) - (float(r[less]) if less else 0.)
    return {c: (v[0], np.array([v[m] for m in v if m]), np.array([m for m in v if m])) for c, v in T.items() if 0 in v and len(v) > LEAST}


def lots(T, which=None, draws=DRAWS):
    """Mean at the calls, mean and spread of draws of one moment from every encounter, the call among them, and the share of draws that reach the calls."""
    g = np.random.default_rng(1); x = np.zeros(draws); s = 0.; n = 0; far = []
    for c, (v, o, m) in T.items():
        o = o if which is None else o[which(m)]
        if len(o): b = np.r_[v, o]; x += b[g.integers(0, len(b), draws)]; s += v; n += 1; far.append(o.mean())
    return dict(n=n, seen=s / n, other=float(np.mean(far)), z=float((s - x.mean()) / x.std()), p=float((x >= s - 1e-9).mean())) if n else None


def tell(name, T, which=None, **k):
    q = lots(T, which, **k); print(f"{name}: {q['n']} encounters, {q['seen']:+.3f} after the call, {q['other']:+.3f} after other moments, z = {q['z']:.1f}, p = {q['p']:.2g}" if q else f"{name}: none"); return q


def count(folder):
    A, B, C, D, S = table(folder, "net"), table(folder, "net", "past_whole", "foretold"), table(folder, "others"), table(folder, "leave"), table(folder, "steep"); print("FIRST QUESTION: do the lines below go down 6 to 18 minutes after the call?"); p = [tell(*x)["p"] for x in (("1 net way", A), ("2 beyond what the past foretells", B), ("3 without the longest sinking line and what lies near its path", C), ("4 only lines too steep for swimming nearer", S))]
    d = np.array([v - o.mean() for v, o, _ in A.values()]); b = np.random.default_rng(2).choice(d, (20000, len(d))).mean(1); print(f"call less other moments {d.mean():+.3f}, 95% limits {np.percentile(b, 2.5):+.3f} to {np.percentile(b, 97.5):+.3f}\nVERDICT:", "held" if max(p[:2]) <= .01 else "not held", "| we may say", "whales" if p[2] <= .01 else "a whale", "| and", "down" if p[3] <= .01 else "down or nearer")
    s = [np.array([v for v, _, _ in A.values()]), [o for _, o, _ in A.values()]]; print(f"more lines sink than rise after {np.mean(s[0] > 0):.0%} of the calls and after {np.mean([np.mean(o > 0) for o in s[1]]):.0%} of the other moments, more rise than sink after {np.mean(s[0] < 0):.0%} and {np.mean([np.mean(o < 0) for o in s[1]]):.0%}")
    print("\nSECOND QUESTION: do whales leave the surface 6 to 12 minutes after the call?"); p = [tell(*x)["p"] for x in (("a against all other moments", D), ("b against those before the call", D, lambda m: m < 0))]; print(f"{sum(v for v, _, _ in D.values()):.0f} whales leave, {sum(o.mean() for _, o, _ in D.values()):.1f} at the other moments on average\nVERDICT:", "held" if max(p) <= .025 else "not held")
    print("\nWITHOUT A VOTE"); tell("net way against the moments before the call", A, lambda m: m < 0); tell("net way against those after it", A, lambda m: m > 0); tell("time turned round, where no echo can be", table(folder, "turned")); R = {r["encounter"]: r for r in csv.DictReader(open(pathlib.Path(folder) / "encounters.csv"))}
    for k in ("fast", "slower"): tell(f"after a {k} call", {c: v for c, v in A.items() if R[c]["kind"] == k})
    for x in sorted({PLACES[R[c]["deployment"]]["place"] for c in A}): tell(f"  place {x}", {c: v for c, v in A.items() if PLACES[R[c]["deployment"]]["place"] == x}); tell(f"  without {x}", {c: v for c, v in A.items() if PLACES[R[c]["deployment"]]["place"] != x})
    M = sorted([0, *map(int, OTHERS)]); print("net way of the 12 minutes from 6 minutes after each moment on, minutes from the call:\n  " + " ".join(f"{m // 60}:{100 * np.mean([v if not m else o[list(q).index(m)] for v, o, q in A.values() if not m or m in q]):+.0f}" for m in M))


if __name__ == "__main__": {"lines": make, "learn": learn, "moments": moments, "count": count}[sys.argv[1]](*sys.argv[2:])
