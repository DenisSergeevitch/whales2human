"""A second program, written from plan.md. It shares no code with score.py, the map or tools/s06.py and draws its own slides.

recount.py ROOT        ROOT holds S06/, clall.txt and retag.csv
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# tag: seconds added to its clock, second at which the tag came off, false depths (first and last second)
TAG = {"sw14_119a": (0, 33440, [(0, 1.2)]), "sw14_119b": (1870.17, 31580, [(0, 1.2), (1021.2, 1021.3), (2819.8, 2819.8)]),
       "sw15_061b": (0, 26800, [(0, 1.1)]), "sw15_061c": (3833.84, 21860, []),
       "sw15_078a": (0, 35570, [(0, 1.2), (3999.1, 3999.1)]), "sw15_078b": (1224.22, 1e9, [(0, 1.2), (3524.0, 3527.6)]), "sw15_078c": (2466.84, 16346, []),
       "sw15_090a": (0, 36851, []), "sw15_090b": (1449.72, 32480, [(0, 1.0)]), "sw15_091a": (0, 31520, []), "sw15_091b": (2011.47, 29540, [(0, 1.1)]),
       "sw16_133a": (0, 22280, [(0, 1.2), (29399.0, 29399.1)]), "sw16_133b": (109.28, 16260, [(0, 4.6), (70.5, 73.9), (8405.0, 8405.0), (20459.7, 20463.1)])}
CUE = ["clicking now", "began 1", "began 5", "stopped 1", "stopped 5", "a pause", "faster", "its own coda", "another's coda"]
KIND = ["deeper", "moves more", "towards"]
SLIDES, FEW = 400, 150


def clock(tag, s):
    s = np.asarray(s, float)
    return s + TAG[tag][0] + np.where((tag == "sw15_091a") & (s > 6432), 11.23, 0)


def read_depth(root, tag):
    m = loadmat(root / "S06" / f"{tag}prh{13 if tag == 'sw16_133b' else 10}.mat", variable_names=["p", "fs"])
    fs, p = m["fs"].item(), m["p"].ravel().astype(float)
    t = np.arange(len(p)) / fs
    bad = np.zeros(len(p), bool)
    for a, b in TAG[tag][2]:
        bad |= (t > a - 1.05) & (t < b + 1.05)
    p = np.where(bad, np.interp(t, t[~bad], p[~bad]), p)[t < TAG[tag][1]]
    s = np.arange(int((len(p) - 1) / fs))
    at = np.rint(clock(tag, s)).astype(int)
    full = np.arange(at[0], at[-1] + 1)
    return at[0], p[np.rint(s * fs).astype(int)][np.searchsorted(at, full, "right") - 1]


def age(events, s):
    """seconds since the last event at or before s"""
    e = np.concatenate([[-1e9], np.sort(events)])
    return s - e[np.searchsorted(e, s, "right") - 1]


def sounds(clicks, own, others, s):
    c = np.sort(clicks)
    upto = lambda t: np.searchsorted(c, t, "right")
    first = np.array([c[i] for i in range(len(c)) if i == 0 or c[i] - c[i - 1] >= 120])
    quiet, begun = age(c, s), age(first, s)
    steady = upto(s - quiet) - upto(s - quiet - 300) >= 100
    now, before = (upto(s) - upto(s - 60)) / 60, (upto(s - 60) - upto(s - 300)) / 240
    return np.column_stack([quiet <= 10, begun <= 60, begun <= 300, steady & (quiet > 30) & (quiet <= 90), steady & (quiet > 30) & (quiet <= 330),
                            steady & (quiet > 5) & (quiet <= 30), (now > 1.25 * before) & (before > .5) & (quiet <= 10), age(own, s) <= 60, age(others, s) <= 60]).astype(float)


def copies(a, b):
    """first clicks, on both lists, of five clicks in the same rhythm"""
    ga, gb, A, B = np.diff(a), np.diff(b), set(), set()
    for i in range(len(ga) - 3):
        g = ga[i:i + 4]
        if min(g) > .2:
            j = np.searchsorted(b, a[i] - 3)
            while j < len(gb) - 3 and b[j] < a[i] + 3:
                if abs(gb[j] - g[0]) < .002 and abs(gb[j:j + 4] - g).max() < .002:
                    A.add(a[i]), B.add(b[j])
                j += 1
    return A, B


def dives(z):
    deep, out, i = z >= 10, [], 0
    edges = np.flatnonzero(np.diff(np.concatenate([[0], deep.astype(int), [0]])))
    for a, b in edges.reshape(-1, 2):
        if a > 60 and b < len(z) and z[a:b].max() >= 200:
            out.append((a, b, a + np.flatnonzero(z[a:b] >= .8 * z[a:b].max())[-1]))
    return out


def moments(z, back=0):
    """seconds, change of depth, what the forecast knows of the whale's own movement"""
    T, X, before = [], [], None
    for a, b, _ in dives(z):
        top = np.maximum.accumulate(z[a:b])
        for t in range(a + 300, b - 60, 10):
            s = t - back
            if z[t] >= 200 and s >= 180:
                v = [(z[s] - z[s - n]) / n for n in (10, 30, 60, 180)]
                lt = np.log(t - a)
                X.append([1, *v, *map(abs, v), z[s] / 500, (z[s] / 500) ** 2, (top[s - a] - z[s]) / 100, lt, lt * lt, float(before is None), 0 if before is None else (before - z[s]) / 500])
                T.append(t)
        before = z[a:b].max()
    T = np.array(T, int)
    return T, z[T + 60] - z[T], np.array(X)


