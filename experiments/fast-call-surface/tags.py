"""The published numbers again, from the raw tables, and how often calls start quickly at each depth.
Usage: tags.py S19A.csv dialogues.csv DEPTH_DIR [MORE_DEPTH_DIRS]"""
import collections
import csv
import glob
import pathlib
import re
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import FAST, check, quick_five, quick_opening

HERE = pathlib.Path(__file__).resolve().parent
OFF = {r["tag"].replace("_", "").replace("sw14", "sw").replace("sw15", "sw").replace("sw16", "sw"): float(r["off_whale_s"])
       for r in csv.DictReader(open(HERE.parent / "behaviour-labels/deployments.csv")) if r["off_whale_s"]}
MAT = {"sw" + re.search(r"_(\d+[a-c])", f)[1]: f for d in sys.argv[3:] for f in glob.glob(d + "/sw*prh*.mat")}


def sensor(tag, _seen={}):
    if tag not in _seen:
        m = loadmat(check(MAT[tag]), variable_names=["p", "pitch", "fs"])
        fs, p = float(m["fs"].squeeze()), np.nan_to_num(m["p"].ravel()).astype(float)
        p[0] = p[1]
        w = max(1, round(.5 * fs))
        pad = np.r_[np.full(w - 1, p[0]), p]
        _seen[tag] = fs, np.median(np.lib.stride_tricks.sliding_window_view(pad, w), 1), p, np.nan_to_num(m["pitch"].ravel())
    return _seen[tag]


def doubles(calls, ms, need, near):
    """calls of two tags of one day that are one call credited to both wearers"""
    out = set()
    for a in calls:
        for b in calls:
            if a < b and a[:-1] == b[:-1]:
                m = [(i, j, y[0] - x[0]) for i, x in enumerate(calls[a]) for j, y in enumerate(calls[b])
                     if len(x[1]) == len(y[1]) and max(abs(p - q) for p, q in zip(x[1][:4], y[1][:4])) < ms]
                if len(m) >= need:
                    best = max((d for *_, d in m), key=lambda d: sum(abs(d - e[2]) < near for e in m))
                    out |= {k for i, j, d in m if abs(d - best) < near for k in ((a, i), (b, j))}
    return out


def visits(z, fs):
    """starts of 5 s of samples at 10 m or shallower"""
    s, need = z <= 10, int(round(5 * fs))
    e = np.flatnonzero(np.diff(np.r_[0, s.astype(int), 0]))
    return np.array([a for a, b in zip(e[::2], e[1::2]) if b - a >= need])


def w02():
    rows = collections.defaultdict(list)
    for r in csv.DictReader(open(check(sys.argv[2]))):
        n = int(r["nClicks"])
        rows[r["REC"][:6]].append((float(r["TsTo"]), [float(r[f"ICI{k}"] or 0) for k in range(1, 29)][:n - 1], r["Whale"] == "1"))
    own = {t: [c for c in v if c[2] and len(c[1]) >= 4] for t, v in rows.items()}
    twice = doubles(own, .003, 5, 2)
    table, tags = collections.Counter(), {r["tag"] for r in csv.DictReader(open(HERE.parent / "dive-events.csv"))}
    for t in sorted(tags):
        fs, z, *_ = sensor(t)
        V = visits(z, fs)
        marks = np.sort(np.concatenate([c[0] + np.r_[0, np.cumsum(c[1])] for c in rows[t]]))
        end, done = OFF.get(t, len(z) / fs) - 30, set()
        for i, (s, g, _) in enumerate(sorted(own[t], key=lambda c: c[0])):
            five = s + sum(g[:4])
            k = own[t].index((s, g, True))
            near = np.concatenate([marks[np.searchsorted(marks, m - .001):np.searchsorted(marks, m + .001)] for m in s + np.r_[0, np.cumsum(g)]])
            if (t, k) in twice or len(near) > len(g) + 1 or five + 1205 > end or z[int(five * fs)] <= 10:
                continue
            trip = np.searchsorted(V, int(five * fs))
            if trip in done:
                continue
            done.add(trip)
            back = trip < len(V) and V[trip] / fs - five <= 1200
            table["quick" if sum(g[:4]) < FAST else "slower", "back" if back else "away"] += 1
    print("W02 rebuilt on", len(tags), "tags:", ", ".join(f"{a} {table[a, 'away']} away {table[a, 'back']} back" for a in ("quick", "slower")), "(published 19 and 1, 2 and 23)")


