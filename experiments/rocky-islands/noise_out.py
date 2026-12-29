#!/usr/bin/env python3
"""The first rule and the halves of a hydrophone, with the noise taken out as well. Asked by @crimeacs on the pull request of this page, after the count. Nothing here has a vote.

    python3 noise_out.py counted.csv known_three.csv > noise_out.txt

Taking out is a straight line through all whales, as rest() of T-3821 does it for the angle: the noise beside the clicks in dB, and how loud the clicks are.
"""
import sys
from collections import defaultdict
import numpy as np
import islands
from more import recordings
from mooring import halves, line
from rules import column, rest
from verdict import NUMBERS, load, orders, pairs, rule1, units

WAYS = (("angle",), "the angle (as planned)"), (("angle", "noise_db"), "angle and noise"), (("angle", "noise_db", "loud"), "angle, noise and loudness")


def without(R, k, out):
    """The same whales, k without what goes with out. The angle goes out with it, and what mooring.py takes out once more is nothing."""
    y = rest(R, column(R, k), out) + np.median(column(R, k)); return [r | {k: v} for r, v in zip(R, y)]


def main(counted, known):
    R, K = load(counted), load(known)
    for k, name in NUMBERS:
        print(f"{name}, taken out:")
        for out, t in WAYS:
            d = pairs(units(R, k, out)); print(f"   {t}: rule 1 {rule1(R, k, out):.4f}, new and known recordings together {rule1(R + K, k, out):.4f}. Two hydrophones differ by " + ", ".join(f"{np.median(d[q]):.2f} {u}" for q, u in (("place", "at one place"), ("hydrophone", "the same one at two places"), ("neither", "nothing in common"))) + f". Halves: {line(halves(recordings(without(R, k, out), k)))}")
        U, N = units(R, k), units(R, "noise_db", ()); s = sorted(U); print("   goes with the noise over {} hydrophones: rank correlation {:+.2f}, chance {:.3f} to either side".format(len(s), *(lambda a, b: (a[0], min(1., 2 * min(a[1], b[1]))))(orders(np.array([N[u] for u in s]), np.array([U[u] for u in s])), orders(np.array([N[u] for u in s]), -np.array([U[u] for u in s])))))
    A = defaultdict(list); [A[r["place"], r["hydrophone"], r["recording"]].append(r["noise_db"]) for r in R]; print("the noise itself, halves: " + line(halves({u: float(np.median(v)) for u, v in A.items()})))


if __name__ == "__main__": main(*sys.argv[1:3])
