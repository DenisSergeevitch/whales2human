"""T-210 independent check from S01/S06/S19A, without importing the scorer.

Rebuild using the reported clock offsets and check an entire --details
stream. Input hashes, clock calibration and pulse diagnostics are separate
in recipient_sex.py. No outcome or prediction from that code is reused.
"""
import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean, median

from scipy.io import loadmat


def tables(root, tags):
    def csv_rows(path):
        with (root / path).open(encoding="utf-8-sig", newline="") as f:
            yield from enumerate(csv.DictReader(f), 2)

    def prefix(r):
        return (F(r["TsTo"]), F(r["ICI1"]), F(r["ICI2"]))

    labels = defaultdict(list)
    for _, r in csv_rows("Assayag/roles.csv"):
        if r["Tag"][2:] in tags and int(r["nClicks"]) >= 3:
            labels[r["Tag"][2:], prefix(r)].append(float(r["Focal"]))
    streams = defaultdict(dict)
    for line, r in csv_rows("S01/sperm-whale-dialogues.csv"):
        tag = r["REC"][2:6]
        if tag in tags:
            times = [F(r["TsTo"])]
            for i in range(1, int(r["nClicks"])):
                times.append(times[-1] + F(r[f"ICI{i}"]))
            streams[tag][line] = times, r["Whale"] == "1"
    return streams, labels


def accepted(tags, offset, streams, labels):
    def build(tag):
        found = {}
        for n, (times, focal) in streams[tag].items():
            if len(times) < 3:
                continue
            t, s, u = times[:3]
            if min(s-t, u-s) >= F("0.015") and u-t <= F("1.2"):
                found[n] = (t, s-t, u-s)
        return found

    def reliable(tag, n, sig):
        times, focal = streams[tag][n]
        if labels[tag, sig] != [focal]:
            return False
        limit = times[0]+F("1.5")
        for k, (other, _) in streams[tag].items():
            if k == n or other[0] > limit or other[-1] < times[0]-1:
                continue
            if any(abs(c-d) <= F(".002") for c in times[:3] for d in other if d <= limit):
                return False
            if len(other) >= 3 and other[2] <= limit and abs(other[0]-times[0]) <= 1:
                if all(abs(other[i]-other[i-1]-sig[i]) <= F(".002") for i in (1, 2)):
                    return False
        return True

    x, y = tags
    left, right = build(x), build(y)
    pairs = [(i, j) for i, v in left.items() for j, w in right.items()
             if abs(v[0]-w[0]-offset) < F(".5")
             and max(abs(v[k]-w[k]) for k in (1, 2)) <= F(".001")]
    degree = Counter(n for pair in pairs for n in pair)
    prev = (-6, -6)
    for i, j in sorted(pairs, key=lambda ij: left[ij[0]][0]):
        u, v = left[i], right[j]
        a, b = streams[x][i][1], streams[y][j][1]
        if a == b or (not a and y == "078c") or degree[i]+degree[j] != 2:
            continue
        if not reliable(x, i, u) or not reliable(y, j, v):
            continue
        if min(u[0]-prev[0], v[0]-prev[1]) >= 6:
            prev = (u[0], v[0])
            yield (i, j, x, y) if a else (j, i, y, x)


def sensors(root, tag):
    year = 14 if tag.startswith("119") else 15
    f = root / "S06" / f"sw{year}_{tag}prh10.mat"
    raw = loadmat(f, variable_names=["p", "pitch"], squeeze_me=True)
    stop = {"119a": 33440, "119b": 31590, "078a": 35570, "090b": 32455}.get(tag)
    length = 10*stop if stop else len(raw["p"])
    return raw["p"][:length], raw["pitch"][:length]


def score(pair, streams, traces):
    i, j, a, b = pair
    on = {t: streams[t][n][0][0] for t, n in [(a, i), (b, j)]}
    for tag, stamp in on.items():
        if not 200 <= stamp < len(traces[tag][0])/10-8:
            raise ValueError("Unexpected coverage exclusion")
    span = float(streams[b][j][0][2]-on[b])
    on[b] += 2

    def depth(t, lag):
        k = int((on[t]-lag)*10)
        return max(0., float(median(traces[t][0][k-9:k+1])))

    def change(t, lag):
        return depth(t, lag)-depth(t, lag+5)

    def features(lag):
        row = []
        for t in (a, b):
            when = on[t]-lag
            k = int(10*when)
            pitch = math.degrees(median(traces[t][1][k-9:k+1]))
            starts = sum(when-10 <= times[0] < when for times, _ in streams[t].values())
            row.extend([depth(t, lag)/5, change(t, lag)/1.5, change(t, lag+5)/1.5,
                        pitch/10, starts/3])
        return row + [abs(depth(a, lag)-depth(b, lag))/2]

    current = features(0)
    def distance(lag):
        return math.fsum(abs(u-v) for u, v in zip(current, features(lag)))

    near = sorted(range(10, 181, 5), key=distance)[:5]
    hold = depth(b, 0)
    h = max(0., hold+median(change(b, lag-5) for lag in near))
    donor = max(0., hold+change(a, 0))
    linear = max(0., hold+change(b, 0))
    actual = depth(b, -5)
    w = 1/(2+8*span)
    shifted = (1-w)*h+w*donor
    female = b != "078c"
    pred = shifted if female else h
    alt = shifted if linear > 0 else h
    if pred != alt:
        raise ValueError(f"Sex and surface rules disagree at {i}/{j}")
    numbers = [span, actual, h, pred, shifted, h if female else shifted,
               (3*h+donor)/4 if female else h, linear,
               (1-w)*linear+w*donor if female else linear, hold, donor,
               abs(actual-h)-abs(actual-pred)]
    return numbers, abs(actual-pred)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--spent", action="store_true")
    args = parser.parse_args()
    pairs = [("091a", "091b", 2000)] if args.spent else [
        ("119a", "119b", 1870), ("078a", "078c", 2467), ("090a", "090b", 1450)]
    tags = [t for x, y, _ in pairs for t in (x, y)]
    streams, labels = tables(args.root, tags)
    traces = {t: sensors(args.root, t) for t in tags}
    given = [s.split() for s in sys.stdin if s.startswith("case ")]
    expected = [p for x, y, offset in pairs for p in accepted((x, y), offset, streams, labels)]
    if not expected or [list(map(str, p)) for p in expected] != [r[1:5] for r in given]:
        raise ValueError("Missing, extra or different pairs")
    errors = defaultdict(list)
    for pair, line in zip(expected, given):
        numbers, error = score(pair, streams, traces)
        if not all(abs(v-float(s)) <= 5.01e-10 for v, s in zip(numbers, line[7:], strict=True)):
            raise ValueError(f"Forecast mismatch at {pair}")
        errors[pair[2][:3]].append(error)
    mae = mean(mean(day) for day in errors.values())
    print(f"{len(expected)} pairs and forecasts verified, identical surface rule, MAE {mae:.8f} m")


if __name__ == "__main__":
    main()
