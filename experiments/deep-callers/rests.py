#!/usr/bin/env python3
"""Rests inside the recordings. A file of this collection is 30 pieces of 75 s put together. Where a recorder rests between two pieces the sound shows no gap. Only the head of the file knows, in the block "harp" of the recorder's own format, which holds the time of each piece.

    python3 rests.py calls.csv [out.csv]        reads the head of every recording in the table (8 kB each) and prints where a recorder rested, which calls lie across a rest,
                                                and by how much the column "clock" is off. With a second name it writes the table with the right clock
"""
import calendar, csv, sys
import numpy as np
from collections import defaultdict
from multiprocessing import Pool
import whale as w


def pieces(name):
    """Second in the file and UTC of the start of each piece, and last the second at which the file ends."""
    b = w.fetch(name, 0, 8000); i = b.index(b"harp") + 8; o, p = [], 0
    for k in range(i + 56, i + 56 + 32 * int.from_bytes(b[i + 36:i + 38], "little"), 32):
        y, mo, d, h, m, s = b[k:k + 6]; o.append((p / 2 / w.FS, calendar.timegm((2000 + y, mo, d, h, m, s)) + int.from_bytes(b[k + 6:k + 8], "little") / 1e3)); p += int.from_bytes(b[k + 12:k + 16], "little")
    return np.array(o + [(p / 2 / w.FS, np.nan)])


def when(P, s):
    """UTC of second s of the file."""
    k = max(0, int(np.searchsorted(P[:-1, 0], s, "right")) - 1); return float(P[k, 1] + s - P[k, 0])


def rests(P):
    """Seconds in the file at which the recorder had rested."""
    return P[1:-1, 0][np.abs(np.diff(P[:-1, 1]) - np.diff(P[:-1, 0])) > .05]


def across(J, a, b):
    """Does a rest lie between second a and second b?"""
    return bool(((J > a) & (J <= b)).any())


def one(a): return a, pieces(a[2])


if __name__ == "__main__":
    R = list(csv.DictReader(open(sys.argv[1]))); K = sorted({(r["deployment"], r["file"]) for r in R}); N = {(d, w.stamp(n)): n for d in sorted({d for d, _ in K}) for n, _, _ in w.recordings(d)}
    with Pool(8) as p: P = {(d, f): q for (d, f, _), q in p.imap_unordered(one, [(*k, N[k]) for k in K], chunksize=4)}
    off = defaultdict(list); cut = []
    for r in R:
        q = P[r["deployment"], r["file"]]; s = float(r["start"]); e = s + sum(map(float, r["gaps"].split())) / 1e3; u = when(q, s) - float(r["clock"]); off[r["deployment"]].append(u)
        if abs(u) > .01: r["clock"] = f"{float(r['clock']) + u:.3f}"
        if across(rests(q), s, e): cut.append(f"{r['deployment']} {r['file']}@{r['start']}")
    for d in off: n = [k for k in K if k[0] == d]; print(f"{d}: {len(n)} recordings, {sum(len(rests(P[k])) > 0 for k in n)} with rests inside, {len(off[d])} calls, clock off by up to {np.abs(off[d]).max() / 60:.1f} minutes, {int((np.abs(off[d]) > 1).sum())} calls by more than a second")
    print("a rest lies inside these calls:", ", ".join(cut) or "none")
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", newline="") as f: W = csv.DictWriter(f, list(R[0]), lineterminator="\n"); W.writeheader(); W.writerows(R)
