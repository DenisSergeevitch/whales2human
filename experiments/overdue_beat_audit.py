"""Exploratory challenges. See overdue-beat-audit.md. Needs NumPy."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import overdue_beat as base
from fractions import Fraction as F


def boundaries(groups, disputed):
    counts = Counter()
    matches = []
    for rec, rows in groups.items():
        tracks = defaultdict(list)
        for r in rows:
            tracks[r.role].extend((u, r.line) for u in r.marks)
        for events in tracks.values():
            events.sort()
        for r in rows:
            z = r.marks
            if r.line in disputed:
                continue
            events = tracks[r.role]
            times = [u for u, _ in events]

            def follow(t):
                index = bisect_right(times, t)
                if index == len(times):
                    return 'absent', None
                u, origin = events[index]
                if (origin in disputed or (index+1 < len(times) and times[index+1] == u)
                        or (index > 1 and times[index-2] == t)):
                    return 'ambiguous', None
                return 'ok', u

            for i in range(2, len(z)):
                if not base.regular(z[i]-z[i-1], z[i-1]-z[i-2]):
                    continue
                t = z[i]
                p = (t-z[i-2])/2
                if i+1 == len(z):
                    counts['last'] += 1
                    status, u = follow(t)
                    counts['next_'+status] += 1
                    if u is None or not base.doubled(u-t, p):
                        continue
                    category = 'across'
                elif base.doubled(z[i+1]-t, p):
                    u = z[i+1]
                    category = 'final' if i+2 == len(z) else 'inside'
                else:
                    continue
                if category == 'inside':
                    status, v = 'ok', z[i+2]
                else:
                    status, v = follow(u)
                counts[category] += 1
                counts[category+'_'+status] += 1
                if v is not None:
                    counts[category+'_normal'] += base.ordinary(v-u, p)
                matches.append(dict(a=r.line, k=i+1, category=category, status=status,
                                    following=None if v is None else (v-u)/p))
    return dict(counts=counts, matches=matches)


def slope(x, y, h):
    return h if x > y else -h if x < y else abs(h)


def attacks(trials, rows):
    daily = defaultdict(list)
    for r in trials:
        if r['y'] is None:
            continue
        x, y, p = r['own'], r['y'], r['p']
        delta = 4*(r['guesses']['beat']-x)
        loss = abs(x-y)
        b = rows[r['b']].marks[r['j']-1]
        d = slope(x, y, delta)
        result = dict(own=loss, derivative=d, derivative_overdue=d if r['overdue'] else 0)
        for name, scale in [('one', 1), ('short', F(4, 5)), ('long', F(6, 5))]:
            alt = max(r['deadline'], x+(b+scale*p-x)/4)
            result[name] = abs(alt-y)
            result[name+'_overdue'] = abs(alt-y) if r['overdue'] else loss
        daily[r['day']].append(result)

    def average(items):
        return {key: mean(r[key] for r in items) for key in items[0]}
    days = {day: average(rs) for day, rs in daily.items()}
    return dict(days=days, equal=average(list(days.values())))


def design(trials, rows, groups):
    factors, continuous = [], []
    for r in trials:
        j, k, d = r['j'], r['k'], r['deadline']
        a, b = rows[r['a']], rows[r['b']]
        f, z = a.marks, b.marks
        q, p = z[j-1]-z[j-2], r['p']
        factors.append([min(j, 6) == i for i in range(2, 7)] +
                       [min(k, 6) == i for i in range(3, 7)] + [b.role == 1])
        continuous.append([q, z[j-1]-z[0], p, (f[k-1]-2*f[k-2]+f[k-3])/p,
                           f[k-1]-f[0], (d-z[j-1])/q,
                           sum(d-5000 <= row.marks[0] <= d for row in groups[r['rec']])])
    return (np.asarray(factors, float), np.asarray(continuous, float),
            np.array([r['overdue'] for r in trials], float),
            np.array([r['y'] is not None for r in trials], float),
            np.array([r['day'] for r in trials]))


def logistic(x, y):
    w = np.zeros(x.shape[1])
    penalty = np.eye(len(w))
    penalty[0, 0] = 0
    for _ in range(80):
        p = 1/(1+np.exp(-x@w))
        grad = x.T@(p-y)+penalty@w
        if np.max(np.abs(grad)) < 1e-9:
            return w
        h = (x.T*(p*(1-p)))@x+penalty
        w -= np.linalg.solve(h, grad)
    raise ArithmeticError('No convergence')


def fold(data, train, test):
    cats, cont, over, outcome, _ = data
    if not train.any() or not test.any() or np.any(train & test):
        raise ValueError("Empty or overlapping split")
    sd = cont[train].std(axis=0)
    z = (cont-cont[train].mean(axis=0))/np.where(sd == 0, 1, sd)
    x = np.column_stack((np.ones(len(cats)), cats, z))
    loss = []
    for design_matrix in (x, np.column_stack((x, over))):
        w = logistic(design_matrix[train], outcome[train])
        p = 1/(1+np.exp(-design_matrix[test]@w))
        loss.append(float(np.mean((outcome[test]-p)**2)))
    return dict(n=int(test.sum()), history=loss[0], added=loss[1], gain=loss[0]-loss[1])


def score(data, dates, target=None):
    days = data[-1]
    train = np.isin(days, sorted(dates))
    results = {d: fold(data, train & (days != d), days == d)
               for d in sorted(dates if target is None else [target])}
    return dict(days=results, equal={key: mean(v[key] for v in results.values())
                                    for key in ('history', 'added', 'gain')})


def run(s01, s19a):
    out, parts = {}, []
    for path, digest, name in [(s01, base.S01, 's01'), (s19a, base.S19A, 's19a')]:
        groups, disputed, _ = base.load(path, digest, 30)
        rows = {r.line: r for rs in groups.values() for r in rs}
        trials = [r for rec, rs in sorted(groups.items())
                  for r in base.cases(rec, rs, disputed, Counter(), [])]
        out[name] = dict(boundaries=boundaries(groups, disputed), attacks=attacks(trials, rows))
        # After reviewer feedback, restrict to projected beats still ahead.
        timed = [r for r in trials if r['y'] is not None]
        future = [r for r in timed if 4*r['guesses']['beat']-3*r['own'] >= r['deadline']]
        out[name]['future_grid'] = base.stats(future)
        out[name]['started_before_due'] = sum(
            r['overdue'] and rows[r['b']].marks[r['j']-1] < r['deadline']-r['p']/4
            for r in timed)
        parts.append(design(trials, rows, groups))
    dates = set(parts[0][-1])
    data = tuple(np.concatenate(columns) for columns in zip(*parts))
    out['s01']['continuation'] = score(data, dates)
    out['s01']['omitted'] = {d: score(data, dates-{d})['equal'] for d in sorted(dates)}
    out['s19a']['continuation'] = score(data, dates, base.DATES['sw103a'])
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.s01, args.s19a), default=float, allow_nan=False, indent=2, sort_keys=True))
