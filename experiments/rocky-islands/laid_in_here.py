#!/usr/bin/env python3
"""Do we get back loud echoes, as rock sends them? ../two-numbers/laid_in.py had asked it for echoes of -28 to -16 dB at recorders of the Gulf. Here the same program lays -28 to -4 dB into clicks of whales beside islands.

    KEEP_CLICKS=1 python3 read_islands.py laid_in_hours.csv KNOWN        keeps the clicks of known recordings
    python3 laid_in_here.py laid_in.csv 2 KNOWN/*.npz                    two whales of each, drawn by lot
    python3 laid_in_here.py table laid_in.csv > laid_in.txt

They are laid 14.6 to 19.2 ms after the click. The ground can answer there for a whale right overhead, but most whales stand lower, and their echo is over by then.
"""
import csv, sys
from multiprocessing import get_context
import numpy as np
import islands
import laid_in

laid_in.SIZE = (-28., -22., -16., -10., -4.)


def table(R):
    print(f"{len({(r['recording'], r['whale']) for r in R})} whales in {len({r['recording'] for r in R})} recordings. Middle, and the middle half\n\nput in: size  stretch    found    measured: size            stretch")
    for a in laid_in.SIZE:
        for b in laid_in.STRETCH: Q = [r for r in R if float(r["size"]) == a and float(r["late"]) == b]; K = [r for r in Q if int(r["found"])]; q = [np.quantile([float(r[k]) for r in K] or [np.nan], [.5, .25, .75]) for k in ("all_db", "stretch")]; print(f"{a:12.0f} {b:8.1f} {len(K):6d} of {len(Q):3d}   {q[0][0]:6.1f} ({q[0][1]:.1f} to {q[0][2]:.1f})   {q[1][0]:5.2f} ({q[1][1]:.2f} to {q[1][2]:.2f})")


if __name__ == "__main__":
    if sys.argv[1] == "table": table(list(csv.DictReader(open(sys.argv[2])))); sys.exit()
    with get_context("fork").Pool(4) as pool: R = [r for o in pool.imap(laid_in.one, [(f, int(sys.argv[2])) for f in sorted(sys.argv[3:])]) for r in o]
    with open(sys.argv[1], "w", newline="") as g: o = csv.DictWriter(g, list(R[0])); o.writeheader(); [o.writerow({k: f"{v:.4g}" if isinstance(v, float) else v for k, v in r.items()}) for r in R]
