"""Are planted clicks easier to hear than real ones? In the middle a buzz is even, so there a gap of about two or three of its neighbours shows a lost click, in real clicks and in planted ones alike. Only the 31 series of the first test, and only the middle third of each.
Usage: python3 middles.py FIRST     (about four minutes on eight cores)"""
import sys
import zlib
from multiprocessing import Pool

import numpy as np

import net
import reader
from ends import follow
from four import HERE
from plants import CUT, plant


def lost(places):
    """Lost clicks and all clicks, by gaps of 1.6 to 2.4 (one lost) and 2.6 to 3.4 (two lost) times the median of up to eight neighbours."""
    g = np.diff(places)
    r = [g[i] / np.median(np.r_[g[max(0, i - 4):i], g[i + 1:i + 5]]) for i in range(2, len(g) - 2)]
    n = sum(2 if 2.6 < x < 3.4 else int(1.6 < x < 2.4) for x in r)
    return np.array([n, len(r) + n])


def job(a):
    folder, r, nets = a
    s, middle, own, n, c = follow(folder, r, nets)
    m = [k for k in n.follow(middle[:6], 3 * len(middle)) if k <= middle[-1]]
    out, rng, pace = [lost(m)], np.random.default_rng(zlib.crc32((r["id"] + "middles").encode())), float(np.median(np.diff(middle))) / s.rate
    for way in ("mean", "neighbours"):
        q = np.zeros(2, int)
        for _ in range(8 if len(m) >= 30 else 0):
            part = m[:rng.integers(20, len(m) + 1)]
            z, new = plant(s, part, np.full(CUT, pace * rng.uniform(.8, .95)), rng, way, end=c[-1])
            g = np.array(reader.Reader(z, own, nets).follow(part[:-CUT], len(part) + 25))
            g = g[(g >= part[-CUT - 1] - 10) & (g <= new[-1] + 115)]
            if len(g) >= 6:
                q += lost(g)
        out.append(q)
    return out


if __name__ == "__main__":
    N, done = net.Networks(), {r["id"] for r in reader.rows(HERE.parent / "read.csv")}
    with Pool(8) as p:
        o = p.map(job, [(sys.argv[1], r, N.of(reader.day(r))) for r in reader.rows(HERE.parent / "series.csv") if r["id"] in done], chunksize=1)
    for k, text in enumerate(("real clicks", "planted, mean shape", "planted, shape of a click and its neighbours")):
        a, b = sum(x[k] for x in o)
        print(f"{text}: {a} of {b} lost, {a / b:.1%}")
