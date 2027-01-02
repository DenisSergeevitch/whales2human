#!/usr/bin/env python3
"""Which rows come before and after each row of T-3250, and how alike do they sound? One line for each row of its table.

    python3 near.py KEEP LIST.csv CALLS.csv ROWS.csv PAIRS.csv [3086]

KEEP is filled by hear.py from the stretches of LIST. CALLS.csv is the table of T-3250 (calls-1.csv and calls-2.csv joined, or practice/calls.csv).
ROWS.csv, column table: same: the row came out as it stands in the table. differs: another number of clicks or another word of W01. missing: it did not come out. unread: its stretch is not in LIST. edge: we do not have the sound of the 10 s before and after it.
Only rows that are the same have the other columns. before lists the rows that end .6 to 30 s before it, after those that begin .6 to 30 s after its end, each as seconds : likeness : clearness of its own voice.
soon: how many other rows begin less than .6 s before or after its end. goes_on: how many clicks the second reader of T-3250 hears after its end. room_before, room: seconds of sound before and after it, 30 at most.
PAIRS.csv: pairs of rows that set the two marks. halves: first and last clicks of one row of 16 clicks or more. minutes: two rows of one stretch 100 to 230 s apart. together: two rows that sound at the same time, but not if half of the clicks of the shorter one repeat the other at one delay."""
import csv, pathlib, pickle, sys
import numpy as np
import voice as V

NEAR, FAR, REST, LOUD, DOLPHIN = 10., 30., .6, 22., -7.              # s; s; s without a click of its voice that end a row in T-3250; dB, as there; dB: a row whose colour lies above is a dolphin's
LONG, APART, BOTH = 4., (100., 230.), .15                             # s: a row may last so long, so to know who ended in the last seconds we need so much more sound; s; s for which two rows sound together
OLD = "3086" in sys.argv                                              # with this word at the end of the command: the voices of T-3086 instead of ours
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
SLOWED = 1.3                                                          # the last gap against the middle one of the four before it: from here on a row has slowed
ROWS = "sea deployment encounter file start table kind end clicks level last_ms before_ms clear soon goes_on room_before room before after".split()


def old(s):
    """a voice as T-3086 reads it from its letters: less its mean, length 1"""
    x = np.array([LETTERS.index(c) for c in s]) * .05; x = x - x.mean(); return x / np.sqrt((x ** 2).sum() + 1e-9)


def echo(a, b):
    """row b repeats the louder row a at one delay, as in T-3250 (twins in ../own-clicks/count.py)"""
    if not (-.3 < b["t"][0] - a["t"][0] < 1.5 and b["level"] < a["level"]): return False
    d = (b["t"][:, None] - a["t"][None]).ravel(); d = d[(d > .0025) & (d < .45)]
    if len(d) < 4: return False
    k = np.array([(np.abs(d - x) <= .0015).sum() for x in d]); m = int(k.max()); D = float(np.median(d[np.abs(d - d[k.argmax()]) <= .0015])); return m >= 5 and m >= .6 * ((b["t"] - D >= a["t"][0] - .002) & (b["t"] - D <= a["t"][-1] + .002)).sum()


def shadow(a, b):
    """half of the clicks of the shorter row, or more, repeat the other row at one delay under half a second"""
    d = np.sort((b["t"][:, None] - a["t"][None]).ravel()); d = d[np.abs(d) < .5]; return len(d) > 0 and (np.searchsorted(d, d + .003, "right") - np.arange(len(d))).max() >= .5 * min(len(a["t"]), len(b["t"]))


def kind(r):
    """slow: the forecast of W01 is sure and right. went_on: sure and wrong. open: a click that we did not hear could change the word.
    pace: W01 says nothing, whatever may be hidden, and the last gap is less than 1.3 times the middle one of the four before it. between: W01 says nothing, but the row has slowed"""
    g = np.diff(r["t"]); return {"right": "slow", "wrong": "went_on", "no forecast": "pace" if g[-1] < SLOWED * np.median(g[-5:-1]) else "between"}.get(r["word"], "open")


def usable(rows, table=()):
    """rows of one recording in their order: no dolphins, no echoes, with a voice. A row that stands in the table (its start in s) always stays"""
    A = sorted((r for r in rows if r["colour"] <= DOLPHIN and r["voice"] is not None and r["letters"] is not None), key=lambda r: r["t"][0]); t = np.array(sorted(table)); o = []
    for i, r in enumerate(A):
        if len(t) and np.abs(t - r["t"][0]).min() < .002 or not any(echo(a, r) for a in A[max(0, i - 25):i + 25] if a is not r): v = tuple(map(old, r["letters"])) if OLD else tuple(V.voice(x, r["fs"]) for x in r["voice"]); o.append(dict(r, v=v, clear=V.clear(v)))
    return o


