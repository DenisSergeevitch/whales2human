"""Read filled and outlined paths independently, refit, then vary bin origin."""
from collections import defaultdict
from itertools import groupby, product
from math import atan2, degrees, radians, tan
from pathlib import Path
from statistics import linear_regression, mean, median
import sys

import pymupdf


def points(path, kind):
    with pymupdf.open(path) as doc:
        paths = [d for d in doc[5].get_drawings() if d['type'] == kind
                 and d['items'][0][0] == 'c' and 78 < d['rect'].y0 < 244]
    assert len(paths) == 2986
    runs = []
    for _, row in groupby(paths, lambda d: d['fill'] or d['color']):
        runs.append([(round(d['items'][0][4].x, 2), round(d['items'][0][1].y, 2))
                     for d in row])
    assert len(runs) == 13
    return runs


def observations(runs, offset, minimum):
    data = defaultdict(dict)
    for i, marks in enumerate(runs, 1):
        bins = defaultdict(lambda: defaultdict(list))
        for x, y in marks:
            t = (x-119.16)/(491.52-119.16)*3500+offset
            if 0 <= t < 3300:
                bins[int(t/15)][t].append((y-78)/166.09*180)
        for j, cols in bins.items():
            a = median(median(v) for v in cols.values())
            if len(cols) >= minimum and 10 <= a <= 170:
                data[j][i] = median(cols), a
    return data


def refit(data):
    for j in range(8, 218):
        residual, predicted = {}, {}
        for i, (t, a) in data[j].items():
            if any(k != i and abs(b-a) < 5 for k, (_, b) in data[j].items()):
                continue
            earlier = [data[u][i] for u in range(j-8, j) if i in data[u]]
            if len(earlier) < 4 or earlier[-1][0]-earlier[0][0] < 45:
                continue
            x, y = zip(*earlier)
            m, c = linear_regression(x, [1/tan(radians(v)) for v in y])
            residual[i] = min(4, max(-4, a-degrees(atan2(1, m*t+c))))
            predicted[i] = degrees(atan2(1, m*(15*j+37.5)+c))
        for b in residual:
            last = data[j][b][1]
            ranking = sorted(residual, key=lambda a: (abs(data[j][a][1]-last), a))
            a = next((i for i in ranking if abs(data[j][i][1]-last) >= 15), None)
            if a is not None:
                target = data[j+2].get(b, (None, None))[1]
                yield b, a, j, predicted[b], last, residual[b], residual[a], target


def check(forecasts, log):
    published = [line.split()[1:] for line in log.read_text().splitlines()
                 if line.startswith('issue ')]
    for row, prior in zip(forecasts, published, strict=True):
        assert tuple(map(int, prior[:3])) == row[:3]
        for x, y in zip(row[3:], prior[3:]):
            assert y == 'nan' if x is None else abs(x-float(y)) < 1e-7
    by_b = defaultdict(list)
    for b, a, j, g, last, db, da, y in forecasts:
        if y is not None:
            by_b[b].append((g+db/2-y, da/4))
    totals = []
    for values in by_b.values():
        moves = [v for _, v in values]
        totals.append([sum(abs(r+moves[(i+s) % len(moves)]) for i, (r, _) in enumerate(values))
                       for s in range(len(moves))])
    actual = sum(t[0] for t in totals)
    null = [sum(t) for t in product(*(v[1:] or v for v in totals))]
    print('rotations', sum(t <= actual+1e-10 for t in null), len(null))


def score(rows):
    errors, gains, margin = [], [], 0
    tracks, blocks = set(), set()
    for b, a, j, g, last, db, da, y in rows:
        p = g+db/2+da/4
        e = g+.75*db
        if y is None:
            margin += abs(p-e)
            continue
        tracks.add(b)
        blocks.add(j//44)
        errors.append((abs(p-y), abs(e-y), abs(g+db/2-y)))
        gains.append(abs(e-y)-abs(p-y))
    if not errors:
        return len(rows), 0
    paired, extra, half = map(mean, zip(*errors))
    return (len(rows), len(errors), len(tracks), len(blocks), extra, paired, mean(gains),
            half-paired, (sum(gains)+margin)/len(rows))


if __name__ == '__main__':
    filled = points(sys.argv[1], 'f')
    outlined = points(sys.argv[1], 's')
    for runs in [filled, outlined]:
        rows = list(refit(observations(runs, 0, 4)))
        print('repeat', 'fill' if runs is filled else 'outline', *score(rows))
        if runs is filled:
            check(rows, Path(sys.argv[2]))
    for minimum in [4, 3, 2]:
        wins = passed = 0
        for offset in range(-7, 8):
            result = score(list(refit(observations(filled, offset, minimum))))
            print('origin', minimum, offset, *(round(x, 6) for x in result))
            if result[1]:
                wins += result[6] > 0
                passed += (result[1] >= 30 and min(result[2:4]) >= 3
                           and min(result[6:8]) >= .1)
        print('sensitivity', minimum, wins, passed)
