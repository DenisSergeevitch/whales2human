"""A date can supply one control. All file rows include the header (line 1)."""
import csv
import gzip
import hashlib
import io
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

DIGEST = {
    'call': 'e2de622fd77dd2d123978aeb384e0769a561b36bf0e8911fc2fc8612e6b9aaf4',
    'pool': '97c7d6890bdeb61f5b4cbfdd25f2ba4cb5b0ca98634c8cd00d1fc4916c43933b',
}
X = 'way15 way15to36 lines6 lines6to12 low_rising loud3 clicks3to15 noise3'.split()


def data(folder, name):
    raw = (folder / f'{name}-moments.csv.gz').read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST[name]:
        raise ValueError('input version: ' + name)
    rows = list(csv.DictReader(io.StringIO(gzip.decompress(raw).decode())))
    for line, row in enumerate(rows, 2):
        row['line'] = line
        row['time'] = float(row['clock'])
        row['day'] = int(row['time']//86400)
        if row['place'].lower().startswith('s9') and row['time'] >= datetime(
                2020, 4, 2, tzinfo=timezone.utc).timestamp():
            raise ValueError('S9 recording in excluded period')
    return rows


def nearby(t, q, unit, period, radius):
    d = abs((t/unit) % period - (q/unit) % period)
    return np.minimum(d, period-d) <= radius


def parent(folder):
    rows = data(folder, 'pool')
    pool = [r for r in rows if r['marked'] == '0']
    calls = data(folder, 'call')
    print('pool, usable, calls', len(rows), len(pool), len(calls))
    sites = sorted({r['place'] for r in pool})
    both = pool + calls
    x = np.array([[float(r[k]) for k in X] for r in both])
    y = np.array([float(r['after']) for r in both])
    z = np.column_stack((x, [[int(r['place'] == s) for s in sites] for r in both]))
    p = len(pool)
    residual = y - z @ np.linalg.lstsq(z[:p], y[:p], rcond=None)[0]
    precision = np.linalg.pinv(np.cov(x[:p].T))
    t = np.array([r['time'] for r in pool])
    for r, e in zip(both, residual):
        r['adj'] = e
    result = {}
    for name, size, dates, contrast in [('old', 79, 71, .100), ('fresh', 57, 49, .098)]:
        keep, differences, used = [], [], []
        n = 0
        for i, r in enumerate(calls):
            if r['kind'] != name or (name == 'old' and r['ascent'] != '1'):
                continue
            n += 1
            ok = np.array([s['place'] == r['place'] and s['ascent'] == r['ascent']
                           and s['day'] != r['day'] for s in pool])
            ix = np.flatnonzero(ok & nearby(t, r['time'], 3600, 24, 4)
                               & nearby(t, r['time'], 86400, 365.25, 60))
            delta = x[ix] - x[p+i]
            d = np.einsum('ij,ij->i', delta @ precision, delta)
            seen, chosen = set(), []
            for k in np.argsort(d, kind='stable'):
                j = ix[k]
                if pool[j]['block'] in seen:
                    continue
                seen.add(pool[j]['block'])
                chosen.append((pool[j], d[k], y[p+i]-y[j], residual[p+i]-residual[j]))
                if len(chosen) == 8:
                    break
            if len(chosen) >= 5:
                keep.append((r, chosen))
                used.extend(s for s, *_ in chosen)
                differences.append(np.mean([item[2:] for item in chosen], axis=0))
        base = np.mean(differences, axis=0)
        assert len(keep) == size and len({r['day'] for r, _ in keep}) == dates
        assert abs(base[1]-contrast) <= .001
        result[name] = keep
        degrees = Counter(s['day'] for s in used)
        print(name, 'screened, kept, dates, raw, adj', n, size, dates,
              *(f'{v:.6f}' for v in base))
        print('edges, rows, blocks, dates, max per date', len(used),
              len({s['line'] for s in used}), len({s['block'] for s in used}),
              len(degrees), max(degrees.values()))
    return result


def solve(rows, unique, ban, metric=1, slots=1):
    # metric +1 nearest, +2/-2 raw min/max, +3/-3 residual min/max.
    choices = {}
    for i, (_, candidates) in enumerate(rows):
        for edge in candidates:
            s = edge[0]
            if s['day'] in ban:
                continue
            resource = int(s[unique])
            cost = round(float(edge[abs(metric)]) * 10**8) * (1 if metric > 0 else -1)
            k = (i, resource)
            if k not in choices or (cost, s['line']) < choices[k][:2]:
                choices[k] = (cost, s['line'], edge)
    keys = {k: j for j, k in enumerate(sorted({b for _, b in choices}))}
    a, b = len(rows)*slots, len(keys)
    price = 2*a*max((abs(v[0]) for v in choices.values()), default=0) + 1
    assert price*a < 2**52
    matrix = np.full((a, b+a), np.inf)
    matrix[:, b:] = price
    lookup = {}
    for (i, k), (c, _, edge) in choices.items():
        matrix[i*slots:(i+1)*slots, keys[k]] = c
        lookup[i, keys[k]] = edge
    rr, cc = linear_sum_assignment(matrix)
    return [(int(i//slots), lookup[i//slots, j]) for i, j in zip(rr, cc) if j < b]


def assess(rows, field, ban, detail=False):
    out, witnesses = [], []
    for metric in (1, 2, -2, 3, -3):
        selected = solve(rows, field, ban, metric)
        a = len(selected)
        if not a:
            raise RuntimeError('no supported comparison')
        if out:
            assert a == out[0]
        else:
            out.append(a)
        ix = abs(metric) if abs(metric) > 1 else 2
        out.append(sum(round(float(e[ix])*10**8) for i, e in selected) / a / 10**8)
        if metric == 1:
            out.append(sum(round(float(e[3])*10**8) for i, e in selected) / a / 10**8)
            nrep = a-len({e[0]['block'] for i, e in selected})
        if detail:
            witnesses.append({rows[i][0]['line']: e[0]['line'] for i, e in selected})
    if detail:
        slots = solve(rows, field, ban, slots=5)
        count = Counter(i for i, e in slots)
        edges = sum(s['day'] not in ban for r, cand in rows for s, *_ in cand)
        print('allowed edges', edges, 'extra uses of a block at nearest', nrep,
              'slots', len(slots), 'short', 5*len(rows)-len(slots),
              'one allocation', sorted(Counter(count[i] for i in range(len(rows))).items()))
    return out, witnesses


def synthetic():
    s = lambda i: {'day': i, 'line': i, 'block': str(i)}
    a = (s(1), .10, .2, .2)
    b = (s(2), .15, -.9, -.9)
    c = (s(3), .31, .2, .2)
    r = [(s(4), [a, b]), (s(5), [a, c])]
    assert assess(r, 'day', set())[0][:5] == [2, -.35, -.35, -.35, .2]
    assert assess(r, 'day', {2})[0] == [2] + [.2]*6


def fmt(values):
    return ' '.join(f'{v:.6f}' if isinstance(v, float) else str(v) for v in values)


def run(folder):
    synthetic()
    panels = parent(folder)
    print('n raw_nearest adj_nearest raw_min raw_max adj_min adj_max')
    for name, rows in panels.items():
        banned = {r['day'] for r, _ in rows}
        for key, ban in [('day', banned), ('block', banned), ('day', set())]:
            values, w = assess(rows, key, ban, True)
            print(name, key, 'ban' if ban else 'open', fmt(values))
            if key == 'day' and ban:
                print('call nearest raw_min raw_max adj_min adj_max (file lines, - omitted)')
                for r, _ in rows:
                    print(r['line'], *(c.get(r['line'], '-') for c in w))
        for key in ('day', 'place'):
            vals = []
            for value in sorted({r[key] for r, _ in rows}):
                left = [(r, c) for r, c in rows if r[key] != value]
                v, _ = assess(left, 'day', banned)
                vals.append(v)
                if key == 'place':
                    print('omit', value, fmt(v))
            print(name, 'omit', key, 'min', fmt(np.min(vals, axis=0).tolist()))
            print(name, 'omit', key, 'max', fmt(np.max(vals, axis=0).tolist()))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