class World:
    """the map on given depth tracks"""
    def __init__(self, S, z, back=0, y=None):
        self.S, self.z, self.row = S, z, {}
        for x in TAG:
            t, dy, X = moments(z[x], back)
            own = np.column_stack([S.cue[x][t][:, :6], np.zeros(len(t))]) if x in S.cue else np.column_stack([np.zeros((len(t), 6)), np.ones(len(t))])
            self.row[x] = [t, dy if y is None else dy + y[x][t + 60] - y[x][t], np.column_stack([X, own])]
        self.err = {}
        for size in (False, True):
            for day in {x[:8] for x in TAG}:
                X, v = (np.concatenate([self.row[x][k] for x in TAG if x[:8] != day]) for k in (2, 1))
                v = np.abs(v) if size else v
                full = np.linalg.lstsq(np.vstack([X, np.eye(X.shape[1])]), np.concatenate([v, np.zeros(X.shape[1])]), rcond=None)[0]
                weight = 1 / np.mean((v - X @ full) ** 2)
                for x in TAG:
                    if x[:8] == day:
                        t, w, X1 = self.row[x]
                        self.err[x, size] = (np.abs(w) if size else w) - X1 @ full, weight

    def design(self, kind, by=None, late=0, move=None):
        """columns: 1, five of the caller's movement, nine cues, error of the forecast, added metres. Last: weight"""
        out = []
        for x in TAG:
            for c in self.S.cue:
                if c == x or c[:8] != x[:8] or not len(self.row[x][0]):
                    continue
                t, dy, _ = self.row[x]
                k = t + self.S.start[x] - self.S.start[c] + (by[c] if by else 0) + late
                good = (k >= 330) & (k < len(self.S.z[c]))
                t, k, dy, e = t[good], k[good], dy[good], self.err[x, kind == 1][0][good]
                good = self.S.usable[c][k] & ((self.S.z[c][k] >= 200) | (kind != 2))
                t, k, dy, e = t[good], k[good], dy[good], e[good]
                side = np.sign(self.S.z[c][k] - self.z[x][t]) if kind == 2 else 1
                add = np.zeros(len(t)) if move is None else move[x][t + 60] - move[x][t]
                add = np.abs(dy + add) - np.abs(dy) if kind == 1 else add * side
                out.append(np.column_stack([np.ones(len(t)), self.S.doing[c][k], self.S.cue[c][k], e * side, add, np.full(len(t), self.err[x, kind == 1][1])]))
        return np.concatenate(out)


def slopes(A, column=15):
    """slope on each cue alone, given the first six columns, and its information"""
    G = (A[:, :17] * A[:, 17:]).T @ A[:, :17]
    K = np.linalg.solve(G[:6, :6] + 1e-6 * np.eye(6), G[:6])
    V = np.array([G[j, j] - G[j, :6] @ K[:, j] for j in range(6, 15)])
    return np.array([G[j, column] - G[j, :6] @ K[:, column] for j in range(6, 15)]) / V, V


