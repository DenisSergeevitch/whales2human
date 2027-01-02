#!/usr/bin/env python3
"""The marks around a call and its grade.
   python3 grade.py TABLE.csv             gives every row its grade again from its marks and compares
   python3 grade.py TABLE.csv sound N     reads N rows drawn by lot again from the public sound, 5.5 s on each side, and compares the marks"""
import sys, csv
import numpy as np

def marks(T, t, s):
    """T: times of the call's clicks. t, s: times and levels (dB over noise) of all clicks within 4.5 s"""
    I = np.array([int(np.abs(t - x).argmin()) for x in T]); L = np.median(s[I]); n = len(T); best = 0
    for j in np.flatnonzero((np.abs(t - T[0]) < .6) & (s >= L + 3)):         # does a louder call with the same gaps stand within .6 s?
        d = t[j] - T[0]
        if abs(d) < .008: continue
        q = np.abs(t[:, None] - (T + d)[None]); k = q.argmin(0); best = max(best, int(((q.min(0) < .0035) & (s[k] >= L + 1.5)).sum()))
    def go(a, gap, side):                                                     # clicks that go on at the pace of the end and as loud, at most 6
        r = 0; x = a; l = s[int(np.abs(t - a).argmin())]
        while r < 6:
            k = np.flatnonzero((np.abs(t - (x + side * gap)) < .15 * gap) & (np.abs(s - l) < 4))
            if not len(k): break
            k = k[np.abs(t[k] - (x + side * gap)).argmin()]; gap = abs(t[k] - x); x = t[k]; l = s[k]; r += 1
        return r
    g = np.diff(T); return int(best >= max(3, n)), go(T[0], g[0], -1) + go(T[-1], g[-1], 1), int(((np.abs(t - T.mean()) < 1) & (s > L + 3)).sum())

def grade(copy, goes_on, louder, found_by):
    if copy: return "echo copy"
    if goes_on >= 3: return "piece of a row"
    if goes_on == 0 and (louder == 0 or found_by == "both" and louder < 4): return "clear"
    return "likely" if louder < 4 else "doubtful"

def around(q):
    import finder as f
    m = f.sea(q["recorder"]); name, size = {m.stamp(a): (a, b) for a, b, *_ in m.recordings(q["recorder"])}[q["recording"]]
    T = float(q["start_s"]) + np.r_[0, np.cumsum([float(q[f"ICI{i}"]) for i in range(1, int(q["nClicks"]))])]; c = T[[0, -1]].mean(); a = max(0., c - 5.5)
    x, t0 = m.sound(name, size, a, min(a + 11, m.length(name) - .1)); f.w.CLICK_DB = f.LOW; z = f.w.clicks(np.array(x, "f4")); t = t0 + z["t"] * f.w.FS / m.FS; k = np.abs(t - c) < 4.5
    return marks(T, t[k].astype("f8"), z["s"][k].astype("f8"))

if __name__ == "__main__":
    R = list(csv.DictReader(open(sys.argv[1]))); own = lambda q: (int(q["copy"]), int(q["goes_on"]), int(q["louder"]))
    if len(sys.argv) == 2: print(sys.argv[1].split("/")[-1], len(R), "rows, grade the same in", sum(grade(*own(q), q["found_by"]) == q["grade"] for q in R), "| same call with another shift, left out by unite.py:", sum(q["grade"] == "second path" for q in R))
    else:
        from multiprocessing import get_context
        R = [R[i] for i in np.random.default_rng(1).choice(len(R), int(sys.argv[3]), False)]
        with get_context("fork").Pool(4) as P: M = P.map(around, R, 4)
        print(len(R), "rows read again: all three marks the same in", sum(m == own(q) for m, q in zip(M, R)), "the grade the same in", sum(grade(*m, q["found_by"]) == q["grade"] for m, q in zip(M, R)))
