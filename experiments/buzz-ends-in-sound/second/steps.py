"""Counted after the reading: where in the last four steps do the ends go back? score.py keeps only yes or no of a planted end, so every place of the 45 real ends is planted once more, with other random numbers, and the read ends are kept.

python3 steps.py FIRST NEW sperm-whale-dialogues.csv BUZZES     needs the sound, 25 minutes on seven cores. Writes
  steps.csv   for each place, way of planting, kind and source (date of the calls or whale) and for each pattern of the last four steps, how many of the planted ends have it in truth (planted) and how many of those that count are read with it (read).
              A step is one gap against the gap before it: 1 longer, 0 not longer. 1111 is a steady end
  shown.csv   the last gaps of one planted call and one planted buzz of each place as the program reads them, for the picture: drawn at random, but with as many steady ones among them as among all

python3 steps.py tables sperm-whale-dialogues.csv BUZZES     prints the same shares from the tables of Dominica themselves, without any sound (tables.txt)"""
import csv
import sys
import zlib
from collections import Counter, defaultdict
from multiprocessing import Pool

import numpy as np

import net
import reader
import rulers
from ends import both, follow
from four import HERE
from plants import CUT, plant, turned, voice
from score import BUZZES, CHANGED, FINISHED, KINDS, WAYS, last_gap, sing

GAPS = 8


def pattern(clicks):
    return "".join("1" if up else "0" for up in np.diff(np.diff(clicks[-6:])) > 0)


def place(job):
    """Plants both rulers in one place as score.plant_all does, five ways of planting, and gives back every end: way, kind, source, pattern in truth, pattern as read (None if it does not count), last gaps as read in ms."""
    folder, r, nets, C, B, V, heap = job
    s, middle, own, n, c = follow(folder, r, nets)
    day, mine, out = reader.day(r), voice(s, c[:-CUT]), []
    voices = [v for i, d, v in V if i != r["id"] and (day not in heap or heap.get(d) == heap[day])]
    for way in WAYS:
        rng = np.random.default_rng(zlib.crc32(f"{r['id']} {way} steps".encode()))
        call, buzz = rulers.rhythms(C, B, float(np.median(np.diff(middle))) / s.rate, s.deaf / s.rate, rng)
        for kind, L in zip(KINDS, (call, [buzz[i] for i in rng.permutation(len(buzz))[:BUZZES]])):
            for who, gaps in L:
                odd, v, levels = 1 + int(rng.integers(3)), None, None
                if way in CHANGED:
                    v, levels = turned(mine, rng) if way == "turned" else voices[rng.integers(len(voices))], np.zeros(CUT)
                    levels[-odd:] = rng.uniform(-8, 8, odd)
                z, new = plant(s, c, gaps, rng, "strange" if way in ("other", "turned") else way, v, odd, levels)
                q = reader.Reader(z, own, nets)
                g = np.array(q.follow(c[:-CUT], len(c) + 25))
                counts = q.silent(list(g)) and last_gap(g, middle) >= FINISHED
                out.append((way, kind, who, pattern(np.r_[c[:-CUT], new]), pattern(g) if counts else None, [round(1000 * x / s.rate, 1) for x in np.diff(g)[-GAPS:]]))
    return r["id"], out


def tables(calls, buzzes):
    C, B = rulers.calls(calls), rulers.buzzes(buzzes)
    for name, q in (("long calls", C), ("hunting buzzes", B)):
        up = np.array([np.diff(g[-5:]) > 0 for _, g, _ in q])
        part = lambda x: f"{x.all(1).sum()} of {len(x)}, {x.all(1).mean():.0%}"
        print(f"{name}: all four steps up {part(up)}; the last two {part(up[:, 2:])}; the two before {part(up[:, :2])}. Median pace {1000 * np.median([p for *_, p in q]):.0f} ms")
    pace, steady = np.array([p for *_, p in B]), np.array([(np.diff(g[-5:]) > 0).all() for _, g, _ in B])
    edge = np.quantile(pace, np.linspace(0, 1, 6))
    print("buzzes by speed, from the fastest fifth to the slowest, steady: " + ", ".join(f"{steady[(pace >= a) & (pace <= b)].mean():.0%}" for a, b in zip(edge, edge[1:])))


if __name__ == "__main__" and sys.argv[1] == "tables":
    tables(*sys.argv[2:4])
elif __name__ == "__main__":
    first, new, calls, buzzes = sys.argv[1:5]
    N, series = net.Networks(), both(first, new)
    ids = {r["id"] for name in ("again.csv", "read.csv") for r in reader.rows(HERE / name)}
    C, B = rulers.calls(calls), rulers.buzzes(buzzes)
    with Pool(7) as p:
        V = [v for v in p.map(sing, [(f, r) for f, r, _ in series[:143:4]], chunksize=1) if v]
        P = dict(p.map(place, [(f, r, N.of(reader.day(r)), C, B, V, N.heap) for f, r, _ in series if r["id"] in ids], chunksize=1))
    with open(HERE / "steps.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("id way kind source steps planted read".split())
        for i in sorted(P):
            t, q = Counter((way, kind, who, true) for way, kind, who, true, _, _ in P[i]), Counter((way, kind, who, read) for way, kind, who, _, read, _ in P[i] if read)
            w.writerows((i, *k, t[k], q[k]) for k in sorted(set(t) | set(q)))
    rng, finished = np.random.default_rng(1), sorted(r["id"] for name in ("again.csv", "read.csv") for r in reader.rows(HERE / name) if r["finished"] == "1")
    with open(HERE / "shown.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "id", "way", "source", *(f"gap_{k}" for k in range(1 - GAPS, 1))])
        for kind in KINDS:
            count = {i: [x for x in P[i] if x[1] == kind and x[4] and len(x[5]) == GAPS] for i in finished}
            steady = round(len(finished) * np.mean([np.mean([x[4] == "1111" for x in q]) for q in count.values()]))
            for n, i in enumerate(rng.permutation(finished)):
                q = [x for x in count[i] if (x[4] == "1111") == (n < steady)]
                x = q[rng.integers(len(q))]
                w.writerow([kind, i, x[0], x[2], *x[5]])
    print(sum(map(len, P.values())), "ends planted in", len(P), "places")
