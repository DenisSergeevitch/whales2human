"""Two checks of ../newcomer-course that count a turn twice, with the turn counted once. After the scores, no vote. See plan-seven.md

    python3 same_step.py passage stretches.csv   one_passage.py (T-3175). stretches.csv from ../newcomer-course/ship_drift.py ../whale-minutes/gulf/all
    python3 same_step.py steady                  allowed.py for two whales at once (T-2233), at the limits of still.py

One factor: the whales' own drifts are made smaller by one number until own drift and turn have the root mean square of what was heard, as in twice.py.
Whole spread: a spread of own drifts is sought that gives the heard spread once the turn is added, and the own drift of each whale is drawn from it"""
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "newcomer-course"))
import elsewhere as E                                    # noqa: E402
import family as F                                       # noqa: E402
import one_passage as O                                  # noqa: E402
import ships_gulf as G                                   # noqa: E402
import still as W                                        # noqa: E402
import turns_on as T                                     # noqa: E402

WAYS = ("counted twice", "one factor", "whole spread")
STEP, WIDE = 0.025, 1.5                                  # degrees a minute
RATES, WORLDS, TRIES = (0.1, 0.15, 0.175, 0.2, 0.225, 0.25, 0.3), 1000, 20000
PARTS = (1.0, 0.75, 0.5)


def rms(x):
    return np.sqrt((x ** 2).mean())


def grid(heard, v):
    """turn on a grid, share of each heard drift, either way round, and where each one lies"""
    k = np.arange(-round(WIDE / STEP), round(WIDE / STEP) + 1)
    p = np.exp(-(k * STEP / v) ** 2 / 2)
    i = np.round(heard / STEP).astype(int)
    m = abs(i).max() + len(k)
    seen = np.bincount(i + m, minlength=2 * m + 1).astype(float)
    return k, p / p.sum(), (seen + seen[::-1]) / 2 / len(i), i + m


class Own:
    """what is left of heard drifts when steady turns of this size are taken out"""

    def __init__(self, way, heard, v):
        self.way, self.heard = way, heard
        self.factor = np.sqrt(max(0.0, 1 - v * v / (heard ** 2).mean())) if way == "one factor" else 1.0
        if way == "whole spread":
            k, p, seen, i = grid(heard, v)
            own = np.full(len(seen), 1 / len(seen))
            for _ in range(400):
                both = np.convolve(own, p, "same")
                own *= np.convolve(np.where(seen > 0, seen / np.maximum(both, 1e-300), 0), p, "same")
            of = p * own[i[:, None] - k]
            self.upto, self.turn = np.cumsum(of / of.sum(1, keepdims=True), 1), k * STEP

    def draw(self, which, rng):
        if self.way != "whole spread":
            return self.heard[which] * self.factor
        flat = which.ravel()
        out, order = np.empty(len(flat), int), np.argsort(flat, kind="stable")
        there, first = np.unique(flat[order], return_index=True)
        for w, here in zip(there, np.split(order, first[1:])):
            out[here] = np.searchsorted(self.upto[w], rng.random(len(here)))
        return self.heard[which] - self.turn[np.minimum(out, len(self.turn) - 1)].reshape(which.shape)


def least_gap(heard, v):
    """can such a turn be in these drifts? Smallest possible gap between the heard spread of sizes and that of own drift and turn, over all own drifts"""
    k, p, seen, _ = grid(heard, v)
    m = len(seen) // 2
    size = lambda f: np.cumsum(np.r_[f[m], f[m + 1:] + f[:m][::-1]])     # noqa: E731
    A = np.empty((m + 1, m + 1))
    for j in range(m + 1):
        own = np.zeros(len(seen))
        own[[m - j, m + j]] = 1 if j == 0 else 0.5
        A[:, j] = size(np.convolve(own, p, "same"))
    b, one = size(seen), np.ones((m + 1, 1))
    return linprog(np.r_[np.zeros(m + 1), 1], np.block([[A, -one], [-A, -one]]), np.r_[b, -b], np.r_[np.ones(m + 1), 0][None], [1], method="highs").fun


