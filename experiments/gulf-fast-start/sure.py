#!/usr/bin/env python3
"""On the move or level, beyond doubt? For callers and for whales that hunt: the best line of a moving whale against the best level one.

direction.py takes the best of 51 lines, however narrowly it wins. Here it must score 6 or more, 2 more than the best line of the other kind,
and the best line before the clicks must stay below 6 or below half of it. Written after both counts, for on_the_move.py.

    python3 sure.py KEEP        writes sure-callers.csv and sure-hunting.csv. KEEP: the folder that scan.py and whole.py filled

The sound around a call is read from the archive again, that of hunting whales from KEEP.
"""
import csv, pathlib, sys
import numpy as np
from multiprocessing import Pool
import whale as w
import direction as d
import hearing as h
import second as q
from score import DEPTH, delay, fooled, heard, key, readable, strong

EVERY, SURE, MORE = d.SPEEDS, 6., 2.
LISTED = {r["deployment"] for r in q.rows("deployments.csv")}
COLUMNS = "name deployment ms way move speed level level_speed back turned".split()


def lines(z, middle, level, ms, depth, loud, turned=False):
    """Scores of the best moving and the best level line through the echo, after the clicks and before them. turned: the echo was read before the clicks, where none can be."""
    t, s = z["t"], z["s"].astype("f8"); u = np.flatnonzero((np.abs(t - middle) <= d.ROUND) & (s >= level - d.NEAR_DB)); o = dict(way="cannot tell")
    if len(u) < d.LEAST: return o
    if len(u) > d.MOST: u = u[np.linspace(0, len(u) - 1, d.MOST).astype(int)]
    n = int((ms + 2.6 * d.ROUND) / 1e3 / d.WIDTH) + 4; near = [int(round((ms + x) / 1e3 / d.WIDTH)) for x in (-3, 3)]; up = d.steep(depth) - .01; best = {}
    for name, sign in (("on", -1 if turned else 1), ("back", 1 if turned else -1)):
        R = d.values(z["L"], t[u] - z["at"], s[u] + 99 * loud, t - z["at"], s, n, sign)
        for kind, some in (("move", np.abs(EVERY) >= up), ("level", np.abs(EVERY) < up)): d.SPEEDS = EVERY[some]; best[name, kind] = d.lines(R, t[u] - middle, near)[:2]
    d.SPEEDS = EVERY; (a, v), (b, x) = best["on", "move"], best["on", "level"]; back = max(best["back", k][0] for k in ("move", "level")); top = max(a, b)
    if top >= SURE and abs(a - b) >= MORE and back < max(SURE, top / 2): o["way"] = "level" if b > a else "down" if v > 0 else "up"
    return dict(o, move=round(a, 1), speed=round(v, 1), level=round(b, 1), level_speed=round(x, 1), back=round(back, 1))


def caller(a):
    name, size, r, turned = a; T = r["start"] + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3; x, t0 = w.sound(name, size, max(0., T.mean() - d.ROUND - 1), min(w.length(name), T.mean() + d.ROUND + 1.5)); z = w.clicks(x); z["at"] = t0; z["t"] = z["t"] + t0
    loud = strong(r) and not turned; ms = r["back_ms"] if turned else delay(r); return dict(lines(z, T.mean(), r["level"], ms, DEPTH[r["deployment"]], loud, turned), name=key(r), deployment=r["deployment"], ms=ms, turned=int(turned))


def stretch(a):
    f, depth = a; z = h.tile(f); z["at"] = 0.; o = []
    for near, _ in h.hunting(a):
        if h.readable(near) and h.heard(near): ms = near["loud_ms"] if h.strong(near) else near["ms"]; o.append(dict(lines(z, near["middle"], near["level"], ms, depth, h.strong(near)), name=f"{f.stem}@{near['middle']:.2f}", deployment=f.parent.name, ms=ms, turned=0))
    return o


def write(name, R):
    with open(name, "w", newline="") as f: W = csv.DictWriter(f, COLUMNS, restval="", lineterminator="\n"); W.writeheader(); W.writerows(R)


def main(keep):
    R = [r for r in q.calls() if readable(r)]; J = [(r, False) for r in R if heard(r)] + [(r, True) for r in R if fooled(r) and not strong(r, "loud_back")]; F = {(x, w.stamp(n)): (n, s) for x in {r["deployment"] for r, _ in J} for n, s, _ in w.recordings(x)}
    with Pool(5) as p: H = p.map_async(stretch, [(f, DEPTH[x.name]) for x in sorted(pathlib.Path(keep).iterdir()) if x.name in LISTED for f in sorted(x.glob("*.npz"))], chunksize=8); write("sure-callers.csv", p.map(caller, [(*F[r["deployment"], r["file"]], r, t) for r, t in J], chunksize=2)); write("sure-hunting.csv", [x for o in H.get() for x in o])


if __name__ == "__main__": main(sys.argv[1])
