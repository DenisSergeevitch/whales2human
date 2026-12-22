"""Reconstruct every trial from the candidate lists, without the forecast module."""
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

import numpy as np


def echo(a, b):
    # The width of a set of affine residuals is piecewise linear.
    # It reaches a minimum at an endpoint or a crossing.
    for u in combinations(a, 3):
        for v in combinations(b, 3):
            slopes = [(49, 50), (51, 50)]
            for i, j in combinations(range(3), 2):
                k, m = v[j]-v[i], u[j]-u[i]
                if 49*m <= 50*k <= 51*m:
                    slopes.append((k, m))
            for k, m in slopes:
                r = [m*t-k*s for s, t in zip(u, v)]
                if max(r)-min(r) <= m*288:
                    return True
    return False


def rebuild(path):
    chains, paths, lag, sign = {}, {}, {}, {}
    with path.open() as f:
        n = int(next(f))
        for line in f:
            i, l, c, _ = line.split()
            t = int(i)
            lag[t] = float(l)
            sign[t] = float(c) > 0
            choices = [k for k in chains if t-k <= 144000 and abs(lag[t]-lag[k]) <= 16]
            if choices and t-max(choices) < 1920:
                continue
            parents = [chains.pop(k) for k in choices]
            prefix = parents[0][-3:] if len(parents) == 1 else ()
            paths[t] = chains[t] = (*prefix, t)
    def valid(q):
        if len(q) < 4 or len({sign[k] for k in q}) != 1:
            return False
        d = [v-u for u, v in zip(q, q[1:])]
        return min(d) >= 28800 and max(d) <= 124800 and 2*max(d) <= 3*min(d)
    regular = {t: q for t, q in paths.items() if valid(q)}
    for t, b in regular.items():
        if t < 5760000 or t+145920 > n:
            continue
        h = median([y-x for x, y in zip(b, b[1:])])
        deadline = t+round(Fraction(4*h, 5))
        z = next((k for k in paths if t < k <= t+144000 and abs(lag[k]-lag[t]) <= 16), -1)
        if 0 < z <= deadline:
            continue
        for strict in (0, 1):
            for u in reversed(regular):
                if not deadline-h < u <= deadline:
                    continue
                a = regular[u]
                if any(abs(i-j) < 1920 or abs(lag[i]-lag[j]) < 60 for i in a for j in b):
                    continue
                offsets = [i-j for i in a for j in b]
                if any(sum(w <= r <= w+1152 for r in offsets) >= 3 for w in offsets):
                    continue
                if strict and echo(a, b):
                    continue
                state = ('missing' if z < 0 else 'underway' if z <= deadline+1920 else
                         'competing' if paths[z][-2:-1] != (t,) else
                         'polarity' if sign[z] != sign[t] else 'scored')
                age = 4*(deadline-u)
                trigger = int(age < h)
                last = b[3]-b[2]
                own = 4*(h+last)
                context = own+(a[2]-a[1])-(a[1]-a[0])
                estimates = [8*h, 8*last, own, context, context+15360*trigger,
                             context-15360*trigger, context+15360, context+15360*(age >= 3*h)]
                errors = [abs(8*(z-t)-p)/768 for p in estimates] if state == 'scored' else []
                yield strict, state, trigger, (*a, *b, z), errors
                break


def audit(cache, log):
    published, files = {}, []
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0] == 'audio':
            files.append(p[1])
        if p[0] == 'trial':
            key = p[2], int(p[1]), int(p[12])
            assert key not in published
            published[key] = p[3], int(p[4]), tuple(map(int, p[5:14])), list(map(float, p[14:]))
    scores, counts = defaultdict(list), Counter()
    for name in files:
        stamp = (datetime.strptime(name[-20:-5], '%Y%m%d_%H%M%S') if '_' in name
                 else datetime.strptime(name.split('.')[1], '%y%m%d%H%M%S'))
        label = int(name[10:18]) if name.startswith('SM3') else stamp.day
        for strict, state, trigger, ticks, errors in rebuild(cache/(name+'.txt')):
            entry = published.pop((name, strict, ticks[7]))
            assert entry[:3] == (state, trigger, ticks)
            np.testing.assert_allclose(errors, entry[-1], rtol=0, atol=1e-10)
            counts[strict, state, trigger] += 1
            if errors:
                scores[strict, label].append(errors)
    assert not published and files
    print(len(files), counts)
    for k in (0, 1):
        m = [np.mean(rows, 0) for (a, _), rows in scores.items() if a == k]
        if m:
            print("independent", k, len(m), np.mean(m, 0).round(6))


if __name__ == '__main__':
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
