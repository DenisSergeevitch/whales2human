#!/usr/bin/env python3
"""The same whales, but the window of both numbers begins at the strongest return, the way that the program follows, and not at the first return. Looked at after the count of plan.md, because in 17 of 237 whales the strongest return lies outside the window. No vote.

    python3 strongest.py FOLDER SETS/*.pkl          -> FOLDER/whales.csv, minutes.csv
    python3 who_counts.py FOLDER/whales.csv FOLDER/minutes.csv beside.csv FOLDER/all.csv
    python3 second_look.py join FOLDER/all.csv second_hours.csv counted_strongest.csv FOLDER/first.csv
    python3 verdict.py counted_strongest.csv sonar.csv > verdict_strongest.txt

    python3 strongest.py outside counted.csv courses.csv > outside.txt      the 17 whales
"""
import csv, pathlib, sys
import numpy as np
import islands
import two_numbers as t


def write(f, R):
    with open(f, "w", newline="") as g: o = csv.DictWriter(g, list(R[0])); o.writeheader(); [o.writerow({k: f"{v:.4g}" if isinstance(v, float) else v for k, v in r.items()}) for r in R]


def outside(counted, courses):
    """Whales whose echo is twice as strong in the .7 ms before the window or the 1.8 ms after it as anywhere in the window (mean of .25 ms)."""
    W = {(r["recording"], r["whale"]): r for r in csv.DictReader(open(counted)) if not r["no"]}; g = csv.reader(open(courses)); x = np.array([float(v) for v in next(g)[2:]]); i = (x >= t.BEFORE - 1e-9) & (x <= t.END + 1e-9); o = []
    for r in g:
        if w := W.get((r[0], r[1])):
            y = np.convolve([float(v) for v in r[2:]], np.ones(5) / 5, "same"); a, b = y[i].max(), y[~i].max()
            if b > 2 * a and b > 1e-3: o.append((w, x[~i][y[~i].argmax()], a, b))
    print(f"{len(o)} of {len(W)} whales that count have their strongest return outside the window: {sum(q[1] < 0 for q in o)} before it, {sum(q[1] > 0 for q in o)} after it\n\nplace        hydrophone  recording                       whale  what comes back  strongest return, ms after the first one  how many times as strong")
    for w, ms, a, b in o: print(f"{w['place']:12s} {w['hydrophone']:10s}  {w['recording'][2:]:30s}  {w['whale']:>5s}  {float(w['all_db']):15.1f}  {ms:39.2f}  {b / max(a, 1e-9):23.1f}")


if __name__ == "__main__":
    if sys.argv[1] == "outside": outside(*sys.argv[2:]); sys.exit()
    t.first = lambda *a: 0.; U = np.array([[float(r["delay_ms"]), float(r["energy_per_ms"])] for r in csv.DictReader(open(islands.HERE / "leftover.csv"))]).T; W = t.ways(sys.argv[2:]); out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    write(out / "whales.csv", [r[0] for r in (t.numbers(w, U) for w in W) if r]); write(out / "minutes.csv", [m for w in W for m in t.by_minute(w, U)])
