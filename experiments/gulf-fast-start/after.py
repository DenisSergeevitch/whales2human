#!/usr/bin/env python3
"""After a call, do several whales go down? The count of plan-after.md, on the sound that the third count of plan.md has kept.

    KEEP=folder python3 after.py calls.csv around.csv after.csv    whales that leave in the next quarter hour and the forecast from the sound before, at the call and at 30 other moments
    KEEP=folder python3 after.py pictures calls.csv after.csv FOLDER   two pictures for every encounter, for the blind look
    python3 after.py count after.csv [FOLDER]                      the count, with the look in FOLDER/words.txt
    python3 after.py fit practice-hours.csv                        the weights of the forecast, from practice hours without a vote near them

KEEP: the folder that `leaving.py around` filled.
"""
import csv, os, sys
import numpy as np
from numba import njit
from multiprocessing import Pool
import leaving as l
from score import DEPTH, PLACES, key, load

BEFORE, LONG = 4080., 8400.                      # s of sound before the call, and all of it
PIECE, LEAST, NEXT = 12, 7., 12                  # columns of 5 s in a piece, least score, bins to the next piece
WAYS = np.arange(-20, 21) / 10.                  # ms/s
SLOPE = .3                                       # ms/s: from here on a piece goes up or down
QUARTER, KNOWN = 900., 30.                       # s: the time that is forecast; a piece is known half a minute after its middle
MOMENTS = np.arange(-36, 54, 3) * 60.            # s from the call
WEIGHTS = (-8.40, 1.63, 1.02)                      # of 1, ln(1 + pieces in half an hour), share going up in a quarter hour


@njit(cache=True)
def best(A, N, WAYS):
    """For every start and every delay at the middle the best straight piece of a minute: score and way."""
    nt, nd = A.shape; C = np.full((nt, nd), np.nan, np.float32); K = nt - PIECE + 1; B = np.full((K, nd), -9., np.float32); W = np.zeros((K, nd), np.float32)
    for k in range(nt):
        for d in range(l.LOW, nd - 1):
            m = N[k, d - 1] + N[k, d] + N[k, d + 1]
            if m >= 3: C[k, d] = min(max((A[k, d - 1] + A[k, d] + A[k, d + 1]) / np.sqrt(m), -l.MOST), l.MOST)
    for k in range(K):
        for d in range(2 * l.LOW, nd - 1):
            for v in WAYS:
                p = 0.; m = 0
                for i in range(PIECE):
                    x = int(np.floor(d + v * (i - (PIECE - 1) / 2.) * l.COLUMN / l.BIN + .5))
                    if l.LOW <= x < nd - 1 and C[k + i, x] == C[k + i, x]: p += C[k + i, x]; m += 1
                if m >= 8 and p / np.sqrt(m) > B[k, d]: B[k, d] = p / np.sqrt(m); W[k, d] = v
    return B, W


def pieces(A, N):
    """Middle in s and way of every piece, the best first, none that starts within 25 s and 12 bins of a better one."""
    B, W = best(A, N, WAYS); k, d = np.nonzero(B >= LEAST); used = np.zeros(B.shape, bool); out = []
    for i in np.argsort(-B[k, d], kind="stable"):
        a, b = k[i], d[i]
        if not used[a, b]: out.append((a * l.COLUMN + 30., float(W[a, b]))); used[max(0, a - 5):a + 6, max(0, b - NEXT):b + NEXT + 1] = True
    return np.array(sorted(out)).reshape(-1, 2)


def heard(P, s):
    """What is known at the moment s: ln(1 + pieces in half an hour), share of those going up in a quarter hour (three more in the denominator)."""
    half = (P[:, 0] > s - KNOWN - 1800) & (P[:, 0] <= s - KNOWN); late = half & (P[:, 0] > s - KNOWN - QUARTER)
    return 1., float(np.log(1 + half.sum())), float((P[late, 1] <= -SLOPE + 1e-6).sum() / (late.sum() + 3))


def moments(z, long, H, S):
    """Whales that leave in the quarter hour after each moment, and what was heard before it. turned: the same with time turned round, where no echo can be."""
    n = int(long / l.COLUMN); hole = np.array([(q == 0).mean() > .95 for q in np.array_split(z["L"], n)]); o = []
    for name, sign in (("", 1), ("turned", -1)):
        A, N = l.table(z, long, sign); P = pieces(A, N); at = np.array([x[0] * l.COLUMN for x in l.whales(A, N, H)])
        for s in S:
            _, f, u = heard(P, s); q = P[(P[:, 0] > s) & (P[:, 0] <= s + 300), 1]; k = slice(int((s - KNOWN - 1800) / l.COLUMN), int((s + QUARTER + 240) / l.COLUMN))
            o.append(dict(turned=name, moment=int(s), whole=int(not hole[max(0, k.start):k.stop].any()), leave=int(((at > s) & (at <= s + QUARTER)).sum()), pieces=round(np.exp(f) - 1), rising=round(u, 4), up=int((q <= -SLOPE + 1e-6).sum()), level=int((np.abs(q) < SLOPE - 1e-6).sum()), down=int((q >= SLOPE - 1e-6).sum())))
    return o


