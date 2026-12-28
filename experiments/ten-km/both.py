"""One whale at two recorders 10 km apart, told by the pattern of its clicks. No pace is compared here.

    python3 both.py clocks  ROCK SHRU... OUT.csv   how far do the clocks differ? Every train of S6 on all clicks of the canyon, delays up to 130 s
    python3 both.py couples ROCK SHRU... OUT.csv   every train with every whale followed at the canyon at that moment: one whale or two?

ROCK: folder of ../deep-gulf/scan.py for one deployment. SHRU: folders of ../gulf-pace/scan.py. Both hold click times made from the sound."""
import csv
import glob
import gzip
import os
import pickle
import re
import sys
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gulf-pace"))
from tracks import HALF, sine                                      # noqa: E402

WIDE, NARROW, BIN = 130.0, 9.0, 0.006                              # s: search for the clocks, 10 km of sound and 2 s more, one bin
RATE = np.arange(-20, 21) * 1e-4                                   # change of the delay, 3 m/s of closing speed is 0.002
TRUE = 9765.625 / 9766                                             # the files give the sampling rate as a whole number
START, SLOPE, OFFSET = 1527000000, -0.64, 45.0                     # canyon minus S6, from "clocks": 45 s on 22 May 2018, 0.64 s a day less
ONE = 0.12                                                         # share of the clicks met beyond the best of ten jittered copies


