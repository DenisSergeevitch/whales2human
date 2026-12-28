#!/usr/bin/env python3
"""A second program for the test, as simple as can be: every moment by itself, by trying all places. No lines of echoes, no way, nothing from ears.py. Written after the count.

    python3 simple.py > simple.txt            needs arrivals_test.csv, published.csv and numbers.csv of this folder alone

A moment is 30 s long. For every place (50 m apart, 400 to 1,100 m deep in steps of 50 m) we ask of each peak at G: does something also come at H, at I, and by way of the surface at G, H and I, at the time that this place asks for?
A peak of which three of these five ears know something gets 1 point, four 2 points, five 3 points. The place with the most points wins and is then searched again more finely around itself, twice. Every peak counts, also those that are echoes themselves.
At the end once more as our first version had it: every ear that knows something gives a point by itself. Then mixtures of clicks and echoes win.
"""
import csv, pathlib
import numpy as np
from numba import njit

HERE = pathlib.Path(__file__).resolve().parent
EARS = dict(G=(10658.04, 14953.63, 1530.55), H=(12788.99, 11897.12, 1556.14), I=(14318.86, 16189.18, 1553.58))      # m east, north, deep
STRAIGHT, OVER = 1495., 1514.                               # m/s
STEPS = ((50., 50., .025, 60), (12.5, 12.5, .010, 8), (5., 10., .006, 6))      # m on the map, m of depth, s that a peak may be off, steps to each side
TICK = .001                                                 # s
SURE = 10                                                   # points
LATE, CUTS = 2.3395, ((1396.345, .615), (1399.2, .385))     # s: the clock of H, and where in its files how much sound is lost


@njit(cache=True)
def search(peaks, near, X, late, over, centre, step, deep, steps, least):
    """The place with the most points, of equals the middle one. near[m, k]: 1 if microphone m has a peak near the tick k."""
    best = np.array([-1., 0., 0., 0.]); n = 0
    for i in range(-steps, steps + 1):
        for j in range(-steps, steps + 1):
            x, y = centre[0] + i * step, centre[1] + j * step
            for z in deep:
                s = 0.; d = np.empty(6)
                for m in range(3):
                    h = (x - X[m, 0]) ** 2 + (y - X[m, 1]) ** 2; d[m] = np.sqrt(h + (z - X[m, 2]) ** 2) / STRAIGHT + late[m]; d[m + 3] = np.sqrt(h + (z + X[m, 2]) ** 2) / over + late[m]
                for p in peaks:
                    c = 0
                    for e in range(1, 6):
                        k = int((p + d[e] - d[0]) / TICK)
                        if 0 <= k < near.shape[1]: c += near[e % 3, k]
                    s += max(0, c - least + 1)
                if s > best[0]: best[:] = s, x, y, z; n = 1
                elif s == best[0]: best[1] += x; best[2] += y; best[3] += z; n += 1
    best[1:] /= n; return best


def place(T, X, late, over, a, b, least=3):
    g = T[0][(T[0] >= a) & (T[0] < b)]; start = a - 8; T = [t[(t >= start) & (t < b + 8)] - start for t in T]; centre, deep, score = np.array([11500., 15500.]), np.arange(400., 1101., 50.), 0.
    for step, down, off, steps in STEPS:
        near = np.zeros((3, int((b - a + 16) / TICK)), np.uint8)
        for m in range(3):
            for t in T[m]: near[m, max(0, int((t - off) / TICK)):int((t + off) / TICK) + 1] = 1
        s, x, y, z = search(g - start, near, X, late, over, centre, step, deep, steps, least); centre, deep, score = np.array([x, y]), z + down * np.arange(-6, 7), s
    return x, y, z, score


if __name__ == "__main__":
    read = lambda name: list(csv.DictReader(open(HERE / name))); A = read("arrivals_test.csv"); T = [np.array([float(r["s"]) for r in A if r["microphone"] == m]) for m in EARS]; X = np.array(list(EARS.values())); P = {int(r["s"]): r for r in read("published.csv")}; N = {r["what"]: float(r["value"]) for r in read("numbers.csv")}; late = np.array([N[m] / 1e3 for m in EARS])
    def way(name, T, late, over, show, least=3):
        print(f"\n{name}" + ("\n  s | east | north | depth | points | m from the published way" if show else "")); off, points = [], []
        for t in range(615, 1476, 20):
            x, y, z, s = place(T, X, late, over, t - 15., t + 15., least); k = next(k for k in ("white", "nosal") if P[t][k + "_east"] and P[t][k + "_north"]); off.append(np.hypot(x - float(P[t][k + "_east"]), y - float(P[t][k + "_north"]))); points.append(s)
            if show: print(f"  {t} | {x:.0f} | {y:.0f} | {z:.0f} | {s:.0f} | {off[-1]:.0f}")
        off, points = np.array(off), np.array(points); sure = points >= SURE; print(f"  all {len(off)} moments: {np.median(off):.0f} m in the middle, {np.sum(off <= 100)} within 100 m, {np.sum(off > 200)} more than 200 m off\n  the {sure.sum()} with {SURE} points or more: {np.median(off[sure]):.0f} m in the middle, {np.sum(off[sure] <= 100)} within 100 m, {np.sum(off[sure] > 200)} more than 200 m off")
    R = list(T); way("Numbers as given, sound as recorded", T, np.zeros(3), OVER, True); T[1] = T[1] + sum(np.where(T[1] + LATE > a, b, 0.) for a, b in CUTS); way("The second put back that H lost (after.py cuts)", T, np.zeros(3), OVER, True); way("The same with the mended numbers", T, late, N["over"], False); way("As a warning: numbers as given, sound as recorded, but every ear that knows something gives a point by itself", R, np.zeros(3), OVER, False, 1)