def one(a):
    r, clock = a; z = l.span(r["deployment"], clock, BEFORE, LONG - BEFORE)
    return [dict({k: r[k] for k in ("encounter", "call", "deployment", "kind")}, **dict(m, moment=int(m["moment"] - BEFORE))) for m in moments(z, LONG, DEPTH[r["deployment"]] - 10, MOMENTS + BEFORE)]


def main(calls, around, out):
    clock = {key(r): l.middle(r) for r in load(calls)}; J = [(r, clock[r["call"]]) for r in csv.DictReader(open(around))]
    with Pool(4) as p: R = [x for o in p.imap(one, J, chunksize=1) for x in o]
    with open(out, "w", newline="") as f: W = csv.DictWriter(f, list(R[0]), lineterminator="\n"); W.writeheader(); W.writerows(R)
    print(len(J), "encounters")


def forecast(R): return np.array([np.exp(WEIGHTS[0] + WEIGHTS[1] * np.log(1 + float(r["pieces"])) + WEIGHTS[2] * float(r["rising"])) for r in R])


def fit(path):
    """The weights: Poisson regression of the whales that leave in a quarter hour, ridge of 1 on the last two."""
    R = [r for r in csv.DictReader(open(path)) if r["turned"] == "" and r["whole"] == "1" and r["near_a_vote"] == "0"]; X = np.array([[1., np.log(1 + float(r["pieces"])), float(r["rising"])] for r in R]); y = np.array([float(r["leave"]) for r in R]); b = np.array([np.log(y.mean()), 0., 0.]); D = np.diag([0., 1., 1.])
    for _ in range(100): m = np.exp(X @ b); b = b + np.linalg.solve((X * m[:, None]).T @ X + D, X.T @ (y - m) - D @ b)
    print(len(R), "moments in", len({r["hour"] for r in R}), "hours, weights", b.round(2))


def value(r, name): return np.array([float(q[name]) for q in r])


def draw_lots(name, E, seen, all_of, near=None, draws=100000):
    """The sum at the calls against draws of one moment from each encounter, the call's among them."""
    g = np.random.default_rng(1); x = np.zeros(draws)
    for r in E: s = value(r, "moment"); x += g.choice(all_of(r)[(value(r, "whole") == 1) & ((s == 0) | (True if near is None else near(s)))], draws)
    p = float((x >= seen - 1e-9).mean()); print(f"{name}: {seen:.1f} at the call, {x.mean():.1f} at a moment drawn by lot, p = {p:.2g}"); return p


def count(path, words=None):
    R = list(csv.DictReader(open(path))); C = list(dict.fromkeys(r["call"] for r in R)); T = {q: [x for x in ([r for r in R if r["turned"] == q and r["call"] == c] for c in C) if next(m for m in x if m["moment"] == "0")["whole"] == "1"] for q in ("", "turned")}; E = T[""]
    leave = lambda r: value(r, "leave"); more = lambda r: np.maximum(0, leave(r) - 1); far = lambda r: (np.abs(value(r, "moment")) >= QUARTER) & (value(r, "whole") == 1); c = sum(leave(r)[far(r)].sum() for r in E) / sum(forecast(r)[far(r)].sum() for r in E); lam = lambda r: c * forecast(r); rest = lambda r: lam(r) - 1 + np.exp(-lam(r)); at = lambda f, E=E: float(sum(f(r)[value(r, "moment") == 0].sum() for r in E)); lots = lambda name, f, E=E, near=None: draw_lots(name, E, at(f, E), f, near)
    print(f"{len(E)} encounters. The forecast is multiplied by {c:.2f}, so that it is right on average a quarter hour and more away from the calls.\nIn the quarter hour after the call {at(leave):.0f} whales leave the surface, forecast {at(lam):.1f}. Beyond the first of each encounter {at(more):.0f}, forecast {at(rest):.1f}\n")
    p = [lots("beyond the first, less the forecast, all moments", lambda r: more(r) - rest(r)), lots("the same, only moments whose quarter hour ends before the call", lambda r: more(r) - rest(r), near=lambda s: s <= -QUARTER)]
    g = np.random.default_rng(1); x = sum(np.maximum(0, g.poisson(lam(r)[value(r, "moment") == 0][0], 100000) - 1) for r in E); p.append(float((x >= at(more)).mean())); print(f"whales that leave one by one, as often as forecast: {x.mean():.1f} beyond the first, p = {p[2]:.2g}"); d = np.array([(more(r) - rest(r))[value(r, "moment") == 0][0] for r in E]); b = g.choice(d, (100000, len(d))).mean(1); print(f"more than forecast for each call: {d.mean():+.2f}, 95% limits {np.percentile(b, 2.5):+.2f} to {np.percentile(b, 97.5):+.2f}"); eye = True
    if words: eye = by_eye(words) <= .05
    print("\nVERDICT on whales beyond the first after a call:", "held" if max(p) <= .01 and eye else "not held", "" if words else "(the eye has not looked yet)", "\n\nWithout a vote"); lots("all whales, less the forecast", lambda r: leave(r) - lam(r)); lots("all whales", leave); lots("time turned round, all whales", leave, T["turned"])
    for k in ("fast", "slower"): lots(f"after a {k} call, beyond the first, less the forecast", lambda r: more(r) - rest(r), [r for r in E if r[0]["kind"] == k])
    for f, of in (("place", lambda r: PLACES[r[0]["deployment"]]["place"]), ("season", lambda r: r[0]["deployment"][:5])):
        for x in sorted({of(r) for r in E}): Q = [r for r in E if of(r) == x]; print(f"  {f} {x}: {len(Q)} encounters, {at(leave, Q):.0f} whales leave, forecast {at(lam, Q):.1f}; beyond the first {at(more, Q):.0f}, forecast {at(rest, Q):.1f}")
    M = [f"{m / 60:.0f}:" for m in value(E[0], "moment")]; print("by the moment, minutes from the call: whales that leave in the next quarter hour / forecast\n  " + " ".join(f"{m}{a:.0f}/{b:.0f}" for m, a, b in zip(M, sum(map(leave, E)), sum(map(lam, E)))))
    for w in ("up", "down"): print(f"share of pieces going {w} in the five minutes from there on\n  " + " ".join(f"{m}{a:.0%}" for m, a in zip(M, sum(value(r, w) for r in E) / np.maximum(1, sum(value(r, q) for r in E for q in ("up", "level", "down"))))))