def every_depth():
    calls = collections.defaultdict(list)
    for r in csv.DictReader(open(check(sys.argv[1]))):
        t, s, n = r["Tag"], float(r["TsTo"]), int(float(r["nClicks"]))
        if r["Focal"] == "1.0" and s <= OFF.get(t, 1e9):
            calls[t].append((s, [float(r[f"ICI{k}"] or 0) for k in range(1, 40)][:n - 1], r["guy_coda_type"], r["Name"]))
    twice, R = doubles(calls, .003, 3, 3), []
    for t, v in calls.items():
        if t not in MAT:
            print("no depth for", t, len(v), "calls")
            continue
        fs, z, p, q = sensor(t)
        V = visits(z, fs)
        for i, (s, g, k, who) in enumerate(v):
            j, w = int(s * fs), int(10 * fs)
            if (t, i) in twice or j < w or j + w >= len(p):
                continue
            speed, tilt = (p[j + w] - p[j - w]) / 20, np.degrees(np.median(q[j - w:j + w]))
            way = "down" if tilt < -45 and speed > .5 else "up" if tilt > 45 and speed < -.5 else "other"
            # does a stay of 20 min below 10 m begin within 5 min of the call?
            a = int((s + sum(g)) * fs)
            deep = z[a:a + int(1505 * fs)] > 10
            e = np.flatnonzero(np.diff(np.r_[0, deep.astype(int), 0]))
            soon = any(b - c >= 1200 * fs and c <= 300 * fs for c, b in zip(e[::2], e[1::2])) if len(deep) == int(1505 * fs) else None
            R.append(dict(tag=t, who=who, kind=k, gaps=g, depth=z[j], way=way, soon=soon))
    r5 = [r for r in R if r["kind"] == "5R1"]
    print(f"{len(R)} wearer calls; 5R1: {len(r5)}, way down {np.mean([r['way'] == 'down' for r in r5]):.0%} (published 196, 98%); {sum(quick_five(r['gaps']) for r in r5)} are quick even fives by our rule")
    R = [r for r in R if len(r["gaps"]) >= 4]
    print("calls of five clicks or more: calls, quick openings, quick even fives")
    for name, f in (("going down", lambda r: r["way"] == "down"), ("not going down", lambda r: r["way"] != "down"),
                    ("   of these below 10 m", lambda r: r["way"] != "down" and r["depth"] > 10), ("   of these at 10 m or shallower", lambda r: r["way"] != "down" and r["depth"] <= 10)):
        v = [r for r in R if f(r)]
        a, b = sum(quick_opening(r["gaps"]) for r in v), sum(quick_five(r["gaps"]) for r in v)
        print(f"  {name}: {len(v)}, {a} ({a / len(v):.1%}), {b} ({b / len(v):.1%})")
    for name, test in (("quick opening", quick_opening), ("quick even five", quick_five)):
        v = [r["way"] == "down" for r in R if test(r["gaps"])]
        print(f"  a listener without the depth: the way down after {sum(v)} of {len(v)} calls with a {name} ({np.mean(v):.0%})")
    print("not going down, 10 m or shallower, record goes on 25 min: does a stay of 20 min below 10 m begin within 5 min?")
    top = [r for r in R if r["way"] != "down" and r["depth"] <= 10 and r["soon"] is not None]
    for t in ["all"] + sorted({r["tag"] for r in top}):
        a, b = ([r["soon"] for r in top if t in ("all", r["tag"]) and quick_opening(r["gaps"]) == q] for q in (True, False))
        if a:
            print(f"  {t}: after a quick opening {sum(a)} of {len(a)}, after a slower one {sum(b)} of {len(b)}")
    return R


if __name__ == "__main__":
    w02()
    every_depth()