def entrance(job):
    """mean product that whales at the entrance would show with this turn, signs by chance"""
    way, v, x = job
    rng, n, r = np.random.default_rng([51, WAYS.index(way), round(1000 * v)]), len(x), np.unique(x[:, 1], return_inverse=True)[1]
    own = Own(way, np.r_[x[:, 4], x[:, 6]], v).draw(np.broadcast_to(np.arange(2 * n), (WORLDS, 2 * n)), rng) * rng.choice([-1, 1], (WORLDS, 2 * n))
    t = rng.normal(0, v, (WORLDS, r.max() + 1))[:, r]
    a, b = (np.clip((own[:, s] + t) / x[:, e], -W.CUT, W.CUT) for s, e in ((slice(n), 5), (slice(n, None), 7)))
    return ((a * b) @ x[:, 8] / x[:, 8].sum()).mean()


def inside(job):
    """share of tries in which strangers inside the Gulf with this turn are as much alike as the whales, as ships_gulf.tries"""
    way, v, (P, pr, pe, q) = job
    rng, n = np.random.default_rng([52, WAYS.index(way), round(1000 * v)]), TRIES
    pool = np.unique(np.concatenate([m for *_, near in P for m in near]))
    real, others = Own(way, np.array([d[0] for _, _, a, b, _ in P for d in (a, b)]), v), Own(way, pr[pool], v)
    t, up, down = {}, np.zeros(n), np.zeros(n)
    for i, (key, c, a, b, near) in enumerate(P):
        o = [(j, e, m) for j, e, m in ((2 * i + 1, b[1], near[0]), (2 * i, a[1], near[1])) if len(m)]
        if not o:
            continue
        r = t.setdefault(key, rng.normal(0, v, n))
        side = rng.integers(len(o), size=n)
        for s, (j, e, m) in enumerate(o):
            w = np.flatnonzero(side == s)
            k = m[rng.integers(len(m), size=len(w))]
            y = c * np.clip((real.draw(np.full(len(w), j), rng) + r[w]) / e, -W.CUT, W.CUT) * np.clip((others.draw(np.searchsorted(pool, k), rng) + r[w]) / pe[k], -W.CUT, W.CUT)
            up[w] += y
            down[w] += abs(y)
    return (up / down >= q).mean()


def steady():
    data, X = G.together(), {}
    for near in (90, 30):
        W.NEAR = near
        X[near] = W.pairs(W.GROUPS["entrance"])
    P, pr, _, q = data
    print(f"T-2233: {len(P)} pairs inside the Gulf, likeness {q:+.3f}. A steady turn in every recording, rates normal, by root mean square in degrees a minute")
    with Pool(4) as pool:
        M = dict(zip([(n, w) for n in X for w in WAYS], np.reshape(pool.map(entrance, [(w, v, X[n]) for n in X for w in WAYS for v in RATES]), (-1, len(RATES)))))
        most = {(n, w): np.interp(F.limit(X[n], W.alike(X[n]))[3], m, RATES) for (n, w), m in M.items()}
        reach = dict(zip(most, pool.map(inside, [(w, v, data) for (_, w), v in most.items()])))
        table = np.reshape(pool.map(inside, [(w, v, data) for v in RATES for w in WAYS]), (-1, len(WAYS)))
        heard = {"entrance": np.r_[X[90][:, 4], X[90][:, 6]], "pairs inside": np.array([d[0] for _, _, a, b, _ in P for d in (a, b)]), "strangers inside": pr[np.unique(np.concatenate([m for *_, near in P for m in near]))]}
        gaps = np.reshape(pool.starmap(least_gap, [(h, v) for v in RATES for h in heard.values()]), (-1, len(heard)))
    for n in X:
        print(f"  whales at the entrance less than {n} degrees apart hide a turn of up to: " + ", ".join(f"{most[n, w]:.2f} {w}, our likeness in {reach[n, w]:.1%}" for w in WAYS))
    print("  our likeness inside reached in: " + "; ".join(f"at {v} " + ", ".join(f"{s:.1%}" for s in r) for v, r in zip(RATES, table)) + " (" + ", ".join(WAYS) + ")")
    print("  smallest gap to the heard drifts, limits " + ", ".join(f"{1.36 / np.sqrt(len(h)):.3f} {name}" for name, h in heard.items()) + ": " + "; ".join(f"at {v} " + ", ".join(f"{g:.3f}" for g in r) for v, r in zip(RATES, gaps)))


