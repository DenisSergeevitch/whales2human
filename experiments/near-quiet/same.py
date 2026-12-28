"""Exploratory, made after the score, on the known recordings of the entrance. Is it one whale that calls less while another is near, or other whales?

    python3 same.py            five minutes, from the tables

A whale is followed from one recording to the next, 20 or 40 minutes later, by its direction (less than 8 degrees apart, nearest both ways)."""
from multiprocessing import Pool

import numpy as np

import near as N

STEP, WAIT, RIGHT = 8, 45, 0.7                  # degrees, minutes, share of links that join one whale (see the first lines of the output)
R = N.read(known=["2022", "2023", "2024"])
B, W, REC, Y, X = N.whales(R)
X = X[:, :1]
turn = N.turn


def chains(R):
    """a number for each whale, the same along a chain"""
    out, new, before = [None] * len(R), 0, []
    for i in sorted(range(len(R)), key=lambda i: (R[i][0], R[i][1])):
        s, t, _, h, _ = R[i]
        before = [p for p in before if p[0] == s and t - p[1] <= WAIT]
        lab = np.full(len(h), -1)
        for _, _, ph, pl in reversed(before):
            for j in range(len(h)):
                if lab[j] < 0 and len(ph):
                    k = np.argmin(abs(turn(ph - h[j])))
                    if abs(turn(ph[k] - h[j])) < STEP and np.argmin(abs(turn(h - ph[k]))) == j and pl[k] not in lab:
                        lab[j] = pl[k]
        for j in np.flatnonzero(lab < 0):
            lab[j], new = new, new + 1
        out[i] = lab
        before.append((s, t, h, lab))
    return np.concatenate([out[i] for i in range(len(R)) if len(R[i][3])])


L = chains(R)


def linked(shift):
    """share of whales with one in the same direction so many minutes later"""
    at = {(r[0], r[1]): r[3] for r in R}
    n = k = 0
    for (s, t), h in at.items():
        p = next((at[s, t + shift + d] for d in (0, 1, -1) if (s, t + shift + d) in at), None)
        if p is not None and len(h) and len(p):
            D = abs(turn(h[:, None] - p[None]))
            j, i = D.argmin(1), D.argmin(0)
            n, k = n + len(h), k + sum(D[a, j[a]] < STEP and i[j[a]] == a for a in range(len(h)))
    return k / n


def world(a):
    """nobody holds back: a whale has one rate along its chain, lower the more company it keeps. A share of the links joins two whales"""
    right, seed = a
    r, C, days = np.random.default_rng(seed), [[] for _ in R], {}
    m = (np.bincount(L, X[:, 0]) / np.bincount(L))[L]
    bad = r.random(len(L)) > right
    m[bad] = X[bad, 0]
    p, rec, H = 0.42 ** m, np.array(REC), np.concatenate([q[3] for q in R if len(q[3])])     # 0.42 gives the effect that is seen between the whales of a day
    for j, q in enumerate(B):
        days.setdefault(q, []).append(j)
    for J in map(np.array, days.values()):
        I = np.unique(rec[J])
        for _ in range(sum(len(R[i][4]) for i in I)):
            if r.random() < N.SHARE:
                j = r.choice(J, p=p[J] / p[J].sum())
                C[rec[j]].append(H[j] + r.normal(0, 2))
            else:
                C[r.choice(I)].append(r.uniform(-180, 180))
    y = N.whales(R, C)[3]
    return [N.Fit(b, W, y, X).interval(2, seed)[0][0] for b in (B, L)]


if __name__ == "__main__":
    a, c = linked(20), np.mean([linked(1440 * d) for d in (1, 2, 3, 5, 7)])
    print(f"a whale in the same direction 20 minutes later {a:.0%}, days later {c:.0%}. So about {(a - c) / (1 - c) / a:.0%} of the links join one whale")
    N.say("whales of one day compared", B, W, Y, X, draws=1000)
    N.say("one whale compared with itself", L, W, Y, X, draws=1000)
    g = [s != "2023" for s, *_ in B]
    pick = lambda v: [x for x, k in zip(v, g) if k]
    N.say("   without 2023", L[g], pick(W), Y[g], X[g], draws=1000)
    t = np.concatenate([[r[1]] * len(r[3]) for r in R])
    o = np.lexsort((t, L))
    e = o[1:][L[o][1:] == L[o][:-1]]
    k = o[:-1][L[o][1:] == L[o][:-1]]
    N.say("near one recording earlier, whales of one day", [B[i] for i in e], [W[i] for i in e], Y[e], X[k], draws=1000)
    for right in (1.0, RIGHT, 0.5):
        with Pool(8) as p:
            v = np.exp(np.array(p.map(world, [(right, s) for s in range(200)], chunksize=5)))
        print(f"nobody holds back, {right:.0%} of the links right: whales of one day x{np.median(v[:, 0]):.2f}, one whale with itself x{np.median(v[:, 1]):.2f}, this at x0.55 or less in {np.mean(v[:, 1] <= 0.55):.0%} of studies", flush=True)
