#!/usr/bin/env python3
"""Share of Dominica-like dives whose echo falls into the window and moves fast enough to be read as "down": column dives_seen.

    python3 seen.py        checks the column of deployments.csv
"""
import csv, pathlib
import numpy as np
import whale as w
from direction import steep


def seen(depth):
    """Callers 18 to 285 m deep that sink at .4 to 1.55 m/s, evenly over depth, speed and the area within 4 km."""
    H = depth - 10; z, v, a = np.meshgrid(np.linspace(18, 285, 200), np.linspace(.4, 1.55, 60), np.linspace(0, 1, 201)[1:] - .0025, indexing="ij"); x = 4000 * np.sqrt(a)
    up, straight = np.hypot(x, H + z), np.hypot(x, H - z); delay = (up - straight) / 1.5; pace = v * ((H + z) / up + (H - z) / straight) / 1.5
    return ((delay >= w.FIRST) & (delay <= w.window(H)) & (pace >= steep(depth))).mean()


if __name__ == "__main__":
    for r in csv.DictReader(open(pathlib.Path(__file__).with_name("deployments.csv"))): print(r["deployment"], r["place"], r["depth_m"], r["dives_seen"], f"{seen(float(r['depth_m'])):.2f}")
