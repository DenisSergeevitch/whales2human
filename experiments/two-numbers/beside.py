#!/usr/bin/env python3
"""What else we measured at every whale after the count, from the sets that read_hours.py wrote: python3 beside.py beside.csv SETS/*.pkl

surface_ms   delay of the echo off the sea surface. With the angle it gives the distance and the depth of the whale
pulse_ms     the whale's own second pulse: the highest steady peak 2.4 to 6.6 ms after the click. Steady means at the same delay in the middle minute of the whale. pulse_db its energy, .3 ms to both sides, in dB of the click
in_window    share of the minutes in which this pulse stands in the window of the ground's echo, .4 ms before the first return to 2.4 ms after it
before_30_db, before_36_db    what "comes back" 3.0 and 3.6 ms before the first return, where the ground cannot answer yet. Empty if that is less than 4.6 ms after the click
line_moves, multiples         is it a whale at all? A whale is found by a line of echoes off the surface. line_moves: by what share of itself the delay of this line changes through its minutes. multiples: how many other lines of the recording keep to a small whole multiple of it, such as 2 : 1 or 3 : 2. A ship's propeller keeps its beat and makes lines at one, two and three beats
simple_db, simple_top         a very simple second measure. The minutes are laid over each other along the way as followed, each with the same weight, nothing is taken off but the mean of 14.5 to 19 ms. simple_db: energy from 2.5 ms before the way to 4 ms after it. simple_top: the share of it in the best .35 ms
"""
import csv, pickle, sys
from math import gcd
import numpy as np
import gulf, region
from first_return import course, first
from pairs import axis
from two_numbers import BEFORE, END, LOW, STEEP, X, db, numbers, part, ways
from way import ZERO, noise, smooth

LEAST = 4.6                                                                       # ms


def beside(w, usual):
    n = numbers(w, usual)
    if n is None: return None
    r = n[0]; M, D = w["M"], axis(w["rate"])[2]; reach = 2e3 * region.mic(w["place"]) / 1500; k = [i for i in np.nonzero(w["each"] > 0)[0] if w["D"][i] / reach >= np.sin(np.radians(STEEP))]; s = first(*course(w, k, D)); at = np.array([w["D"][i] * np.exp(s) for i in k])
    y = np.median([smooth(m["E"][ZERO]) for m in M], 0); g = np.arange(2., 9., .05); y = np.interp(g, D, y); p = np.where((g > 2.4) & (g < 6.6), y, 0).argmax(); o = dict(recording=r["recording"], whale=r["whale"], surface_ms=float(np.median([M[i]["ms"] for i in k])), pulse_ms=float(g[p]), pulse_db=float(10 * np.log10(max(y[max(0, p - 6):p + 7].sum() * .05, 1e-6))), in_window=float(np.mean((g[p] > at - .4) & (g[p] < at + 2.4))))
    near = (X > -.5) & (X < END)
    for d in (3., 3.6):
        E, N = [], []
        for i in k: a = w["D"][i] * np.exp(s) - d + X; E.append(np.interp(a, D, M[i]["E"][w["v"][i]] - w["still"], left=np.nan, right=np.nan)); N.append(np.median(np.interp(a[near], D, noise(M[i]))))
        q = 1 / np.array(N) ** 2; t = part((np.array(E) * q[:, None]).sum(0) / q.sum(), BEFORE, END); o[f"before_{round(10 * d)}_db"] = float(db(t)) if np.isfinite(t) and r["delay_ms"] - d > LEAST else ""
    e = np.arange(-2.5, 4.01, .05); z = np.mean([np.interp(w["D"][i] + e, D, M[i]["E"][w["v"][i]]) for i in k], 0) - np.mean([M[i]["E"][w["v"][i]][(D >= 14.5) & (D <= 19)].mean() for i in k]); a = z.sum() * .05; o["simple_db"] = float(db(a)); o["simple_top"] = float(np.clip(np.convolve(z, np.ones(7), "same").max() * .05 / max(a, 2 * LOW), 0, 1)); return o


def beats(files, near=.008, wide=.02):
    """line_moves and multiples of every line of these recordings, also of those that were not followed."""
    out = {}; whole = [(p, q) for p in range(1, 6) for q in range(1, 6) if p != q and gcd(p, q) == 1]
    for f in files:
        L = {(w["file"], w["whale"]): (np.array([m["mid"] for m in w["M"]]), np.array([m["ms"] for m in w["M"]])) for w in pickle.load(open(f, "rb"))}; near_by = {k: set() for k in L}
        for a in L:
            for b in L:
                k = (L[b][0] >= L[a][0].min() - .01) & (L[b][0] <= L[a][0].max() + .01)
                if a == b or k.sum() < 3: continue
                r = L[b][1][k] / np.interp(L[b][0][k], *L[a]); m = np.median(r)
                if min(abs(m * q / p - 1) for p, q in whole) < near and np.ptp(r) / m < wide: near_by[a].add(b); near_by[b].add(a)
        out |= {k: dict(line_moves=float(np.ptp(v[1]) / np.median(v[1])), multiples=len(near_by[k])) for k, v in L.items()}
    return out


if __name__ == "__main__":
    U = np.array([[float(r["delay_ms"]), float(r["energy_per_ms"])] for r in csv.DictReader(open(gulf.HERE / "leftover.csv"))]).T; K = beats(sys.argv[2:]); R = [r | K[r["recording"], r["whale"]] for r in (beside(w, U) for w in ways(sys.argv[2:])) if r]
    with open(sys.argv[1], "w", newline="") as f: o = csv.DictWriter(f, list(R[0])); o.writeheader(); [o.writerow({k: f"{v:.4g}" if isinstance(v, float) else v for k, v in r.items()}) for r in R]
    print(len(R), "whales")
