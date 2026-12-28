"""The trial of trial.md: in how many recordings of the days that T-3158 has read are two ships heard at once? Writes results/trial-blocks.csv and prints counts, no direction

The first version counted each ship by itself and took the smaller count (results/trial.txt). It is in commit 4bdee5f473.

    python3 trial.py WORK SOUND        WORK: the folder of ships.py of T-3158 with the ship positions, SOUND: a folder for the recordings"""
import csv
import datetime as dt
import gzip
import re
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import blocks
import hear as H

sys.path[:0] = [str(H.HERE.parent / "recorder-turns")]
import ships as SH  # noqa: E402
import turns as T  # noqa: E402

FAR, APART, THIRD, SLOW, LONG = 8.0, 30.0, 1.3, 3.0, 180
FIRST, LAST = "20180620", "20181111"


def known():
    days = re.findall(r"\b20\d{6}\b", (H.HERE.parent / "whale-minutes" / "ships-days.txt").read_text())
    return sorted({d for d in days if FIRST <= d <= LAST})


def when(stamp):
    return dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.UTC).timestamp()


def north():
    """North, place and clock of the recorder from the known passages, as T-3294 has them"""
    P = T.load(H.HERE.parent / "whale-minutes")[H.NAME]
    v, _, left = T.fit(P)
    return T.fit([p for p, r in zip(P, left) if np.median(abs(r)) < T.MISS])[0][:4]


def third(ships, q, near):
    """Is another ship nearer than this, m, whatever its speed and however old its positions? stretches() leaves out slow ships and those with a gap of seven minutes"""
    for w in ships:
        if w[0, 0] - 420 < q[0] and q[-1] < w[-1, 0] + 420 and np.median(np.hypot(np.interp(q, w[:, 0], w[:, 1]), np.interp(q, w[:, 0], w[:, 2]))) < near:
            return True
    return False


def stretches(work, day, v):
    """Recording, start, bearings of the two ships in twelve blocks"""
    lat, lon = SH.spot(H.NAME)
    ships = defaultdict(set)
    for x in csv.DictReader(gzip.open(work / "ais" / f"{day}.csv.gz", "rt")):
        t = dt.datetime.fromisoformat(x["time"]).replace(tzinfo=dt.UTC).timestamp()
        ships[x["ship"]].add((t, (float(x["lon"]) - lon) * 111200 * np.cos(np.radians(lat)), (float(x["lat"]) - lat) * 111200, float(x["knots"] or 0), float(x["length"] or 0)))
    every = {k: np.array(sorted(w)) for k, w in ships.items()}
    ships = {k: w for k, w in every.items() if len(w) > 4}
    out = []
    for stamp, files in sorted(SH.recordings(work, H.NAME, SH.asked()[H.NAME][0], day).items()):
        for a in range(0, 1081 - LONG + 45, LONG):
            q, here = when(stamp) + a + np.arange(12) * 15 + 7.5, []
            for k, w in ships.items():
                i = np.searchsorted(w[:, 0], q).clip(1, len(w) - 1)
                if q[0] < w[0, 0] or q[-1] > w[-1, 0] or (w[i, 0] - w[i - 1, 0]).max() > 420 or np.median(w[i, 3]) <= SLOW:
                    continue
                p = dict(t=q, way=w[:, :3], speed=max(np.median(w[i, 3]) * 0.5144, 2.0))
                b = 0.4 * max(w[0, 4], 30.0)
                away, true = T.where(p, *v[1:4], b)
                if away.min() < 1.3 * 1000 * FAR:
                    moved = [T.slope(q, T.turn(T.where(p, v[1] + e, v[2] + n, v[3] + c, b)[1] - true)) for e, n, c in ((T.WRONG, 0, 0), (0, T.WRONG, 0), (0, 0, T.LATE))]
                    here.append((np.median(away) / 1000, v[0] + true, np.hypot.reduce(moved), k))
            here.sort(key=lambda x: x[0])
            if len(here) < 2 or here[1][0] >= FAR or (len(here) > 2 and here[2][0] < THIRD * here[1][0]):
                continue
            (_, w1, m1, k1), (_, w2, m2, k2) = here[:2]
            if max(m1, m2) < T.SOFT and abs(T.turn(w1 - w2)).min() >= APART:
                out.append((stamp, files, a, w1, w2, here[0][0], here[1][0], k1, k2, third([w for k, w in every.items() if k not in (k1, k2)], q, 1000 * THIRD * here[1][0])))
    return out


def marks(f):
    """Limit, direction, block: is it heard? f: blocks as from H.fit. The same for the trial and for the made-up ways of limit.py"""
    return np.array([[(f[:, k + 2] > q) & (abs(f[:, k]) < H.EDGE) for k in (0, 1)] for q in blocks.LIMITS])


def heard(job):
    folder, stamp, files, a, w1, w2, *_ = job
    x = H.sound(files, folder)[:, a * H.RATE : (a + LONG) * H.RATE]
    if x.shape[1] < LONG * H.RATE:
        return None
    c = H.blocks(H.spectra(x))[1]
    f = np.array([H.fit(r, (p, q)) for r, p, q in zip(c, w1, w2)])
    ways = np.array([w1, w2])
    y, g, h = H.track(c, (np.arange(12) - 5.5) / 4, ways, H.seeds(c, ways))
    return marks(f), bool(min(g, h) > 0.512 and max(abs(y[0]), abs(y[3])) < H.EDGE)


def main(work, folder):
    v = north()
    some = [s for d in known() for s in stretches(work, d, v)]
    recordings = sorted({s[0] for s in some})
    print(f"{len(known())} known days: {len(some)} stretches in {len(recordings)} recordings on {len({r[:8] for r in recordings})} days, {len({frozenset(s[7:9]) for s in some})} pairs of ships", flush=True)
    if len(sys.argv) > 3:
        return
    for r in recordings:                                                    # one after the other: the archive is slow with many at once
        H.sound(next(s[1] for s in some if s[0] == r), folder)
    with Pool(4) as pool:
        out = pool.map(heard, [(folder, *s) for s in some], chunksize=1)
    with open(blocks.TRIAL, "w", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(["recording", "from_s", "block", *(f"{ship}_{q:.2f}" for q in blocks.LIMITS for ship in ("near", "far")), "both_over_three_minutes", "third_ship"])
        for s, o in zip(some, out):
            for b in range(12):
                w.writerow([s[0], s[2], b + 1, *(o[0][:, :, b].ravel().astype(int) if o else [""] * 4), int(o[1]) if o else "", int(s[9])])
    blocks.trial()


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
