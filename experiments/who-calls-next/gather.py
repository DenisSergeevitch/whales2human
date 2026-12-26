#!/usr/bin/env python3
"""All calls of the test in one table: those that ../deep-callers had read and those that read.py found.

    python3 gather.py OUT calls.csv        OUT: the folder that read.py filled. Run it in the folder of work.py

A call that lies across a rest of the recorder is left out. For that the head of every recording is read from the archive.
"""
import csv, pathlib, sys
from multiprocessing import Pool
import rests as q
import whale as w

COLUMNS = "deployment file start clock kind clicks gaps level colour".split()


def one(name): return name, q.rests(q.pieces(name))


def main(out, table):
    R = [r for p in ("read-before.csv", "read-before-samoa.csv") for r in csv.DictReader(open(p))]; names = {(d, w.stamp(n)): n for d in sorted({r["deployment"] for r in R}) for n, _, _ in w.recordings(d)}
    with Pool(8) as p: J = dict(p.imap_unordered(one, sorted({names[r["deployment"], r["file"]] for r in R}), chunksize=4))
    cut = [r for r in R if q.across(J[names[r["deployment"], r["file"]]], float(r["start"]), float(r["start"]) + sum(map(float, r["gaps"].split())) / 1e3)]; new = [r for p in sorted(pathlib.Path(out).glob("*.calls.csv")) for r in csv.DictReader(open(p))]
    A = sorted([r for r in R if r not in cut] + new, key=lambda r: (r["deployment"], r["file"], float(r["start"])))
    with open(table, "w", newline="") as f: W = csv.DictWriter(f, COLUMNS, extrasaction="ignore", lineterminator="\n"); W.writeheader(); W.writerows(A)
    print(len(A), "calls,", len(new), "of them newly read. Across a rest and left out:", ", ".join(f"{r['deployment']} {r['file']}@{r['start']}" for r in cut) or "none")
    for d in sorted({r["deployment"] for r in A}): print(f"   {d}: {sum(r['deployment'] == d for r in A)} calls")


if __name__ == "__main__": main(*sys.argv[1:3])
