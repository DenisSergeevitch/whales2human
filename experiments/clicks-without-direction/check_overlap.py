"""Rebuild overlap.py's matches and every margin from the plans and source files."""

import csv
import sys
from bisect import bisect_left
from itertools import pairwise, product
from pathlib import Path
from statistics import median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as ck


def screen(x, y, error):
    spans = []
    for i, t in enumerate(x[:-4]):
        gaps = [b - a for a, b in pairwise(x[i : i + 5])]
        if min(gaps) <= 0.2:
            continue
        j = bisect_left(y, t - (3 + error))
        while j + 4 < len(y) and y[j] < t + (3 + error):
            if all(abs(y[j + k + 1] - y[j + k] - g) < 0.002 for k, g in enumerate(gaps)):
                spans.append((min(t, y[j]) - 60 - error, max(x[i + 4], y[j + 4]) + 60 + error))
            j += 1
    return spans


def scan(day, tags, limits, first, second, offset, e):
    spans = screen(first, second, e)
    (lo, hi), (a, b) = (limits[t] for t in tags)
    skip = 11.23 if day == "091" else 0
    center = (max(lo, a + offset) + min(hi + skip, b + offset)) / 2
    groups = {(i, s): [] for i, s in product(range(2), repeat=2)}
    for i, stream in enumerate((first, second)):
        block = []
        for t in stream:
            if block and not 0.25 <= t - block[-1] <= 1.5:
                block = []
            block.append(t)
            if len(block) == 48:
                start, marks, block = block[0], block, []
                if skip and start <= 6461.23 + e and t >= 6414 - e:
                    continue
                lag = skip if start > 6443.23 else 0
                if (
                    start - lag < lo + 48 + e
                    or t - lag > hi - 48 - e
                    or start - offset < a + 48 + e
                    or t - offset > b - 48 - e
                ):
                    continue
                if any(start <= v and t >= u for u, v in spans):
                    continue
                if start > center + 60 + 2 * e or t < center - 60 - 2 * e:
                    groups[i, int(start > center)].append(marks)
    ok = [min(len(groups[0, s]), len(groups[1, s])) >= 20 for s in (1, 0)]
    blocks = [(i, s, marks) for (i, s), items in groups.items() for marks in items]
    edges = {}
    for (i, (who, s, x)), (j, (other, u, y)) in product(enumerate(blocks), repeat=2):
        if who or not other or s != u:
            continue
        v = min(x[-1] - x[0], y[-1] - y[0], x[-1] - y[0] - e, y[-1] - x[0] - e)
        if v * 2 >= max(x[-1] - x[0], y[-1] - y[0]):
            edges[i] = max(edges.get(i, (-1, 0)), (v, -j))
            edges[j] = max(edges.get(j, (-1, 0)), (v, -i))
    all_pairs = sorted((i, -k) for i, (_, k) in edges.items() if i < -k and edges[-k][1] == -i)
    rows = [r for r in blocks if ok[r[1]]]
    remap = {i: j for j, i in enumerate(k for k, r in enumerate(blocks) if ok[r[1]])}
    matches = [(remap[i], remap[j]) for i, j in all_pairs if i in remap]
    print(
        day,
        "five-mark matches",
        len(spans),
        "blocks",
        *map(len, groups.values()),
        "scored",
        len(rows),
        "matches used / available",
        len(matches),
        "/",
        len(all_pairs),
    )
    return groups, rows, matches


def gaps(block):
    return [round(1e6 * (b - a)) for a, b in pairwise(block)]


