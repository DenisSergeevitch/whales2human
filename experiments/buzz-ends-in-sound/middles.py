"""Are planted clicks lost as often as real ones? Middle thirds only, at the places that are scored. Where the gaps are even, a gap of about twice its neighbours shows a lost click.
Planted: the last 12 clicks before a random point of the middle are planted again with rulers.plant, in an even row at 0.8 to 0.95 of the pace, so that they fall anywhere.
Usage: python3 middles.py PIECES     (needs rulers.csv, a minute)"""
import sys
import zlib

import numpy as np

import rulers
from clicks import pace
from ends import clicks_of, rows
from score import WAYS, load, pool_map


def job(a):
    folder, r = a
    s, middle, whole, _ = clicks_of(folder, r)
    c = [q for q in s.follow(middle[:6]) if q[0] <= middle[-1][0]]
    d = np.diff([k for k, _, _ in c])
    lost = [2 if 2.6 < q < 3.4 else int(1.6 < q < 2.4) for q in (d[i] / np.median(np.r_[d[max(0, i - 4):i], d[i + 1:i + 5]]) for i in range(2, len(d) - 2))]
    out, rng = [sum(lost), len(lost) + sum(lost)], np.random.default_rng(zlib.crc32(r["id"].encode()))
    for way in WAYS:
        miss = all_ = 0
        for _ in range(8 if len(c) >= 30 else 0):
            part = c[:rng.integers(20, len(c) + 1)]
            z, f, new = rulers.plant(s, part, np.full(rulers.CUT, pace(middle) * rng.uniform(.8, .95)), rng, way, whole[-1][0])
            at = np.array([k for k, _, _ in f])
            hit = [np.abs(at - k).min() <= .0012 * s.rate for k in new]
            last = max([i for i, x in enumerate(hit) if x], default=-1)      # what comes after the last one found is the end of the following, not a loss
            miss, all_ = miss + sum(not x for x in hit[:last + 1]), all_ + last + 1
        out += [miss, all_]
    return out


if __name__ == "__main__":
    names = load()[1]
    o = np.sum(pool_map(job, [(sys.argv[1], r) for r in rows() if r["id"] in names]), 0)
    print(f"{len(names)} places. Lost in the middle: real clicks {100 * o[0] / o[1]:.1f}% of {o[1]}" + "".join(f", planted ({way}) {100 * o[2 + 2 * i] / o[3 + 2 * i]:.1f}% of {o[3 + 2 * i]}" for i, way in enumerate(WAYS)))
