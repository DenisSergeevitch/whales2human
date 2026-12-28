"""Recount S01 links in integer ticks and covariances with a rational normal equation."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import random


TICKS = 10**30
DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = ["sw119", "sw090", "sw091"]
CLOCKS = {"sw119b": (10192 * TICKS // 10, 10232 * TICKS // 10),
          "sw091a": (6432 * TICKS, 6432 * TICKS)}


def ticks(value):
    exact = Fraction(value) * TICKS
    if exact.denominator != 1:
        raise ArithmeticError("Time does not fit the fixed tick resolution")
    return exact.numerator


def load(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("S01 SHA-256 does not match the plan")
    contents = csv.reader(io.StringIO(data.decode("utf-8-sig")))
    header = next(contents)
    index = {name: offset for offset, name in enumerate(header)}
    rows = {}
    for row, data in enumerate(contents, 2):
        section = data[index["REC"]].strip()
        if section[:5] not in TAGS:
            continue
        count = int(data[index["nClicks"]])
        if not 5 <= count <= 29:
            continue
        try:
            gaps = tuple(ticks(data[index[f"ICI{ordinal}"]]) for ordinal in range(1, count))
            begin = ticks(data[index["TsTo"]])
        except (ValueError, ZeroDivisionError):
            continue
        if min(gaps) > 0:
            rows[row] = (section, begin, gaps)
    return rows


def intervals_close(x, y):
    return len(x) == len(y) and max(abs(a - b) for a, b in zip(x, y)) <= TICKS // 500


def crosses(section, first, last):
    issue = CLOCKS.get(section[:6])
    return issue is not None and first <= issue[1] and last >= issue[0]


def recount(rows, prefix):
    sides = [[row for row, item in rows.items() if item[0][:6] == prefix + side] for side in "ab"]
    left, right = sides
    times = {row: record[1] for row, record in rows.items()}
    gaps = {row: record[2] for row, record in rows.items()}
    safe = {row for row, record in rows.items()
            if not crosses(record[0], record[1], record[1] + sum(record[2]))}
    count_groups = defaultdict(list)
    for row in right:
        if row in safe:
            count_groups[len(gaps[row])].append(row)
    refs = []
    for a in left:
        if a in safe:
            refs.extend((a, b, round(Fraction(times[b] - times[a], TICKS))) for b in count_groups[len(gaps[a])]
                        if intervals_close(gaps[a], gaps[b]))
    margin = {}
    for a in left:
        if len(gaps[a]) != 4:
            continue
        for b in right:
            if len(gaps[b]) != 4 or not intervals_close(gaps[a][::3], gaps[b][::3]):
                continue
            omitted = [(x, y, bin_id) for x, y, bin_id in refs if x != a and y != b]
            counts = Counter(bin_id for _, _, bin_id in omitted)
            if not counts:
                continue
            top = max(counts.values())
            winners = [bin_id for bin_id in counts if counts[bin_id] == top]
            if len(winners) != 1 or top < 5:
                continue
            pairs = [(x, y) for x, y, bin_id in omitted if bin_id == winners[0]]
            isolated = [(x, y) for x, y in pairs
                        if sum(q == x or r == y for q, r in pairs) == 1]
            ordered = sorted(isolated, key=lambda pair: (abs(times[a] - times[pair[0]]), pair[0]))
            previous = next(((x, y) for x, y in ordered if times[x] < times[a]), None)
            following = next(((x, y) for x, y in ordered if times[x] > times[a]), None)
            if previous is None or following is None:
                continue
            x, y = previous
            q, r = following
            if not (rows[x][0] == rows[q][0] == rows[a][0] and rows[y][0] == rows[r][0] == rows[b][0]):
                continue
            if not (times[y] < times[b] < times[r]):
                continue
            if max(times[a] - times[x], times[q] - times[a], times[b] - times[y], times[r] - times[b]) > 180 * TICKS:
                continue
            if crosses(rows[a][0], times[x], times[q]) or crosses(rows[b][0], times[y], times[r]):
                continue
            offset1, offset2 = times[y] - times[x], times[r] - times[q]
            if abs(offset1 - offset2) <= 15 * TICKS // 100:
                margin[a, b] = 2 * (times[b] - times[a]) - offset1 - offset2
    matched = {}
    for shift in (0, -30, 30):
        bracketed = [(a, b) for (a, b), doubled in margin.items()
                     if abs(doubled - 2 * shift * TICKS) <= TICKS // 2]
        matched[shift] = [(a, b) for a, b in bracketed
                          if sum(x == a or y == b for x, y in bracketed) == 1]
    return matched


def dot(left, right):
    return sum(a * b for a, b in zip(left, right))


def residuals(left, right, dependent):
    aa, ab, bb = dot(left, left), dot(left, right), dot(right, right)
    ay, by = dot(left, dependent), dot(right, dependent)
    determinant = aa * bb - ab * ab
    if determinant:
        c1 = (bb * ay - ab * by) / determinant
        c2 = (aa * by - ab * ay) / determinant
    elif aa:
        c1, c2 = ay / aa, 0
    elif bb:
        c1, c2 = 0, by / bb
    else:
        c1, c2 = 0, 0
    return [y - c1 * a - c2 * b for a, b, y in zip(left, right, dependent)]


def reconstruct(rows, links):
    sections = defaultdict(list)
    for a, b in sorted(links, key=lambda link: (rows[link[0]][1], link[0])):
        sections[rows[a][0], rows[b][0]].append((a, b))
    accumulated = [[] for _ in range(6)]
    block_sizes = []
    for _, block in sorted(sections.items()):
        if len(block) <= 1:
            continue
        x = []
        for a, b in block:
            g, h = rows[a][2], rows[b][2]
            x.append((g[0] + h[0], g[3] + h[3], g[1], g[2], h[1], h[2]))
        block_sizes.append(len(x))
        for column, values in enumerate(zip(*x)):
            offset = Fraction(sum(values), len(values))
            accumulated[column].extend((value - offset) * Fraction(1000, TICKS) for value in values)
    a, b, c, d = [residuals(*accumulated[:2], values) for values in accumulated[2:]]
    n = len(a)
    if not n:
        return None
    x = [target - source for source, target in zip(a, c)]
    y = [target - source for source, target in zip(b, d)]
    within = (dot(a, b) + dot(c, d)) / (2 * n)
    crossed = (dot(a, d) + dot(c, b)) / (2 * n)
    difference = dot(x, y) / n
    if difference != 2 * (within - crossed):
        raise ValueError("Exact covariance identity failed")
    portions = []
    index = 0
    for size in block_sizes:
        part_x = list(map(float, x[index:index + size]))
        part_y = list(map(float, y[index:index + size]))
        portions.append([sum(part_x[i] * part_y[(i + shift) % size] for i in range(size))
                         for shift in range(size)])
        index += size
    return n, within, crossed, difference, portions


def aggregate(values):
    encounters = []
    if values[0] is not None:
        encounters.append(values[0])
    march_april = [value for value in values[1:] if value is not None]
    if march_april:
        encounters.append(sum(march_april) / len(march_april))
    return sum(encounters) / len(encounters) if encounters else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--against", type=Path, help="compare every pair with this private scorer roster")
    args = parser.parse_args()
    rows = load(args.source)
    date_labels = ("2014-04-29", "2015-03-31", "2015-04-01")
    roster = None if args.against is None else json.loads(args.against.read_text(encoding="utf-8"))
    dates = []
    sizes = []
    for prefix, date in zip(TAGS, date_labels):
        pairs = recount(rows, prefix)
        if roster is not None:
            for shift, links in pairs.items():
                expected = roster["dates"][date]["paired"][str(shift)]
                if sorted(map(tuple, expected)) != sorted(links):
                    raise ValueError(f"Scorer roster disagreement on {date} at shift {shift}")
        sizes.append({shift: len(links) for shift, links in pairs.items()})
        date_score = reconstruct(rows, pairs[0])
        dates.append(date_score)
        print(date, "links", sizes[-1], "movable/within/crossed/difference",
              None if date_score is None else tuple(map(float, date_score[:4])))
    generator = random.Random(261226)
    control = []
    for _ in range(1999):
        scores = [None if record is None else
                  sum(portion[generator.randrange(len(portion))] for portion in record[4]) / record[0]
                  for record in dates]
        control.append(aggregate(scores))
    within, crossed, difference = (
        aggregate([None if record is None else record[index] for record in dates])
        for index in (1, 2, 3)
    )
    if difference is None:
        print("No movable matches")
        return
    threshold = sorted(control)[99]
    movable = [dates[0][0] if dates[0] is not None else 0, sum(r[0] for r in dates[1:] if r)]
    left_right = [None if not dates[0] else dates[0][3]] + [
        aggregate([None] + [None if not record else record[3] for record in dates[1:]])
    ]
    def shift_dominates(subset):
        zero = sum(day[0] for day in subset)
        return zero > 0 and any(sum(day[shift] for day in subset) >= zero for shift in (-30, 30))

    if min(movable) < 10 or shift_dominates(sizes[:1]) or shift_dominates(sizes[1:]):
        verdict = "inconclusive"
    elif not difference < min(0, threshold):
        verdict = "failed"
    elif max(left_right) >= 0:
        verdict = "inconclusive"
    else:
        verdict = "supported"
    print("Exact reconstruction", dict(within=float(within), crossed=float(crossed),
          difference=float(difference), rotated_100=threshold, movable=movable, verdict=verdict))
    if roster is not None:
        print("All primary and shifted row locators agree.")


if __name__ == "__main__":
    main()