def estimate(W, kind, slides, late=0):
    """centred on the slid records as the map does it (standardized scores), and in the plainest way (slopes). Each: estimate, error"""
    b, V = slopes(W.design(kind, late=late))
    N = [slopes(W.design(kind, by, late)) for by in slides]
    u = np.array([n * np.sqrt(v) for n, v in N])
    plain = np.array([n for n, _ in N])
    return (b - u.mean(0) / np.sqrt(V), u.std(0) / np.sqrt(V)), (b - plain.mean(0), plain.std(0)), np.abs((u - u.mean(0)) / u.std(0))


def answer(S, kind, cue, sign, end=100.):
    move = {}
    for x in TAG:
        z, d = S.z[x], np.zeros(len(S.z[x]))
        floor = lambda have, t: max(have, 200 - z[t]) if z[t] > 200 else max(have, 0.)
        for a, b, turn in S.dives[x]:
            first = next(t for t in range(a, b) if z[t] >= 200)
            have, last = 0., first
            for t in range(first, turn + 1, 10):
                have = floor(have, t)
                d[t], last = have, t
                want = 0
                for c in S.cue:
                    if c != x and c[:8] == x[:8]:
                        k = t + S.start[x] - S.start[c]
                        if 0 <= k < len(S.z[c]) and S.cue[c][max(k - 60, 0):k + 1, cue].any():
                            away = S.z[c][k] - z[t] - have
                            want += 1 if kind < 2 else 0 if S.z[c][k] < 200 or abs(away) <= 1 else 1 if away > 0 else -1
                step = (10 / 6) * sign * ((want > 0) - (want < 0))
                if kind == 1:
                    v = (z[t] - z[t - 60]) / 6
                    step = (step if sign > 0 else max(step, -abs(v))) * (1 if v >= 0 else -1)
                have = min(max(have + step, -end), end)
                if t + 10 <= turn:
                    d[t:t + 11] = d[t] + (floor(have, t + 10) - d[t]) * np.arange(11) / 10
            d[last:turn + 1] = d[last]
            for t in range(first, turn + 1):
                d[t] = floor(d[t], t)
            for t in range(turn + 1, b):
                d[t] = floor(d[turn] * min(z[t] / z[turn], 1), t)
        move[x] = d
    return move


class Sea:
    def __init__(self, root):
        self.start, self.z, C, coda = {}, {}, {t: [] for t in TAG}, {t: ([], []) for t in TAG}
        for t in TAG:
            self.start[t], self.z[t] = read_depth(root, t)
        for line in open(root / "clall.txt"):
            p = line.split('"')
            if len(p) > 4 and p[3] in C:
                C[p[3]].append(float(p[2]))
        C = {t: clock(t, np.unique(v)) for t, v in C.items() if v}
        for r in csv.DictReader(open(root / "retag.csv", encoding="utf-8-sig", newline="")):
            t = next((t for t in TAG if r["Tag"] == "sw" + t[5:]), None)
            if t and r["Focal"][:1] in ("0", "1") and not (t == "sw15_078c" and float(r["TsTo"]) > 16346):
                coda[t][r["Focal"][:1] == "0"].append(float(clock(t, float(r["TsTo"]))))
        twice = {t: set() for t in TAG}
        for a in C:
            for b in C:
                if a < b and a[:8] == b[:8]:
                    A, B = copies(C[a], C[b])
                    twice[a] |= A
                    twice[b] |= B
        self.cue, self.doing, self.usable, self.dives = {}, {}, {}, {t: dives(z) for t, z in self.z.items()}
        for t, z in self.z.items():
            s = self.start[t] + np.arange(len(z))
            speed = np.concatenate([np.full(10, np.nan), (z[10:] - z[:-10]) / 10])
            up = age(np.flatnonzero(z < 10), np.arange(len(z)))
            self.doing[t] = np.nan_to_num(np.column_stack([z / 500, speed, z < 10, (z >= 10) & (up <= 120) & (speed > .3), z >= 200]))
            if t in C:
                self.cue[t] = sounds(C[t], np.array(coda[t][0]), np.array(coda[t][1]), s)
                self.usable[t] = age(np.array(sorted(twice[t])), s) > 330


