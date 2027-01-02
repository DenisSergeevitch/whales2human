#!/usr/bin/env python3
"""Can a call hide between the clicks of the caller itself? A call counts only if no click of its shape lies within .6 s of it. So a whale that hunts and pauses for less is missed.
Written after both counts, for on_the_move.py. The pause is the time to the nearest click that is alike (.65) and within 9 dB, on each side, looked for up to 12 s.

    python3 pause.py KEEP      calls with an echo at 100 ms or more
"""
import pathlib, sys
from collections import Counter
from multiprocessing import Pool
import numpy as np
import scan, second as q, whale as w
from score import delay, heard, key, readable

KEEP = pathlib.Path(sys.argv[1] if sys.argv[1:] else "keep")
DEEP, FAR, NEAR = 100., 12., 4.                                   # ms; s
EDGES = (.6, 1.2, 1.8, 2.4, 4., FAR)


def pauses(r):
    """Seconds without a click of this shape before and after the call; FAR if there is none."""
    a = float(r["start"]); y = np.load(KEEP / r["deployment"] / f"{r['file']}_{int(a // scan.STEP):02d}.npz"); T = a + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3
    t = y["t"] + float(y["t0"]); k = (t > T[0] - FAR - 1) & (t < T[-1] + FAR + 1); t, s, W = t[k], y["s"][k].astype("f8"), y["w"][k].astype("f4"); P = w._pulses(W); c = [int(np.argmin(np.abs(t - x))) for x in T]; m = np.median(s[c])
    own = np.array([t[i] for i in range(len(t)) if (t[i] < T[0] - .02 or t[i] > T[-1] + .02) and abs(s[i] - m) <= w.STEP_DB and max(w.like(W, P, x, i)[0] for x in (c[0], c[len(c) // 2], c[-1])) >= w.LIKE])
    return min(FAR, float((T[0] - own[own < T[0]]).min(initial=FAR))), min(FAR, float((own[own > T[-1]] - T[-1]).min(initial=FAR)))


def main():
    eye, _ = q.words(); R = [r for r in q.calls() if readable(r) and heard(r) and delay(r) >= DEEP and eye.get(key(r), "call") == "call"]
    with Pool(4) as p: X = p.map(pauses, R, chunksize=2)
    print(f"{len(R)} calls with an echo at {DEEP:.0f} ms or more. Pause to the nearest click of the same shape:"); lost = 1.
    for side, v in zip(("before", "after"), np.array(X).T):
        n = [int(((v >= a) & (v < b)).sum()) for a, b in zip(EDGES, EDGES[1:])]; print(f"  {side} the call: " + ", ".join(f"{a:g} to {b:g} s {k}" for a, b, k in zip(EDGES, EDGES[1:], n)) + f", none within {FAR:.0f} s {int((v >= FAR).sum())}"); lost *= len(R) / (len(R) + n[0])
    print(f"If pauses under .6 s were as common as those from .6 to 1.2 s, {1 - lost:.0%} of such calls would be missed.")
    W = {r["name"]: r["way"] for r in q.rows("sure-callers.csv") if r["turned"] == "0"}; D = dict(zip(map(key, R), X))
    for rule, way in (("beyond doubt (sure.py)", lambda r: W.get(key(r))), ("the best line (direction.py)", lambda r: r["way"])):
        C = [(way(r), max(D[key(r)]) < NEAR) for r in R if way(r) in q.KNOWN]; n, m = Counter(x for x, _ in C), Counter(x for x, near in C if near); k = n["up"] + n["down"]; miss = len(C) * lost ** -1 - len(C)
        print(f"{rule}: {k} of {len(C)} callers on the move. If all that are missed were level it would be {k / (len(C) + miss):.0%}. Of those that click within {NEAR:.0f} s both before and after the call: {m['up']} up, {m['down']} down, {m['level']} level")


if __name__ == "__main__": main()
