#!/usr/bin/env python3
"""Does the test see a dive when there is one? The way of hunting whales, whose steady clicks go on while they dive and come up, by the same two rules as for the callers.

    python3 control.py KEEP control.csv        KEEP: the folder that scan.py filled
"""
import csv, pathlib, sys
import numpy as np
from collections import Counter
from multiprocessing import Pool
import whale as w
import hearing as h
import direction as d
from score import DEPTH


def one(a):
    """Every train of hearing.py whose echo is heard in the window: its way from the clicks within 45 s."""
    f, depth = a; o = []; end = w.window(depth - 10); z = h.tile(f); z["at"] = 0.
    for near, far in h.hunting(a):
        if not (h.readable(near) and h.heard(near)): continue
        ms = near["loud_ms"] if h.strong(near) else near["ms"]; o.append(dict(d.way(z, near["middle"], near["level"], ms, depth, h.strong(near)), deployment=f.parent.name, stretch=f.stem, middle=round(near["middle"], 2), own_ms=ms, loud=int(h.strong(near)), fooled=int(h.fooled(near))))
    return o


COLUMNS = "deployment stretch middle own_ms loud fooled way clicks score speed ms back_score back_speed back_ms".split()


def main(keep, out):
    with Pool(4) as p: R = [r for o in p.imap(one, [(f, DEPTH[x.name]) for x in sorted(pathlib.Path(keep).iterdir()) if x.is_dir() for f in sorted(x.glob("*.npz"))], chunksize=4) for r in o]
    with open(out, "w", newline="") as f: W = csv.DictWriter(f, COLUMNS, restval="", lineterminator="\n"); W.writeheader(); W.writerows(R)
    n = Counter(r["way"] for r in R); print(f"{len(R)} hunting whales with an echo in the window: " + ", ".join(f"{k} {n[k]}" for k in ("down", "level", "up", "cannot tell")) + f", in {len({(r['deployment'], r['stretch']) for r in R if r['way'] == 'down'})} stretches a whale on its way down")


if __name__ == "__main__": main(*sys.argv[1:3])