def rebuild(tags, limits, marks, files, offset, e):
    day = tags[0][5:8]
    groups, rows, pairs = scan(
        day, tags, limits, marks[tags[0]], [x + offset for x in marks[tags[1]]], offset, e
    )
    grid = list(range(-10 * e, 10 * e + 1))
    measured = np.zeros((len(rows), 2, 8))
    separate = np.zeros((len(pairs), 2, len(grid), 2))
    exchanged = np.zeros_like(separate)
    rate = np.zeros(len(pairs))
    for side in range(2):
        use = [k for k, (_, s, _) in enumerate(rows) if s == side]
        if not use:
            continue
        active = [k for k, (i, j) in enumerate(pairs) if rows[i][1] == side]
        typical = [
            median([g for train in groups[i, 1 - side] for g in gaps(train)]) for i in (0, 1)
        ]
        for k in active:
            a, b = [median(gaps(rows[i][2])) for i in pairs[k]]
            rate[k] = (typical[0] - typical[1]) * (a - b)
        for i, tag in enumerate(tags):
            singles = measured[:, i]
            by_clock = separate[:, i]

            def local(block, owner=i, label=tag):
                if owner:
                    return np.asarray(block) - offset
                return np.asarray(block) - (
                    11.23 if label == "sw15_091a" and block[0] > 6443.23 else 0
                )

            teach = np.stack([local(b) for b in groups[i, 1 - side]])
            test = np.stack([local(rows[k][2]) for k in use])
            signs = np.array([1 if rows[k][0] == i else -1 for k in use])
            for name, signal, fs in ck.signals(files[tag], tag, limits[tag], True):
                if name == "field":
                    continue
                w = ck.train(ck.block_vectors(signal, fs, teach, [0, -17, 17]))
                features = ck.block_vectors(signal, fs, test, [0, -17, 17, -0.25, 0.25])
                if name == "A":
                    original = w
                    singles[use, :5] += signs[:, None] * (features @ w)
                elif name == "length":
                    singles[use, 5] += signs * (features[:, 0] @ w)
                    continue
                else:
                    singles[use, 6] += signs * (features[:, 0] @ w)
                    singles[use, 7] += signs * (features[:, 0] @ original)
                if active:
                    own = np.stack([local(rows[pairs[k][i]][2]) for k in active])
                    other = np.stack([local(rows[pairs[k][1 - i]][2]) for k in active])
                    same = ck.block_vectors(signal, fs, own, [0])
                    swap = ck.block_vectors(
                        signal, fs, other, [(-z if i else z) / 10 for z in grid]
                    )
                    by_clock[active, :, int(name == "direction")] += (same - swap) @ original
                    moving = ck.block_vectors(
                        signal, fs, own, [(-z if i else z) / 10 for z in grid]
                    )
                    fixed = ck.block_vectors(signal, fs, other, [0])
                    exchanged[active, i, :, int(name == "direction")] = (moving - fixed) @ original
    singles = measured.sum(axis=1)
    by_clock = separate.sum(axis=1)
    for k, (i, s, _) in enumerate(rows):
        yield (day, "single", k, i, s), singles[k]
    for k, (i, j) in enumerate(pairs):
        yield (
            (day, "pair", i, j, rows[i][1]),
            np.r_[
                singles[i] + singles[j],
                rate[k],
                by_clock[k].ravel(),
                (measured[i] + measured[j]).ravel(),
                separate[k].ravel(),
                exchanged[k].ravel(),
            ],
        )


def main(table, folder, cases):
    days, files, marks = ck.parse_plan(table, folder)
    limits = {t: v for d, _ in days for t, v in d.items()}
    plan = (ck.ROOT / "concurrent-plan.md").read_text(encoding="utf-8")
    n, largest, count = 0, 0.0, 0
    with cases.open(newline="") as f:
        reader = csv.reader(f)
        for line in plan.splitlines():
            if line.startswith("| ") and line[2:5].isdigit() and line[6:7] == ",":
                _, taglist, _, offset, e, _ = line.split("|")
                tags = [next(t for t in files if t.endswith(s.strip())) for s in taglist.split(",")]
                for key, actual in rebuild(tags, limits, marks, files, float(offset), int(e)):
                    row = next(reader)
                    ck.check(row[:5] == list(map(str, key)), key)
                    target = np.array(row[5:], float)
                    ck.check(np.array_equal(np.sign(actual), np.sign(target)), key)
                    err = np.max(abs(actual - target))
                    ck.check(err < 1e-7, key)
                    largest = max(err, largest)
                    n += len(actual)
                count += 1
        ck.check(count == 7 and next(reader, None) is None, "Coverage")
    print(n, "decisions agree, maximum absolute difference", format(largest, ".3g"))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
