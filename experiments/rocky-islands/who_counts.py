#!/usr/bin/env python3
"""Which whales count, and their two numbers: python3 who_counts.py whales.csv minutes.csv beside.csv counted.csv

The three tables come from ../two-numbers (two_numbers.py, the same with `minutes`, beside.py). The two numbers are made again here from the single minutes, with a sharper choice of minutes than there. All limits were set before the new sound was opened.
1. A minute counts if its first return comes 6 ms after the click or later. Before that the whale's own second pulse can stand in the window (T-3821). It must also have passed the cut there, 22 degrees by the delay that is followed.
2. A whale needs three such minutes. Its numbers are the mean of them, each weighted by one over its noise squared.
3. Noise: -30 dB of the click or less. The limit asks the noise alone and never the echo, so it cannot choose strong or weak echoes. It is wide, because at rock the noise grows with the echo.
4. At most 5 of 100 clicks may be cut off at the end of the recorder's scale.
5. It must not be like a ship: the delay of its echo off the surface moves by 3 of 100 or more, and no other line stands at a whole multiple of it.
first_db is the energy up to .15 ms after the first return, late_db what comes later. Column `no`: why a whale does not count, empty if it does.
"""
import csv, sys
from collections import defaultdict
import numpy as np
import islands
import region
from two_numbers import LOW, db

FIRST, FEW, NOISE, CUT, STILL = 6., 3, -30., .05, .03


def whale(r, m, b):
    """Row of whales.csv, its minutes (first return, energy, late energy, noise, passed the cut), its row of beside.csv."""
    a = m[(m[:, 4] > 0) & (m[:, 0] >= FIRST)]; o = {k: r[k] for k in ("place", "deployment", "recording", "whale")}; o.update(hydrophone=islands.RECORDERS[r["deployment"]]["hydrophone"], minutes=len(a))
    if len(a) < FEW: return o | dict(no="fewer than three minutes with a first return at 6 ms or later")
    q = a[:, 3] ** -2; back, late = q @ a[:, 1:3] / q.sum(); d = float(np.median(a[:, 0])); reach = 2e3 * region.mic(r["place"]) / 1500; noise = float(r["noise_db"]) + 5 * np.log10(float(r["minutes"]) / len(a)); all_db = float(db(back)); full = float(r["full"] or "nan")
    no = "noise" if noise > NOISE else "clicks cut off" if full > CUT else "like a ship" if float(b["line_moves"]) < STILL or int(b["multiples"]) else ""
    return o | dict(delay_ms=d, angle=float(np.degrees(np.arcsin(min(1., d / reach)))), all_db=all_db, stretch=float(np.clip(late / max(back, 2 * LOW), 0, 1)), first_db=float(db(back - late)), late_db=float(db(late)), noise_db=noise, loud=float(r["loud"]), full=full, copy_stretch=float(r["copy_stretch"]), nowhere_db=float(r["nowhere_db"]), surface_ms=float(b["surface_ms"]), pulse_ms=float(b["pulse_ms"]), line_moves=float(b["line_moves"]), no=no)


def counted(whales, minutes, beside):
    M = defaultdict(list); [M[r["recording"], r["whale"]].append([float(r[k]) for k in ("first_ms", "energy", "late", "noise", "used")]) for r in csv.DictReader(open(minutes))]; B = {(r["recording"], r["whale"]): r for r in csv.DictReader(open(beside))}
    return [whale(r, np.array(M[r["recording"], r["whale"]]), B[r["recording"], r["whale"]]) for r in csv.DictReader(open(whales))]


COLUMNS = "place deployment recording whale hydrophone minutes delay_ms angle all_db stretch first_db late_db noise_db loud full copy_stretch nowhere_db surface_ms pulse_ms line_moves no".split()

if __name__ == "__main__":
    R = counted(*sys.argv[1:4])
    with open(sys.argv[4], "w", newline="") as f: o = csv.DictWriter(f, COLUMNS); o.writeheader(); [o.writerow({k: f"{v:.4g}" if isinstance(v, float) else v for k, v in r.items()}) for r in R]
    why = defaultdict(int); [why.__setitem__(r["no"] or "counts", why[r["no"] or "counts"] + 1) for r in R]; print(len(R), "whales:", ", ".join(f"{k} {n}" for k, n in sorted(why.items(), key=lambda x: -x[1])))
