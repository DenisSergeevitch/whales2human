"""Rebuild row lists, QR ridge and six integer costs independently."""
from collections import Counter
import csv
from datetime import date
from fractions import Fraction
from itertools import permutations
from math import lcm, log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foreign_endings as main


def encode(values):
    ticks = lcm(*(v.denominator for v in values))
    a, b, c, d, e, f = [int(v*ticks) for v in values]
    total = a + b + c
    row = [log(i / ticks) for i in (a, b, c, total)]
    row.extend(i / total for i in (a, b, c, *sorted((a, b, c))))
    diff = [a-b, b-c, c-a]
    row.extend(1 if w > 0 else -1 if w < 0 else 0 for w in diff)
    squares = [w**2 for w in row]
    gaps = [abs(w)/total for w in diff]
    x, y = values[:3], values[3:]
    sx = sorted(Fraction(i, total) for i in (a, b, c))
    sy = sorted(Fraction(i, d+e+f) for i in (d, e, f))
    unique = all(max(sx[j], sy[j]) < min(sx[j+1], sy[j+1]) for j in (0, 1))
    return [1, *row, *squares, *gaps, min(gaps)], int(unique), x, y


def readers(paths):
    calendar, panels = set(), {}
    for key, path in zip(('S01', 'S02', 'S782M', 'S03'), paths):
        data, omit = [], set()
        with path.open(encoding='utf-8-sig', newline='') as source:
            table = csv.reader(source)
            next(table)
            for line, r in enumerate(table, 2):
                try:
                    if key == 'S01':
                        d = date(*reversed(list(map(int, r[1].replace('-', '/').split('/')))))
                        n, v = int(r[2]), r[4:10]
                    elif key == 'S02':
                        d = date.fromisoformat(r[6])
                        if r[4].strip() in ('', 'GAL'):
                            omit.add(d)
                        n, v = int(r[10]), r[12:18]
                    elif key == 'S782M':
                        d = date(*map(int, r[15:18]))
                        n, v = int(r[4]), r[6:12]
                    else:
                        d = date.fromisoformat(r[12])
                        n, v = 7, r[13:19]
                    if key in ('S01', 'S02'):
                        calendar.add(d)
                    elif d in calendar:
                        continue
                    if n >= 7:
                        g = list(map(Fraction, v))
                        if min(g) > 0:
                            data.append((d, line, *encode(g)))
                except (ValueError, ZeroDivisionError):
                    continue
        sizes = Counter(r[0] for r in data)
        labels = ('S02', 'noGAL') if key == 'S02' else (key,)
        for label in labels:
            kept = [(d.isoformat(), *fields) for d, *fields in data
                    if sizes[d] >= 2 and (label != 'noGAL' or d not in omit)]
            dates, lines, z, outcome, x, y = zip(*kept)
            panels[label] = dates, lines, np.array(z), np.array(outcome), x, y
    return panels


def ending_scores(train, test):
    # The strict-overlap condition in T-952 depends only on ties and
    # order. Replace normalized values by ranks before summing costs.
    def scaled(rows):
        return [tuple(v / sum(r) for v in r) for r in rows]
    x = scaled(test[-2])
    y = scaled(train[-1])
    ranks = {v: i for i, v in enumerate(sorted({a for r in x+y for a in r}))}
    u, v, w = np.array([[ranks[a] for a in r] for r in y]).T
    counts = Counter(train[0])
    weights = np.array([1/len(counts)/counts[d] for d in train[0]])
    out = []
    for values in x:
        dist = np.stack([abs(u-a) + abs(v-b) + abs(w-c)
                         for a, b, c in permutations([ranks[z] for z in values])])
        unique = np.sum(dist == dist.min(0), axis=0) == 1
        out.append((weights[unique].sum(), unique.mean()))
    return np.asarray(out)


def ridge(x, t, z):
    sd = x.std(0)
    sd[sd < 1e-12] = 1.
    sd[0] = 0.
    q, r = np.linalg.qr(np.vstack((x, np.sqrt(10.)*np.diag(sd))))
    beta = np.linalg.solve(r, q[:len(t)].T @ t)
    return (z @ beta).clip(0, 1), beta[-1]*sd[-1]


if __name__ == '__main__':
    args = main.arguments()
    data, check = main.panels(args.paths), readers(args.paths)
    for key, panel in check.items():
        for j in (0, 1, 3):
            np.testing.assert_array_equal(panel[j], data[key][j])
        np.testing.assert_allclose(panel[2][:, 1:], data[key][2], atol=1e-12, rtol=0)
    pairs, cases = 0, 0
    for src in ('S01', 'S02', 'noGAL'):
        train = check[src]
        x, y = train[2:4]
        for dst in ('S782M', 'S03'):
            test = check[dst]
            dates, _, z, actual, *_ = test
            history, _ = ridge(x[:, :-1], y, z[:, :-1])
            cue, beta = ridge(x, y, z)
            independent = np.c_[history, cue, ending_scores(train, test)]
            observed, slope = main.forecasts(data[src], data[dst])
            np.testing.assert_allclose(independent, observed, atol=1e-9, rtol=0)
            assert abs(slope - beta) < 1e-9
            weights = Counter(dates)
            losses = np.average((independent-actual[:, None])**2, axis=0,
                                weights=[1/weights[d] for d in dates])
            print('checked', src, dst, *np.round(losses, 10),
                  'max error', np.max(abs(independent - observed)))
            pairs += len(x)*len(z)
            cases += len(z)
    print('pairs', pairs, 'cases', cases)
