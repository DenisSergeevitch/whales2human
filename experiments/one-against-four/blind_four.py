#!/usr/bin/env python3
"""Step 3 without help from the four microphones. After the count and after a check by @abarsegov (#4255), so it has no vote.

    python3 blind_four.py new known

In the plan a line of one microphone was given to a whale if its delay lay within 4 ms of the delay that the four microphones know (plus 1 ms).
The distance is reckoned from the delay, so this help alone nearly makes both distances agree. Here the line is chosen first, by one microphone only:
in each minute of the plan (every 30 s) the line of the second look with the highest score whose middle is at most 20 s away. Then:
  one whale   minutes in which the four know exactly one whale: that whale
  any number  minutes in which they know one or more: the whale with the most clicks with an echo, whichever the line belongs to
Minutes without a line are counted as missed. "Right whale": the delay of the line is within 4 ms of that whale's, plus 1 ms. Every whale of a recording counts once, by the middle of its minutes.
Clean recordings of Blake, Savannah and Wilmington, as in the count. Rules written down before the first run. Nothing was changed after it.
"""
import sys
from collections import defaultdict
import numpy as np
import count_four as c

DEEP, SHARE, C = 430., .8, 1.5                                    # as in read_four.py
SIDE, NEAR = 20., 4.                                              # s, ms


def alone(ms, H): z = min(DEEP, SHARE * H); t = C * ms; return (4 * H * z - t * t) / (2 * t)


def picks(d):
    """recording -> its lines: middle, delay, way, score"""
    o = defaultdict(list); [o[c.rec(r)].append(tuple(float(r[k]) for k in ("mid", "ms", "way", "score"))) for r in d.lines if r["look"] == "2"]; return o


def whales(d, single):
    H = {c.rec(r): float(r["depth"]) for r in d.recordings}; L = picks(d); o = defaultdict(list); n = dict(minutes=0, line=0, right=0); every = []
    for (R, s, m), v in sorted(c.group([r for r in d.minutes if c.rec(r) in d.clean and c.place(r) in c.ASKED], lambda r: (*c.rec(r), float(r["mid"]))).items()):
        if single and int(v[0]["whales"]) != 1: continue
        w = max(v, key=lambda r: int(r["pairs"])); n["minutes"] += 1; near = [f for f in L[R, s] if abs(f[0] - m) <= SIDE]
        if not near: continue
        f = max(near, key=lambda f: f[3]); ms = f[1] + f[2] * (m - f[0]); right = abs(ms - 1 - float(w["ms"])) < NEAR; n["line"] += 1; n["right"] += right; far = alone(ms, H[R, s])
        if far > 0: o[R, s, w["whale"]].append((far / 1e3, float(w["range"]) / 1e3, right))
    for (R, s, _), v in sorted(o.items()): a = np.array(v); every.append(dict(recorder=R, stamp=s, alone=np.median(a[:, 0]), four=np.median(a[:, 1]), right=a[:, 2].mean()))
    return every, n


def tell(name, W):
    if len(W) < 5: print(f"  {name}: only {len(W)} whales"); return
    e = c.far(W); print(f"  {name}: {len(W)} whales, {len({c.rec(r) for r in W})} recordings, {len({c.day(r) for r in W})} days: rank tie {e[0]:+.2f} ({e[1]:+.2f} to {e[2]:+.2f}), middle of one over four {e[3]:.2f} ({e[4]:.2f} to {e[5]:.2f}), within a factor of 1.5: {100 * np.mean([2 / 3 <= r['alone'] / r['four'] <= 1.5 for r in W]):.0f} of 100")


def main(folder):
    d = c.Tables(folder); print(f"\n{folder}"); tell("with help, as in the plan", [r for r in c.distances(d) if c.place(r) in c.ASKED])
    H = {c.rec(r): float(r["depth"]) for r in d.recordings}; K = [dict(r, alone=str(alone(float(r["ms"]) + 1, H[c.rec(r)]))) if r["alone"] else r for r in d.minutes]; e = c.Tables(folder); e.minutes = K
    tell("the same whales, delay taken from the four microphones and no line used", [r for r in c.distances(e) if c.place(r) in c.ASKED])
    for name, single in (("without help, one whale", True), ("without help, any number", False)):
        W, n = whales(d, single); print(f"  {name}: {n['minutes']} minutes, a line in {n['line']} = {100 * n['line'] / n['minutes']:.0f} of 100, of these the right whale in {n['right']} = {100 * n['right'] / n['line']:.0f} of 100"); tell(name, W)
        for p in c.ASKED: V = [r for r in W if c.place(r) == p]; len(V) >= 5 and print(f"    {p}: {len(V)} whales, {c.tie(*(np.array([r[k] for r in V]) for k in ('alone', 'four', 'recorder'))):+.2f}, {np.median([r['alone'] / r['four'] for r in V]):.2f}")


if __name__ == "__main__": print(__doc__.split("\n")[0]); [main(f) for f in sys.argv[1:]]
