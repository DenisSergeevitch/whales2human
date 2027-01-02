"""Made after the score. Has a listed direction the steady beat of a sperm whale? Writes beats.csv.gz.

    python3 beat.py WORK ENTRANCE       clicks as made by `near.py clicks`, and by `slow.py clicks` of ../slow-listeners with folders 2022, 2023, 2024

A click is in a chain if it begins five clicks with one interval T of 0.35 to 1.5 s, each step within 5% of T.
Dense clicks make chains by chance, so the same is counted after every click was moved by up to 0.15 s, the mean of three tries."""
import gzip
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import near as N


def chains(t):
    t = np.sort(t)
    n = len(t)
    if n < 5:
        return 0
    a, b = np.searchsorted(t, t + 0.35), np.searchsorted(t, t + 1.5)
    if not (b - a).sum():
        return 0
    i, j = np.repeat(np.arange(n), b - a), np.concatenate([np.arange(x, y) for x, y in zip(a, b)])
    T, last, ok = t[j] - t[i], t[j], np.ones(len(j), bool)
    for _ in range(3):
        w = last + T
        p = np.clip(np.searchsorted(t, w), 1, n - 1)
        last = np.where(abs(t[p] - w) < abs(t[p - 1] - w), t[p], t[p - 1])
        ok &= abs(last - w) < 0.05 * T
    return len(np.unique(i[ok]))


def one(a):
    path, cal, seed = a
    slow = N.modules()
    d = np.load(path)["d"]
    if len(d) >= 5:
        d, u = slow.lander.directions(d, cal, 11.8)
    if len(d) < 5:
        return path.stem, []
    t, az, r, out = d[:, 0].astype(float), slow.lander.azel(u, cal["up"])[0], np.random.default_rng(seed), []
    for c, _ in slow.listeners(t, az, []):
        x = t[abs(N.turn(az - c)) < N.OWN]
        out.append((c, len(x), chains(x), np.mean([chains(x + r.uniform(-0.15, 0.15, len(x))) for _ in range(3)])))
    return path.stem, out


if __name__ == "__main__":
    work, entrance = map(Path, sys.argv[1:])
    jobs = [(s, work / s, v) for s, v in json.loads((N.HERE / "arrays.json").read_text()).items()]
    jobs += [(s, entrance / s, v) for s, v in json.loads((N.HERE.parent / "slow-listeners/array.json").read_text()).items()]
    with gzip.GzipFile(N.HERE / "beats.csv.gz", "wb", mtime=0) as f:
        f.write(b"recorder,recording,bearing,clicks,in_chain,in_chain_moved\n")
        for s, folder, v in jobs:
            cal = {k: np.array(v[k]) for k in ("T", "up")}
            with Pool(8) as p:
                for n, L in p.map(one, [(q, cal, i) for i, q in enumerate(sorted((folder / "clicks").glob("*.npz")))], chunksize=20):
                    for x in L:
                        f.write(f"{s},{n},{x[0]:.0f},{x[1]},{x[2]},{x[3]:.1f}\n".encode())
