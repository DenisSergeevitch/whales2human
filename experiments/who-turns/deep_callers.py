#!/usr/bin/env python3
"""Callers that are deep already: do OTHER whales of the Gulf of Mexico go down after their call? A side count for T-4413, from the public tables of T-4386.

    python3 deep_callers.py [FOLDER]      FOLDER: a checkout with experiments/group-turns of #4386 (default: this one)

If the echo of the call's own clicks comes 60 ms or more after them, the caller is at least 45 m down. So a whale that leaves for the depth 6 to 18 minutes later may well be another one. The line of echoes that passes the caller's delay within two minutes of the call is taken for the caller and left out.

Two groups. "The chosen call": T-4386 took the cleanest call of every encounter, and in these it is a deep one. We looked at them first. "Another call": the chosen call is no deep one, but the encounter holds another. Of these the cleanest counts. That rule was written down before their count.
"""
import csv, pathlib, sys
import numpy as np

BEFORE, LONG, COLUMN = 4080., 8400., 5.          # s: the sound of an encounter begins so long before its call, is so long, and its holes are counted in such steps
FROM, TO, PAST = 360., 1080., 1140.              # s: what is counted after a moment, and the sound asked for before it
SLOPE, NEXT, OFF, BEND = .3, 95., 14., 1.        # rules 2 and 3 of T-4386: ms/s from which a piece sinks, and what makes two pieces one line
OTHERS = np.r_[np.arange(-48, -14, 3), np.arange(15, 55, 3)] * 60.       # the other moments
DEEP, NEAR, REACH, FAR = 60., 14., 120., 3300.   # ms: a deep caller; ms and s: its own line; s: a call at most so far from the chosen one
LEAST, DRAWS = 5, 100000
number = lambda v: None if v in ("", "None", None) else float(v)


# ---------------------------------------------------------------- the calls and their echoes, rules of T-2871
def calls(path): return {f"{r['file']}@{float(r['start']):.4f}": {k: v if k in ("deployment", "file", "kind", "gaps") else number(v) for k, v in r.items()} for r in csv.DictReader(open(path))}
def strong(r, k="loud"): return r[k] is not None and r[k] >= max(4, .8 * r["clicks"] - 1e-9)
def readable(r): return r["clutter"] is not None and r["clutter"] <= -24 and ((r["open"] or 0) >= .5 or strong(r))
def heard(r): return strong(r) or None not in (r["ms"], r["clutter"]) and r["rise"] >= 5 and r["db"] >= r["clutter"] + 4
def fooled(r): return strong(r, "loud_back") or r["back_ms"] is not None and r["back_rise"] >= 5 and r["back_db"] >= r["top"] + 4       # the same rule with time turned round
def delay(r): return r["loud_ms"] if strong(r) else r["ms"]


# ---------------------------------------------------------------- the lines of echoes, rules of T-4386
def lines(P):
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


def encounters(folder, C):
    P, L, E = {}, {}, []
    for r in csv.DictReader(open(folder / "pieces.csv")): P.setdefault(r["encounter"], []).append([float(r[k]) for k in ("at", "ms", "way")])
    for r in csv.DictReader(open(folder / "leaving.csv")): L.setdefault(r["encounter"], []).append(float(r["at"]))
    for r in csv.DictReader(open(folder / "encounters.csv")): p = np.array(P.get(r["encounter"], [])).reshape(-1, 3); E.append(dict(name=f"{folder.name} {r['encounter']}", deployment=r["deployment"], call=C[r["call"]], holes=np.array([int(x) for x in r["holes"].split()]) * COLUMN - BEFORE, pieces=p, lines=lines(p), leave=np.array(L.get(r["encounter"], []))))
    return E


def whole(e, m): return m - PAST >= -BEFORE and m + TO <= LONG - BEFORE and not ((e["holes"] + COLUMN > m - PAST) & (e["holes"] < m + TO)).any()