def stamp(s):
    return datetime.strptime(s, "%Y%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp()


def begin(path):
    b = os.path.basename(path)[5:-4]
    return stamp(b[:4] + b[5:9] + "_" + b[10:])


@njit(cache=True)
def best(c, t, lo, hi, rates, width):
    """most clicks of the train c that have one of t at a delay between lo and hi, the same but for an even drift: number, delay, drift"""
    n = int((hi - lo) / width) + 3
    top, at, ar, m, q = 0, 0.0, 0.0, c.mean(), np.zeros(n, np.int32)
    for r in rates:
        for half in (0.0, 0.5):
            q[:] = 0
            for i in range(len(c)):
                s = c[i] + r * (c[i] - m) + lo
                j, last = np.searchsorted(t, s), -1
                while j < len(t) and t[j] <= s + hi - lo:
                    k = int((t[j] - s) / width + half)
                    j += 1
                    if k != last:
                        q[k] += 1
                        last = k
            k = q.argmax()
            if q[k] > top:
                top, at, ar = q[k], lo + (k - half + 0.5) * width, r
    return top, at, ar


def trains(path):
    for x in pickle.load(open(path, "rb")):                        # our own files only
        if x.get("trains") and len(x.get("t", [])):
            name = re.search(r"\d{8}_\d{6}Z", x["file"])[0]
            t = np.asarray(x["t"], float)
            for c in x["chains"]:
                c = np.sort(t[np.asarray(c)])
                if len(c) >= 15:
                    yield name, stamp(name[:15]), c


def setup(shru):
    global FILES, T0, KEPT
    FILES = sorted((begin(f), f) for d in shru for f in glob.glob(d + "/SHRU*.npz"))
    T0, KEPT = np.array([f[0] for f in FILES]), {}


def clicks(a, b):
    out = [np.zeros(0)]
    for k in range(max(0, np.searchsorted(T0, a) - 2), min(len(FILES), np.searchsorted(T0, b) + 1)):
        if k not in KEPT:
            if len(KEPT) > 4:
                KEPT.clear()
            KEPT[k] = np.unique(np.round(np.load(FILES[k][1])["t"], 4)) / TRUE + FILES[k][0]
        out.append(KEPT[k][(KEPT[k] >= a) & (KEPT[k] <= b)])
    return np.sort(np.concatenate(out))


def clock(path):
    out = []
    for name, a, c in trains(path):
        t = clicks(a + c[0] - 1200, a + c[-1] + 1200) - a
        if ((t > c[0] - WIDE) & (t < c[-1] + WIDE)).sum() < 10:
            continue
        n, at, _ = best(c, t, -WIDE, WIDE, RATE, BIN)
        no = max(best(c, t, s - WIDE, s + WIDE, RATE, BIN)[0] for s in (-1000, -700, -400, 400, 700, 1000))
        out.append((name, len(c), n, no, at, (a - START) / 86400))
    return out


def whales():
    """whales of the canyon table with the file that holds their clicks"""
    where = {os.path.basename(f)[5:-4]: f for _, f in FILES}
    out = []
    for site in ("canyon2018", "rest2018"):
        d = HERE.parent / "gulf-pace"
        m = {}
        for r in csv.DictReader(gzip.open(d / f"minutes-{site}.csv.gz", "rt")):
            m.setdefault(int(r["whale"]), []).append((float(r["time"]), float(r["sine"])))
        out += [(np.array(m[int(r["whale"])]), where[r["file"]], site, int(r["whale"])) for r in csv.DictReader(open(d / f"whales-{site}.csv"))]
    return out


def beam(w):
    m, f, _, _ = w
    if f not in KEPT:
        if len(KEPT) > 3:
            KEPT.clear()
        z = np.load(f)
        d = z["d"]
        q = d[:, 11] > d[:, 13]
        KEPT[f] = begin(f), z["t"][q], sine(d[q])
    a, t, x = KEPT[f]
    g = (t + a >= m[0, 0] - 30) & (t + a <= m[-1, 0] + 30) & (abs(x - np.interp(t + a, m[:, 0], m[:, 1])) < HALF)
    return a + t[g] / TRUE


def couple(path):
    out, rng = [], np.random.default_rng(1)
    lo, hi = np.array([w[0][0, 0] - 30 for w in WHALES]), np.array([w[0][-1, 0] + 30 for w in WHALES])
    for name, a, c in trains(path):
        lag = SLOPE * (a - START) / 86400 + OFFSET
        for i in np.flatnonzero((lo < a + lag + c[0] + 10) & (hi > a + lag + c[-1] - 10)):
            t = beam(WHALES[i]) - a
            w = t[(t > c[0] + lag - NARROW - 2) & (t < c[-1] + lag + NARROW + 2)]
            there = int(((t > c[0] + lag) & (t < c[-1] + lag)).sum())
            if there < 8:
                continue
            n, at, _ = best(c, w, lag - NARROW, lag + NARROW, RATE, BIN)
            no = max(best(c, np.sort(w + rng.uniform(-0.3, 0.3, len(w))), lag - NARROW, lag + NARROW, RATE, BIN)[0] for _ in range(10))
            out.append((name, f"{c[0]:.1f}", len(c), WHALES[i][2], WHALES[i][3], there, n, no, f"{at - lag:.2f}", int((n - no) / min(len(c), there) > ONE)))
    return out


if __name__ == "__main__":
    what, rock, *rest = sys.argv[1:]
    P = sorted(glob.glob(rock + "/*.pkl"))
    if what == "clocks":
        setup(rest[:-1])
        with Pool(4) as pool:
            R = [r for q in pool.imap(clock, P) for r in q]
        every, R = len(R), [r for r in R if r[2] >= 1.35 * r[3] and r[2] >= r[3] + 5]
        g = np.array([(r[5], r[4]) for r in R])
        fits = []
        for a in np.arange(-1.5, 0.5, 0.01):
            for b in np.arange(0, 120, 1.0):
                e = abs(g[:, 1] - a * g[:, 0] - b)
                fits.append((int((e < 8).sum()), -e[e < 8].mean() if (e < 8).any() else -9, a, b))
        n, _, a, b = max(fits)                                    # most trains within 8 s, among these the closest line
        near = abs(g[:, 1] - a * g[:, 0] - b) < 8
        print(f"{every} trains, {len(g)} with a clear pattern at the canyon. Best line {b:.0f} s {a:+.2f} s a day from 22 May 2018")
        print(f"within 8 s of the line {near.sum()}, by chance {(~near).sum() * 16 / 244:.1f}")
        with open(rest[-1], "w", newline="") as f:
            f = csv.writer(f, lineterminator="\n")
            f.writerow(["file", "clicks", "met", "elsewhere", "delay", "day", "near"])
            f.writerows((r[0], r[1], r[2], r[3], f"{r[4]:.2f}", f"{r[5]:.3f}", int(k)) for r, k in zip(R, near))
    else:
        setup(rest[:-1])
        WHALES = whales()
        with Pool(4) as pool:
            R = [r for q in pool.imap(couple, P) for r in q]
        with open(rest[-1], "w", newline="") as f:
            f = csv.writer(f, lineterminator="\n")
            f.writerow(["file", "start", "clicks", "table", "whale", "there", "met", "jittered", "delay", "one"])
            f.writerows(R)
        print(f"{len(R)} couples of {len({r[:2] for r in R})} trains and {len({r[3:5] for r in R})} whales, {sum(r[-1] for r in R)} are one whale, in {len({r[:2] for r in R if r[-1]})} trains")