def own(C, V):
    """new whales and hunters with their own part only, and what is left of each"""
    old, new = np.concatenate([[h[1] for h in c[3]] for c in C]), np.array([c[2][0] for c in C])
    a, b = (np.sqrt(max(0.0, 1 - rms(V[:, k]) ** 2 / 3600 / (x ** 2).mean())) for k, x in ((0, old), (1, new)))
    return [(*c[:2], (c[2][0] * b, c[2][1]), [(h[0], h[1] * a, *h[2:]) for h in c[3]]) for c in C], a, b


def drawn(job):
    C, u, s, V, once, n, seed = job
    return (T.tries(own(C, V)[0] if once else C, u, lambda r: V[r.integers(len(V))], n, seed) >= s).mean()


def passage(path):
    R = E.load([E.HERE.parent / f"{x}.csv.gz" for x in E.INSIDE])
    C = E.cases(R)
    u = E.encounters(C, R)
    a, b = E.parts(C)
    s, rows, rng = a.sum() / b.sum(), list(csv.DictReader(open(path))), np.random.default_rng(43)
    print(f"T-3175: {len(C)} new whales of the Gulf, likeness {s:+.3f}, ships {O.LAG} s apart. Strangers as much alike in, and with passages drawn again 95% below")
    print(f"heard drifts, root mean square in degrees a minute: hunters {60 * rms(np.concatenate([[h[1] for h in c[3]] for c in C])):.2f}, new whales {60 * rms(np.array([c[2][0] for c in C])):.2f}")
    with Pool(4) as pool:
        for name, left in (("all passages", None), (f"without {O.LEFT_OUT}", O.LEFT_OUT)):
            K = {(r["recorder"], r["recording"], r["ship"], float(r["from_s"])): float(r["left_over"]) for r in rows if float(r["by_wrong_place"]) < T.STEADY and r["recording"] != left}
            Q = [(k[:3], v, K[(*k[:3], k[3] + O.LAG)]) for k, v in sorted(K.items()) if (*k[:3], k[3] + O.LAG) in K]
            who, V = np.unique([str(p[0]) for p in Q], return_inverse=True)[1], np.array([p[1:] for p in Q])
            again = [np.concatenate([np.flatnonzero(who == p) for p in rng.integers(who.max() + 1, size=who.max() + 1)]) for _ in range(200)]
            print(f"  {name}: {len(V)} pairs, ships leave over {rms(V[:, 0]):.2f} and {rms(V[:, 1]):.2f}")
            for part, once in ((1.0, False), *((p, True) for p in PARTS)):
                x = pool.map(drawn, [(C, u, s, V * part, once, 2000, 100 + i) for i in range(4)])
                y = pool.map(drawn, [(C, u, s, V[k] * part, once, 400, 200 + i) for i, k in enumerate(again)], chunksize=10)
                f = own(C, V * part)[1:]
                note = f", own part left {f[0]:.2f} and {f[1]:.2f}" + (". LARGER THAN ALL THAT WAS HEARD, cannot be there" if min(f) == 0 else "") if once else ""
                print(f"    {f'counted once, {part:.0%} of what ships leave over' if once else 'counted twice'}: {np.mean(x):.1%} ({np.percentile(y, 95):.1%}){note}", flush=True)


if __name__ == "__main__":
    steady() if sys.argv[1] == "steady" else passage(sys.argv[2])