def own(e, m, ms):
    """The lines that pass the caller's delay at the moment of the call"""
    p = e["pieces"]; return np.unique(e["lines"][(np.abs(p[:, 0] - m) <= REACH) & (np.abs(p[:, 1] + p[:, 2] * (m - p[:, 0]) - ms) <= NEAR)])


def net(e, m, without=()):
    p = e["pieces"]; w = p[(p[:, 0] > m + FROM) & (p[:, 0] <= m + TO) & ~np.isin(e["lines"], without), 2]; return ((w >= SLOPE - 1e-6).sum() - (w <= -SLOPE + 1e-6).sum()) / (len(w) + 3)


def leave(e, m, without=()): return float(((e["leave"] > m + FROM) & (e["leave"] <= m + 720)).sum())


def tell(words, X, how, left_out=True):
    """After the call, after other moments, the mean difference with 95% limits from encounters drawn anew, and the chance of as much by lot"""
    V, O = [], []
    for e, m, ms in X:
        M = [m + x for x in OTHERS if whole(e, m + x)]
        if len(M) >= LEAST: k = own(e, m, ms) if left_out and ms else (); V.append(how(e, m, k)); O.append(np.array([how(e, x, k) for x in M]))
    V = np.array(V); mean = np.array([o.mean() for o in O]); d = V - mean; g = np.random.default_rng(4386); lot = np.zeros(DRAWS)
    for v, o in zip(V, O): lot += np.r_[v, o][g.integers(len(o) + 1, size=DRAWS)]
    b = d[g.integers(len(d), size=(10000, len(d)))].mean(1); print(f"  {words:52s}{len(d):4d}   {V.mean():+.3f}   {mean.mean():+.3f}   {d.mean():+.3f} ({np.percentile(b, 2.5):+.3f} to {np.percentile(b, 97.5):+.3f})   {(1 + (lot >= V.sum() - 1e-9).sum()) / (1 + DRAWS):.2g}")


def main(root):
    here = pathlib.Path(__file__).resolve().parents[1]; new = root / "experiments/group-turns"; C = {}
    for f in (here / "gulf-fast-start/practice-calls.csv", here / "gulf-fast-start/calls.csv", here / "gulf-mended/gulf-fast-start/whole.csv", here / "gulf-mended/gulf-fast-start/calls.csv", new / "calls.csv"): C.update(calls(f))
    E = encounters(new / "known", C) + encounters(new / "new", C); by = {}
    for r in C.values(): by.setdefault(r["deployment"], []).append(r)
    deep = lambda r: heard(r) and delay(r) >= DEEP; first, second = [], []
    for e in E:
        c = e["call"]; at = lambda r: r["clock"] - c["clock"]; D = [r for r in by[e["deployment"]] if abs(at(r)) <= FAR and readable(r) and deep(r) and not fooled(r) and whole(e, at(r))]
        if deep(c): first.append((e, 0., delay(c)))
        elif D: r = min(D, key=lambda r: (r["clutter"], r["clock"])); second.append((e, at(r), delay(r)))
    every = [r for r in C.values() if readable(r)]; print(f"{len(E)} encounters. Calls with a readable echo at {DEEP:.0f} ms or more: {sum(deep(r) for r in every)}, and with time turned round, where no echo can be, {sum(fooled(r) and (strong(r, 'loud_back') or r['back_ms'] >= DEEP) for r in every)}\n")
    print(f"  {'':52s}  n    after the call, other moments, more by (95%), chance of as much\nnet way, 6 to 18 minutes later"); tell("every encounter, the chosen call (T-4386, count 1)", [(e, 0., None) for e in E], net, False)
    for words, how in (("", net), ("\nwhales that leave the surface, 6 to 12 minutes later", leave)):
        if words: print(words)
        tell("the chosen call is a deep one, without its own line", first, how); tell("another call is a deep one, without its own line", second, how); tell("both", first + second, how)


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv: print(__doc__)
    else: main(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2])
