"""Ranges of late.py beside those of @lemonleks's separate program (../whale-minutes) for the same whales: same recording, same minutes, bearing within 5 degrees

    python3 ruler.py NAME=WORK [NAME=WORK ...]     NAME of a table in ../whale-minutes/minutes, WORK as in late.py
    python3 ruler.py drift                         inside the Gulf, from tables: do bearings of far whales drift more slowly? The drift is not used for the range"""
import csv
import gzip
import pickle
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import late as L
from late import F, HERE


def job(a):
    path, cal = a
    with np.load(path) as z:
        d, sec = z["d"], len(z["noise"])
    if not 60 <= len(d) <= 60000:
        return []
    return [(path.stem.split(".")[1], w, L.place(d, cal, w, 1), L.place(d, cal, w, -1)) for w in F.tracks(d, cal, max(sec, 300))]


def theirs(name):
    v = defaultdict(list)
    for r in csv.DictReader(gzip.open(HERE.parent / "whale-minutes" / "minutes" / f"{name}.csv.gz", "rt")):
        if r["range"] and r["bearing"]:
            v[r["recording"], r["whale"]].append((60 * float(r["minute"]), float(r["bearing"]), float(r["range"])))
    out = defaultdict(list)
    for (rec, _), x in v.items():
        out[rec].append(np.array(sorted(x)))
    return out


def drift():
    far = {(r["recording"], int(r["whale"])): float(r["range_m"]) for r in csv.DictReader(open(HERE / "ranges.csv"))}
    v = defaultdict(list)
    for (rec, day), whales in F.read(HERE.parent / "aeon" / "built-inside.csv.gz")[0].items():
        v[day[:-8], rec.split(".")[0]] += [(abs(L.rate(w)[0]), far[rec, i]) for i, w in enumerate(whales) if (rec, i) in far and len(w) >= 4]
    rng = np.random.default_rng(0)
    for (site, unit), x in sorted(v.items()):
        if len(x) < 10:
            continue
        a, b = (np.argsort(np.argsort(k)) for k in np.array(x).T)
        k = np.corrcoef(a, b)[0, 1]
        chance = np.mean([np.corrcoef(rng.permutation(a), b)[0, 1] <= k for _ in range(4000)])
        print(f"{site} {unit}: {len(x)} whales, drift against range, rank correlation {k:+.2f}, as low by chance in {chance:.2%}")


if __name__ == "__main__":
    if sys.argv[1] == "drift":
        sys.exit(drift())
    for a in sys.argv[1:]:
        name, work = a.split("=")
        paths, cal, B = sorted(Path(work, "clicks").glob("*.npz")), pickle.load(open(f"{work}/far.pkl", "rb"))["cal"], theirs(name)
        known = L.frame([L.UP, L.BUILT, L.BUILT])
        paths = [p for p in paths if p.stem.split(".")[1] in B]
        with Pool(4) as p:
            if not np.abs(cal["T"].T @ cal["T"] - known.T @ known).max() < L.BENT:
                cal = L.as_built(np.concatenate(p.map(L.loud, paths, chunksize=8)))[0]
            R = [x for y in p.imap(job, [(q, cal) for q in paths], chunksize=4) for x in y]
        up = 2 if np.isfinite([x[2] for x in R]).sum() >= np.isfinite([x[3] for x in R]).sum() else 3
        best = (0, 1, 0)                                                              # their bearings = sense * ours + turn
        for s in (1, -1):
            off = np.array([F.turn(np.median(y[:, 1]) - s * np.interp(np.median(y[:, 0]), x[1][:, 0], x[1][:, 1])) for x in R for y in B[x[0]]])
            best = max(best, *((int((abs(F.turn(off - t)) < 4).sum()), s, t) for t in range(0, 360, 3)))
        _, s, turn = best
        both = []
        for x in R:
            for y in B[x[0]]:
                m = (y[:, 0] >= x[1][0, 0] - 60) & (y[:, 0] <= x[1][-1, 0] + 60)
                if m.any() and np.median(abs(F.turn(s * np.interp(y[m, 0], x[1][:, 0], x[1][:, 1]) + turn - y[m, 1]))) < 5:
                    both.append((x[up], np.median(y[m, 2])))
        both = np.array(both).reshape(-1, 2)
        f = np.isfinite(both[:, 0])
        q = both[f, 0] / both[f, 1]
        k = np.corrcoef(*(np.argsort(np.argsort(v)) for v in both[f].T))[0, 1] if f.sum() > 2 else np.nan
        print(f"{name}: {len(both)} whales in common, {f.sum()} with a range here" + (f". Ours over theirs {np.median(q):.2f} in the middle, {np.percentile(q, 10):.2f} to {np.percentile(q, 90):.2f} for four fifths, rank correlation {k:+.2f}" if f.any() else ""), flush=True)