def picture(a):
    r, clock, s = a; z = l.span(r["deployment"], clock, BEFORE, LONG - BEFORE); A, N = l.table(z, LONG); k = int((BEFORE + s - 60) / l.COLUMN); return (A / np.maximum(N, 1))[k:k + 240]


def pictures(calls, path, folder):
    """Two pictures of 20 minutes for every encounter, from a minute before the call and from a minute before another moment drawn by lot. Order by lot, no label."""
    import pathlib, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from scipy.ndimage import gaussian_filter
    clock = {key(r): l.middle(r) for r in load(calls)}; R = [r for r in csv.DictReader(open(path)) if r["turned"] == "" and r["whole"] == "1"]; g = np.random.default_rng(20261225); J = []
    for c in dict.fromkeys(r["call"] for r in R):
        far = [r for r in R if r["call"] == c and abs(float(r["moment"])) >= QUARTER]; own = [r for r in R if r["call"] == c and r["moment"] == "0"]
        if own and far: J += [(own[0], clock[c], 0.), (far[0], clock[c], float(g.choice([float(r["moment"]) for r in far])))]
    order = g.permutation(len(J)); folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True)
    with Pool(4) as p: D = p.map(picture, [J[i] for i in order], chunksize=1)
    with open(folder / "key.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["number", "call", "moment"]); W.writerows((n + 1, J[i][0]["call"], J[i][2]) for n, i in enumerate(order))
    for p in range(0, len(D), 6):
        fig, ax = plt.subplots(3, 2, figsize=(20, 18), dpi=70)
        for a in ax.flat: a.axis("off")
        for n, a in zip(range(p, min(p + 6, len(D))), ax.flat): M = gaussian_filter(D[n].T, (1., 1.)); a.axis("on"); a.imshow(M, origin="upper", aspect="auto", extent=[-1, 19, l.FAR, 0], cmap="Blues", vmin=0, vmax=max(.35, np.percentile(M[25:], 99.7)), interpolation="nearest"); a.axvline(0, c="#f47230", lw=1); a.axvline(15, c="#f47230", lw=1); a.set_title(n + 1, loc="left", fontsize=12); a.set_xticks(range(-1, 20)); a.grid(alpha=.25)
        plt.tight_layout(pad=.5); plt.savefig(folder / f"after{p // 6 + 1:02d}.png"); plt.close(fig)
    print(len(D), "pictures")


def by_eye(folder):
    """Lines that leave the surface between the two marks, as the blind look counted them (words.txt: number of the picture, number of lines). Pictures of an encounter are swapped by lot."""
    said = dict(map(str.split, open(os.path.join(folder, "words.txt")))); D = {}
    for r in csv.DictReader(open(os.path.join(folder, "key.csv"))): D.setdefault(r["call"], {})[float(r["moment"]) == 0] = max(0, int(said[r["number"]]) - 1)
    d = np.array([x[True] - x[False] for x in D.values()]); g = np.random.default_rng(1); n = np.zeros(100000)
    for x in d[d != 0]: n += x * g.choice([-1, 1], 100000)
    p = float((n >= d.sum()).mean()); print(f"by eye: {sum(x[True] for x in D.values())} lines beyond the first after the calls, {sum(x[False] for x in D.values())} after the other moments, p = {p:.2g}"); return p


if __name__ == "__main__": {"count": count, "fit": fit, "pictures": pictures}[sys.argv[1]](*sys.argv[2:]) if sys.argv[1] in ("count", "fit", "pictures") else main(*sys.argv[1:4])
