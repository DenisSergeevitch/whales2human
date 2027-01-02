#!/usr/bin/env python3
"""The same question by a second program that shares no line with smear.py or compare.py and measures the tail in another way.

    KEEP=levels python3 second.py waves.csv pieces.csv weather.csv > second.txt

No curve is fitted here. All echoes of an encounter are laid over each other with their beginnings together, and the tail is
the mean delay of the energy that comes within 20 ms of the beginning. Only the places of the pieces are taken from pieces.csv.
"""
import collections
import csv
import glob
import math
import os
import random
import sys

import numpy

RATE = 197368 / 48.0            # levels in a second
BEFORE, AFTER = 58, 132         # levels around an echo
END = int(0.020 * RATE)


def beginning(course):
    """Going back from the highest point of the smoothed course, the first place below half of it."""
    smooth = numpy.convolve(course, [0.25, 0.5, 0.25], "same")
    top = 20 + int(smooth[20:110].argmax())
    i = top
    while i > 1 and smooth[i] > smooth[top] / 2:
        i -= 1
    return i, smooth[top]


def tail(folder, stem, wanted):
    found = [f for f in glob.glob(os.path.join(folder, stem + "_*_4080.npz"))]
    seconds = {f: float(os.path.basename(f).split("_")[-2]) for f in found}
    file = min(found, key=lambda f: abs(seconds[f] - wanted["clock"]))
    if abs(seconds[file] - wanted["clock"]) > 1.5:
        return None
    data = numpy.load(file)
    energy, when, strong = numpy.power(10.0, data["L"] / 40.0), data["t"], data["s"]
    total, count = numpy.zeros(END), 0
    for middle, delay, way in wanted["pieces"]:
        inside = when[(when > middle - 30) & (when < middle + 30) & (strong > 22)]
        rows = []
        for second in inside:
            here = int(round(second * RATE))
            there = int(round((second + (delay + way * (second - middle)) / 1000.0) * RATE))
            if here < 3 or there < BEFORE or there + AFTER > len(energy):
                continue
            click = energy[here - 2:here + 3].max()
            rows.append(numpy.clip(energy[there - BEFORE:there + AFTER] / click, None, 0.2))
        if len(rows) < 12:
            continue
        course = numpy.mean(rows, 0)
        course = course - numpy.mean(numpy.concatenate([course[:16], course[-20:]]))
        start, height = beginning(course)
        if height <= 0 or start + END > len(course):
            continue
        total += course[start:start + END] / height
        count += 1
    if count < 8 or total.sum() <= 0:
        return None
    return float((total * numpy.arange(END)).sum() / total.sum() / RATE * 1000.0)


def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2.0
        i = j + 1
    return out


def together(first, second, recorder):
    """Ranks less the mean of the recorder, and how well they go together."""
    a, b = ranks(first), ranks(second)
    for values in (a, b):
        sums = collections.defaultdict(list)
        for v, r in zip(values, recorder):
            sums[r].append(v)
        for i, r in enumerate(recorder):
            values[i] -= sum(sums[r]) / len(sums[r])
    return sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))


def main():
    folder = os.environ["KEEP"]
    encounters = list(csv.DictReader(open(sys.argv[1])))
    pieces = collections.defaultdict(list)
    for row in csv.DictReader(open(sys.argv[2])):
        pieces[int(row["encounter"])].append((float(row["middle"]), float(row["delay"]), float(row["way"])))
    weather = {row["call"]: row for row in csv.DictReader(open(sys.argv[3]))}
    days = collections.OrderedDict()
    last = {}
    for number, row in enumerate(encounters):
        moment = numpy.datetime64(row["time"]).astype("datetime64[s]").astype(int)
        name = row["deployment"]
        length = tail(folder, name, dict(clock=float(moment), pieces=pieces[number]))
        if length is None:
            continue
        if name not in last or moment - last[name][0] >= 86400:
            last[name] = [moment, (name, int(moment))]
            days[last[name][1]] = []
        last[name][0] = moment
        days[last[name][1]].append((length, float(row["value"]), float(weather[row["call"]]["wind"]), float(weather[row["call"]]["height"])))
    several = collections.Counter(name for name, _ in days)
    kept = [(name, [sum(x[i] for x in v) / len(v) for i in range(4)]) for (name, _), v in days.items() if several[name] > 1]
    recorder = [name for name, _ in kept]
    column = [[v[i] for _, v in kept] for i in range(4)]
    print(f"{sum(map(len, days.values()))} encounters, {len(kept)} days on {len(set(recorder))} recorders")
    print(f"mean delay of the energy after the beginning of the echo: middle {numpy.median(column[0]):.1f} ms, from {min(column[0]):.1f} to {max(column[0]):.1f}")
    print(f"goes together with the value of smear.py: {together(column[0], column[1], recorder):+.2f}")
    random.seed(3)
    for name, other in (("wind", column[2]), ("height of the waves", column[3])):
        seen = together(column[0], other, recorder)
        more = 0
        for _ in range(10000):
            mixed = list(other)
            for r in set(recorder):
                where = [i for i, q in enumerate(recorder) if q == r]
                values = [other[i] for i in where]
                random.shuffle(values)
                for i, v in zip(where, values):
                    mixed[i] = v
            more += together(column[0], mixed, recorder) >= seen
        print(f"tail and {name}: {seen:+.2f}, p = {(more + 1) / 10001:.2g}")


main()