def line(name, a, form="{:+6.1f}"):
    print(f"   {name:12s} " + " ".join(form.format(v) for v in a))


def main():
    S = Sea(Path(sys.argv[1]))
    rng = np.random.default_rng(20270101)
    slides = [{t: int(rng.integers(600, 2401) * (1 if rng.random() < .5 else -1)) for t in TAG} for _ in range(SLIDES)]
    print("cues: " + "; ".join(CUE))
    for back in (0, 300):
        W = World(S, S.z, back)
        print(f"\nown movement read {back} s earlier: {sum(len(r[0]) for r in W.row.values())} moments, {len(W.design(0))} pairs")
        E = [estimate(W, k, slides) for k in range(3)]
        few = [estimate(W, k, slides[:FEW]) for k in range(3)]
        lim = []
        for way, name in ((0, "as the map centres"), (1, "plain slopes")):
            b, se = np.array([e[way][0] for e in E]), np.array([e[way][1] for e in E])
            lo, hi = b - 1.96 * se, b + 1.96 * se
            lim.append((lo, hi))
            print(f"{name}: 10 m excluded in {int((np.maximum(hi, -lo) < 10).sum())} of 27; estimate, error")
            for k in range(3):
                line(KIND[k], b[k]), line("", se[k])
        z = np.array([e[0][0] / e[0][1] for e in E])
        top = np.max([e[2].max(1) for e in E], 0)
        k = np.unravel_index(np.abs(z).argmax(), z.shape)
        print(f"largest |z| {np.abs(z).max():.2f}, {KIND[k[0]]}, {CUE[k[1]]}; needed {np.quantile(top, .95):.2f}; p {(1 + (top >= np.abs(z).max()).sum()) / (SLIDES + 1):.3f}")
        if back:
            l8 = [estimate(W, q, slides, 420)[0] for q in range(3)]
            print("caller's cues of 420 s later: estimate, error")
            for q in range(3):
                line(KIND[q], l8[q][0]), line("", l8[q][1])
        share, amount, endless = np.zeros((2, 2, 3, 9)), np.zeros((2, 3, 9)), 0
        for kind in range(3):
            for cue in range(9):
                D2 = [answer(S, kind, cue, sign) for sign in (1, -1)]
                size = [slopes(W.design(kind, move=D), 16)[0][cue] for D in D2]
                if min(map(abs, size)) < 1:
                    endless += 1
                    D2 = [answer(S, kind, cue, sign, np.inf) for sign in (1, -1)]
                    size = [slopes(W.design(kind, move=D), 16)[0][cue] for D in D2]
                for i, D in enumerate(D2):
                    amount[i, kind, cue] = size[i]
                    got = estimate(World(S, {x: S.z[x] + D[x] for x in TAG}, back), kind, slides[:FEW])
                    for way in (0, 1):
                        share[way, i, kind, cue] = (got[way][0][cue] - few[kind][way][0][cue]) / amount[i, kind, cue]
        tried = (np.abs(amount) >= 1).all(0)
        print(f"amount, answer and opposite; {endless} cells from the version without an end")
        for i in (0, 1):
            for k in range(3):
                line(KIND[k], amount[i, k], "{:6.2f}")
        for way, name in ((0, "as the map centres"), (1, "plain slopes")):
            lo, hi = lim[way]
            out, hold = np.maximum(hi, -lo) < 10, (10 * share[way][0] > hi) & (-10 * share[way][1] < lo)
            print(f"{name}: median share {np.median(share[way][:, tried]):.2f}; limits {out.sum()}, of these hold {int((out & hold & tried).sum())}, "
                  f"fall {int((out & ~hold & tried).sum())}, amount under 1 m {int((out & ~tried).sum())}; 10 m times the share lies outside in {int((hold & tried).sum())} of 27")
            for i in (0, 1):
                for k in range(3):
                    line(KIND[k], share[way][i, k], "{:6.2f}")


if __name__ == "__main__":
    main()
