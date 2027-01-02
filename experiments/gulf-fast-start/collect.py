#!/usr/bin/env python3
"""One table of all calls from the files that scan.py wrote. looked: the whole call lies in a piece of the first look.

loud: how many clicks of the call are followed by another one at the same delay, from what scan.py kept in KEEP.

    python3 collect.py OUT KEEP calls.csv [deployment ...]
"""
import csv, json, pathlib, sys
import numpy as np
from multiprocessing import Pool
import whale as w
from score import DEPTH

COLUMNS = "deployment file start clock looked kind clicks gaps first4 level colour crowd ms rise db clutter top open back_ms back_rise back_db late_ms late_rise late_db late_clutter loud loud_ms loud_back".split()


def strong(a):
    path, depth, C = a; y = np.load(path); z = {k: y[k] for k in ("t", "s")}
    for c in C: T = c["start"] - float(y["t0"]) + np.r_[0, np.cumsum(c["gaps"])] / 1e3; c.update(w.loud(z, T, c["level"], w.window(depth - 10), [int(np.abs(z["t"] - u).argmin()) for u in T]))
    return C


def main(out, keep, table, only):
    n = 0
    with Pool(4) as pool, open(table, "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n"); W.writerow(COLUMNS)
        for p in sorted(pathlib.Path(out).glob("*.calls.json")):
            d = json.loads(p.read_text()); dep = d["deployment"]
            if only and dep not in only: continue
            look = json.loads(p.with_name(p.name.replace(".calls.", ".look.")).read_text()); pieces = {n: [(t, t + long) for t, long, _, _ in o] for n, o in look.items() if not isinstance(o, str)}; by = {}
            for c in d["calls"]: by.setdefault(pathlib.Path(keep) / dep / f"{w.stamp(c['file'])}_{int(c['start'] // 240):02d}.npz", []).append(c)
            for c in sorted((c for C in pool.imap_unordered(strong, [(q, DEPTH[dep], C) for q, C in by.items()], chunksize=8) for c in C), key=lambda c: (c["file"], c["start"])):
                end = c["start"] + sum(c["gaps"]) / 1e3; c = dict(c, looked=int(any(a <= c["start"] and end <= b for a, b in pieces.get(c["file"], []))), deployment=dep, clock=round(w.clock(c["file"]) + c["start"], 3), gaps=" ".join(f"{g:g}" for g in c["gaps"]), file=w.stamp(c["file"])); W.writerow([c[k] for k in COLUMNS]); n += 1
    print(n, "calls in", table)


if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
