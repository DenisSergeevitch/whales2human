"""Whales near enough that the echo of their clicks from the surface tells how far and how deep they are. For the second question of plan.md.

    python3 ranged.py track WORK [JOBS]                 WORK/clicks and WORK/together.pkl (its calibration) -> WORK/ranged.pkl
    python3 ranged.py count WORK [WORK ...]             hunting whales by distance and month. Compares no whales

Stretches of ten minutes as in together.py, trains by lander.whales, hunting whales by ../depth-ahead/whales.py."""
import pickle
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import archive as A
import box
import together as T

L = box.L


def one(a):
    stamp, parts, cal, depth = a
    d = T.rows(parts)
    if not 60 <= len(d) <= 80000:
        return stamp, None
    d = d[d[:, 8] < T.far.KHZ]
    w, _ = L.whales(d, cal, depth)
    return stamp, (w, len(d), []) if w else None


def track(work, jobs):
    r = pickle.load(open(work / "together.pkl", "rb"))
    depth = A.PLACES[r["place"]]
    box.use(depth)
    with Pool(jobs) as pool:
        got = {k: v for k, v in pool.imap_unordered(one, [(k, p, r["cal"], depth) for k, p in T.blocks(work)], chunksize=4) if v}
    pickle.dump(dict(depth=depth, station=r["place"], cal=r["cal"], files=dict(sorted(got.items()))), open(work / "ranged.pkl", "wb"))
    print(r["place"], len(got), "stretches with a train,", sum(len(v[0]) for v in got.values()), "trains")


def count(works):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "depth-ahead"))
    from whales import hunting
    for w in works:
        r = pickle.load(open(w / "ranged.pkl", "rb"))
        q = [(k, np.median(x["r"][x["paired"]]), hunting(x), x) for k, v in r["files"].items() for x in v[0]]
        h = [(k, a, z) for k, a, z, _ in q if z is not None]
        print(r["station"], len(q), "trains,", len(h), "of hunting whales on", len({k[:8] for k, *_ in h}), "dates, by km:", dict(sorted(Counter(int(a // 1000) for _, a, _ in h).items())))
        print("   depth, m, a tenth, half, nine tenths:", np.percentile([z for *_, z in h], [10, 50, 90]).round(), " by month:", dict(sorted(Counter(k[:6] for k, *_ in h).items())))


if __name__ == "__main__":
    a = list(map(Path, sys.argv[2:3]))
    track(a[0], int((sys.argv[3:] + ["2"])[0])) if sys.argv[1] == "track" else count(map(Path, sys.argv[2:]))