def main(keep, table, calls, rows, pairs):
    S, L, T = {}, {}, {}
    for r in csv.DictReader(open(table)): L.setdefault((r["deployment"], r["file"]), set()).add(int(r["stretch"]))
    for (d, n), K in L.items():
        for k in K: S.setdefault((d, n), {})[k] = pickle.load(open(pathlib.Path(keep) / f"{d}_{n}_{k:02d}.pkl", "rb"))        # a stretch that was not read stops the program
    for r in csv.DictReader(open(calls)):
        if (r["deployment"], r["file"]) in S: T.setdefault((r["deployment"], r["file"]), []).append(r)
    with open(rows, "w", newline="") as f, open(pairs, "w", newline="") as h:
        w, p = csv.writer(f, lineterminator="\n"), csv.writer(h, lineterminator="\n"); w.writerow(ROWS); p.writerow("sea deployment file stretch what alike clear_1 clear_2".split()); lot = np.random.default_rng(1)
        for (d, n), P in sorted(S.items()):
            sea = "gulf" if d[:3] == "dep" else "pacific"; C = sorted(T.get((d, n), []), key=lambda r: float(r["start"])); A = usable([dict(r, k=k) for k in sorted(P) for r in P[k]["rows"]], [float(r["start"]) for r in C])
            for k in sorted(P):
                Q = [r for r in A if r["k"] == k and r["level"] >= LOUD]; far, near = [], []
                for i, a in enumerate(Q):
                    if not OLD and a["halves"] and None not in a["halves"]: x, y = (tuple(V.voice(q, a["fs"]) for q in v) for v in a["halves"]); p.writerow([sea, d, n, k, "halves", *(f"{v:.4f}" for v in (V.alike(x, y), V.clear(x), V.clear(y)))])
                    far += [(a, b) for b in Q[i + 1:] if APART[0] <= b["t"][0] - a["t"][-1] < APART[1]]; near += [(a, b) for b in Q[i + 1:] if min(a["t"][-1], b["t"][-1]) - b["t"][0] > BOTH and not shadow(a, b)]
                for what, G in (("minutes", far), ("together", near)):
                    for i in sorted(lot.permutation(len(G))[:60]): a, b = G[i]; p.writerow([sea, d, n, k, what, *(f"{v:.4f}" for v in (V.alike(a["v"], b["v"]), a["clear"], b["clear"]))])
            J = np.array(sorted({x for k in P for x in P[k]["rests"]})); at = np.array([r["t"][0] for r in A])
            for c in C:
                i = int(np.abs(at - float(c["start"])).argmin()) if len(A) else -1; line = [sea, d, c["encounter"], n, c["start"]]
                if float(c["start"]) // 240 not in P: w.writerow(line + ["unread"] + [""] * 13); continue
                if i < 0 or abs(at[i] - float(c["start"])) >= .002: w.writerow(line + ["missing"] + [""] * 13); continue
                a = A[i]
                if int(c["clicks"]) != len(a["t"]) or c["place"] != a["word"]: w.writerow(line + ["differs"] + [""] * 13); continue
                b, e, k = a["t"][0], a["t"][-1], a["k"]; last = next(m for m in range(k, k + 99) if m + 1 not in P); first = next(m for m in range(k, k - 99, -1) if m - 1 not in P); room = min([P[last]["end"] - e, FAR, *(J[J > e] - e)]); back = min([b - 240. * first - LONG, FAR, *(b - J[J <= b] - LONG)])
                if min(room, back) < NEAR or ((J > b) & (J <= e)).any(): w.writerow(line + ["edge"] + [""] * 13); continue
                near = [q for q in A[max(0, i - 400):i + 400] if q is not a]; fol = sorted((q["t"][0] - e, V.alike(a["v"], q["v"]), q["clear"]) for q in near if REST <= q["t"][0] - e <= room); pre = sorted((b - q["t"][-1], V.alike(a["v"], q["v"]), q["clear"]) for q in near if REST <= b - q["t"][-1] <= back); g = 1000 * np.diff(a["t"])
                w.writerow(line + ["same", kind(a), f"{e:.4f}", len(a["t"]), f"{a['level']:.1f}", f"{g[-1]:.0f}", f"{np.median(g[-5:-1]):.0f}", f"{a['clear']:.4f}", sum(abs(q["t"][0] - e) < REST for q in near), a["goes_on"], f"{back:.1f}", f"{room:.1f}", *(";".join(f"{s:.2f}:{x:.4f}:{c_:.4f}" for s, x, c_ in q) for q in (pre, fol))])


if __name__ == "__main__": main(*sys.argv[1:6])
