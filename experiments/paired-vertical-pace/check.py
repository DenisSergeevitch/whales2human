"""Independently recompute coverage and decisive signed-pressure comparisons."""
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import file_digest
from itertools import combinations, groupby
from math import isfinite
from statistics import median
import csv
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np


IDS = ("4400837", "4405841", "4405843", "4405963")
FILE_HASH = "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"
LOWER = "2007-03-27 21:50:00"
UPPER = "2007-03-30 00:00:00"
OFFSETS = tuple(range(-120, 121, 30))
EPOCH = datetime(1970, 1, 1)


def pressure(path):
    readings = {animal: {} for animal in IDS}
    counts = {animal: Counter() for animal in IDS}
    with path.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != FILE_HASH:
            raise ValueError("Unexpected accessory archive digest")
    with zipfile.ZipFile(path) as archive:
        filename, = [p for p in archive.namelist()
                     if p.endswith("-accessory.csv") and not p.startswith("__MACOSX/")]
        with io.TextIOWrapper(archive.open(filename), encoding="utf-8-sig", newline="") as source:
            rows = csv.reader(source)
            header = next(rows)
            date_col = header.index("timestamp")
            tag_col = header.index("individual-local-identifier")
            pressure_col = header.index("bar:barometric-depth")
            for row in rows:
                date, animal = row[date_col], row[tag_col]
                if not (LOWER <= date < UPPER and animal in counts):
                    continue
                delta = datetime.fromisoformat(date) - EPOCH
                millis = delta.days * 86400000 + delta.seconds * 1000 + delta.microseconds // 1000
                counts[animal][millis] += 1
                try:
                    z = -float(row[pressure_col])
                except ValueError:
                    continue
                if isfinite(z):
                    readings[animal][millis] = z
    return {animal: {k: v for k, v in data.items() if counts[animal][k] == 1}
            for animal, data in readings.items()}


def bottoms(readings):
    by_animal = {}
    for animal, data in readings.items():
        spans = []
        raw_depths = {}
        for _, session in groupby(enumerate(sorted(data)), key=lambda p: p[1] - p[0] * 1000):
            times = [tick for _, tick in session]
            for diving, section in groupby(times, key=lambda t: data[t] > 10):
                section = list(section)
                if not diving or section[0] == times[0] or section[-1] == times[-1]:
                    continue
                limit = max(data[t] for t in section)
                if limit < 200:
                    continue
                deep = [t // 1000 for t in section if data[t] >= limit * 0.8]
                if deep[-1] - deep[0] >= 480:
                    spans.append((deep[0], deep[-1]))
            raw_depths.update((t // 1000, data[t]) for t in times)
        by_animal[animal] = (spans, raw_depths)
    return by_animal


def matched_centres(tick, here, other, candidates):
    y0, y1 = other
    fraction = Fraction(tick - y0, y1 - y0)
    options = {}
    for y, end in candidates:
        if y == y0 or abs(y - y0) > 7200 or not (end < here[0] or y > here[1]):
            continue
        if not Fraction(1, 2) <= Fraction(end - y, y1 - y0) <= 2:
            continue
        centre = y + round(fraction * (end - y))
        if not y + 210 <= centre <= end - 210:
            continue
        side = y < y0
        if side not in options or abs(y - y0) < options[side][0]:
            options[side] = abs(y - y0), centre
    if len(options) == 2:
        return options[True][1], options[False][1]
    return None


def bins(depth, centre):
    a, b, c = (median(depth[t] for t in range(centre + offset, centre + offset + 60))
               for offset in (-90, -30, 30))
    delta = (c - b) - (b - a)
    sign = 1 if delta >= 3 else -1 if delta <= -3 else 0
    return sign, a, b - a


def compute(by_animal, reverse=False, match=False):
    events = {}
    for a, b in combinations(IDS, 2):
        if reverse:
            a, b = b, a
        first, za = by_animal[a]
        second, zb = by_animal[b]
        for x0, x1 in first:
            for y0, y1 in second:
                left, right = max(x0, y0), min(x1, y1)
                if right < left + 480:
                    continue
                scores = []
                for tick in range(left + 210, right - 209):
                    if tick % 60:
                        continue
                    control = matched_centres(tick, (x0, x1), (y0, y1), second)
                    if control is None:
                        continue
                    reference, prior, subsequent = [bins(zb, c) for c in (tick, *control)]
                    if match and any(abs(reference[1] - v[1]) > 75 or
                                     abs(reference[2] - v[2]) > 15 for v in (prior, subsequent)):
                        continue
                    sign = bins(za, tick)[0]
                    offsets = (0,) if match else OFFSETS
                    m = [[sign * bins(zb, c + offset)[0] for c in (tick, *control)]
                         for offset in offsets]
                    scores.append(m)
                if scores:
                    block = (right + left) // 43200
                    events[a, b, block, x0, y0] = np.asarray(scores)
    return events


def summarize(events):
    blocks = defaultdict(list)
    for row, scores in events.items():
        blocks[row[2]].append(np.average(scores, axis=0))
    ordered = np.array([np.average(blocks[b], axis=0) for b in sorted(blocks)])
    if not len(ordered):
        return dict(overlaps=0, blocks=0, anchors=0, effect=None), ordered, np.empty(0)
    contrast = ordered[:, :, 0] - (ordered[:, :, 1] + ordered[:, :, 2]) / 2
    return dict(overlaps=len(events), blocks=len(blocks),
                anchors=sum(len(value) for value in events.values()),
                effect=float(contrast.mean())), ordered, contrast.mean(axis=1)


def main(path):
    data = bottoms(pressure(path))
    normal = compute(data)
    overview, blocks, by_block = summarize(normal)
    offset = blocks.mean(axis=0)
    generator = np.random.Generator(np.random.PCG64(1566))
    indexes = generator.integers(0, len(by_block), size=(10000, len(by_block)))
    interval = np.percentile(by_block[indexes].mean(axis=1), [2.5, 97.5], method="linear")
    dropped, _, _ = summarize({key: score for key, score in normal.items()
                              if key[:2] != ("4405841", "4405963")})
    reversed_score, _, _ = summarize(compute(data, reverse=True))
    matched_score, _, _ = summarize(compute(data, match=True))
    report = dict(primary=overview, without_flagged=dropped, reverse=reversed_score,
                  balance=matched_score, offset_means=offset.tolist(), interval=interval.tolist())
    expected = {
        "primary": (204, 43, 8, 0.058532),
        "without_flagged": (130, 31, 7, 0.057375),
        "reverse": (197, 39, 9, 0.112214),
        "balance": (42, 17, 4, -0.268750),
    }
    for label, (anchors, overlaps, blocks, effect) in expected.items():
        actual = report[label]
        if (actual["anchors"], actual["overlaps"], actual["blocks"], round(actual["effect"], 6)) != (
                anchors, overlaps, blocks, effect):
            raise AssertionError((label, actual))
    expected_offsets = [-0.364017, -0.082308, 0.003198, 0.261106, 0.291668,
                        -0.105381, 0.289985, 0.318429, -0.085894]
    effects = offset[:, 0] - (offset[:, 1] + offset[:, 2]) / 2
    if list(effects.round(6)) != expected_offsets or list(interval.round(6)) != [-0.109288, 0.275688]:
        raise AssertionError((effects, interval))
    print(json.dumps(report, indent=2, sort_keys=True))
    print("Independent check passed")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
