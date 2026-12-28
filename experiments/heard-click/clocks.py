#!/usr/bin/env python3
"""How large a push could the test of T-3145 have missed? That hangs on how the listening whale keeps time (clocks-plan.md).

  clocks.py plant FOLDER CLOCK:MS[,CLOCK:MS ...] FIRST LAST [--who all|nearest]   one set of whales that never met for each seed, one line for each clock and push
  clocks.py read FILE ...                                                        counts and limits of those lines

FOLDER holds the four files that `heard.py fetch` makes. A clock says from which beat of A, and over which length, B reckons the phase of a click:
  completed   the beat that is running, with the length it will turn out to have (T-3145)
  beats       the last beat, with the middle one of the seven lengths before it. They are over, but the fit that made them has seen later marks too (ahead.py)
  kept        as beats, but the last beat is one that our click list has. The lengths are those of `beats`: they still know where a beat is missing
  gaps        the last beat that our click list has, with the middle one of the seven gaps before it between such beats. A missing beat makes a double gap
  marks       the last mark of our click list, stray ones too, with the middle one of its seven gaps before it (#3515)
In beats and kept a run of fewer than seven lengths goes by those that it has, and its first beat pushes nobody. In gaps and marks the first seven push nobody.
Only marks goes by nothing but what has been heard so far. The other clocks use beats of a fit to the whole train.
"""
import argparse, collections, csv, gzip, sys, zlib
from copy import copy, deepcopy
from pathlib import Path
from types import SimpleNamespace
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import heard as h  # noqa: E402

REAL = {"all": 0.343, "nearest": 0.303}   # ms2: the estimates of the real whales, results/score.txt
TOLD = 2.06 / 2.2                         # of a push at the whale the sound keeps this much (plan.md)
MOST = 3                                  # of 64 sets may come out as low as the real whales


def clock(A, name):
    """The beats of whale A as this listener has them, and how long each is thought to last."""
    if name == "completed": return A
    if name in ("marks", "gaps"):
        beats = A.raw if name == "marks" else A.beats[np.isin(A.beats, A.t)]
        length = np.full(len(beats), np.nan)
        if len(beats) > h.MEMORY: length[h.MEMORY:] = np.median(np.lib.stride_tricks.sliding_window_view(np.diff(beats), h.MEMORY), axis=1)
        length[(length <= h.LIMITS[0]) | (length >= h.LIMITS[1])] = np.nan
    else:
        beats, length, last = A.beats, np.full(len(A.beats), np.nan), []
        for j in range(1, len(beats)):
            last = (last + [A.beat[j - 1]])[-h.MEMORY:] if np.isfinite(A.beat[j - 1]) else []      # a new run starts anew
            if last: length[j] = np.median(last)
        if name == "kept": own = np.isin(beats, A.t); beats, length = beats[own], length[own]
    return SimpleNamespace(beats=beats, beat=length, at=A.at, age=A.age)


def thin(R, rows, seed, real):
    """In every recording as many pair-minutes as its real whales have, or all if there are fewer. Which ones does not hang on clock or push."""
    by = collections.defaultdict(list)
    for r in rows: by[r[0]].append(r)
    draw = lambda r: zlib.crc32(f"{seed} {r[0]} {r[1]} {r[2]} {r[3]}".encode())
    return [r for i, some in by.items() for r in sorted(some, key=draw)[:real[R[i][:2]]]]


def real_minutes(who):
    """Pair-minutes of the real whales in each recording. No score is read."""
    seen = collections.Counter()
    with gzip.open(HERE / "results/pairs.csv.gz", "rt", newline="") as f: rows = [(r["recorder"], r["recording"], r["whale_b"], r["minute"]) for r in csv.DictReader(f)]
    for r in rows if who == "all" else set(rows): seen[r[:2]] += 1
    return seen


def plant(folder, arms, first, last, who):
    R, real = h.load(folder), real_minutes(who); rho = h.hang(R); clocks = {c: {A: clock(A, c) for _, _, W in R for A in W.values()} for c in {c for c, _ in arms}}
    for seed in range(first, last + 1):
        rng = np.random.default_rng(seed); donors = h.strangers(R, rng)
        for c, ms in arms:
            draw, rows = deepcopy(rng), []
            for i, (name, _, W) in enumerate(R):
                for n, B in W.items():
                    if not donors[i] or not B.minutes: continue
                    moved = copy(B)
                    if ms: moved.set(h.pushed(B, [clocks[c][A] for A in donors[i].values()], ms * TOLD, who, False, draw), B.n)
                    rows += [(i, n, o, *v) for o, A in donors[i].items() for v in h.pair(A, moved, rho[name])]
            rows = rows if who == "all" else h.nearest(rows); out = [h.total(x, np.random.default_rng(seed + 1000000)) for x in (rows, thin(R, rows, seed, real))]
            print(seed, who, c, f"{ms:.2f}", *(f"{e:.6f} {sd:.6f} {p:.4f} {n}" for e, sd, p, n, _ in out), flush=True)


def read(files):
    sets = collections.defaultdict(dict)
    for f in files:
        for x in map(str.split, open(f)): sets[x[1], x[2], float(x[3])][int(x[0])] = [float(v) for v in x[4:]]
    print("push from  clock      ms    sets  as low as the real whales  middle estimate, SD by chance, pair-minutes  | all pair-minutes: as low, limit of plan.md below the push")
    for (who, c, ms), v in sorted(sets.items()):
        v = np.array(list(v.values())); low, top = (v[:, 4] <= REAL[who]).sum(), (v[:, 0] <= REAL[who]).sum(); limit = np.sqrt(np.maximum(0, v[:, 0] + 1.645 * v[:, 1]) / h.GAIN[who])
        print(f"{who:9s}  {c:9s}  {ms:.2f}  {len(v):4d}  {low:3d}  {np.median(v[:, 4]):+.2f} {np.median(v[:, 5]):.2f} {np.median(v[:, 7]):,.0f} | {top:3d} {(limit < ms).sum():3d}")
    for who, c in sorted({k[:2] for k in sets}):
        tried = sorted((ms, sum(x[4] <= REAL[who] for x in v.values()), len(v)) for (w, k, ms), v in sets.items() if (w, k) == (who, c)); best = None
        for ms, low, n in reversed(tried):
            if n < 64 or low > MOST: break
            best = ms
        print(f"{who}, {c}: " + ("no limit in what was tried" if best is None else f"a push of {best:.1f} ms or more would have shown" + ("" if best > tried[0][0] else ", and smaller ones were not tried")))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q = p.add_subparsers(dest="what", required=True)
    a = q.add_parser("plant"); a.add_argument("folder"); a.add_argument("arms"); a.add_argument("first", type=int); a.add_argument("last", type=int); a.add_argument("--who", default="all", choices=("all", "nearest"))
    a = q.add_parser("read"); a.add_argument("files", nargs="+"); a = p.parse_args()
    if a.what == "read": return read(a.files)
    plant(a.folder, [(x.split(":")[0], float(x.split(":")[1])) for x in a.arms.split(",")], a.first, a.last, a.who)


if __name__ == "__main__": main()
