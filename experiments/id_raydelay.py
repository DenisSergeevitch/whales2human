"""Predict AMAR705 rival delay magnitudes without selecting on sign or follow-up."""
import csv
from hashlib import sha256
from itertools import combinations
import json
from math import asin, cos, dist, pi, radians, sin, tan
from pathlib import Path
from statistics import mean
import sys

DIGEST = '643ed0aeaa9e377c078252b1189a8b84c0e27dd46235c687e91eb02748d4343e'


def geometry(q, lean):
    a, b = radians(lean), radians(125)
    up = (sin(a)*cos(b), sin(a)*sin(b), cos(a))

    def elevation(alt):
        y = alt['y']
        dot = sum(x*u for x, u in zip(y, up)) / dist(y, (0, 0, 0))
        return asin(max(-1., min(1., dot)))

    axes = sorted((elevation(r), r['lag']) for r in q['alts'])
    row = dict(day=q['day'], pairs=0, vertical=0, nonpositive=0,
               earlier_low=0, earlier_high=0, unresolved=0, data=[])
    for (lo, lag_lo), (hi, lag_hi) in combinations(axes, 2):
        row['pairs'] += 1
        signed = (lag_lo-lag_hi)/1000
        if lo == hi or signed == 0:
            row['unresolved'] += 1
        else:
            row['earlier_low' if signed > 0 else 'earlier_high'] += 1
        if abs(lo) == pi/2 or abs(hi) == pi/2:
            row['vertical'] += 1
            continue
        if tan(lo)+tan(hi) <= 0:
            row['nonpositive'] += 1
            continue
        radius = 2*868/(tan(lo)+tan(hi))
        pred = 1000*radius*(1/cos(hi)-1/cos(lo))/1500
        row['data'].append((pred, signed))
    return row


def scores(queries, lean):
    rows = [geometry(q, lean) for q in queries]
    for r in rows:
        if not r['data']:
            continue
        r['mae'] = mean(abs(p-abs(t)) for p, t in r['data'])
        r['signed_mae'] = mean(abs(p-t) for p, t in r['data'])
        donors = [d for d in rows if d is not r and d['day'] == r['day'] and d['data']]
        if donors:
            r['control'] = mean(mean(abs(p-abs(t)) for p, _ in r['data']
                                     for _, t in d['data']) for d in donors)
            r['gain'] = r['control']-r['mae']
    return rows


def avg(rows, k, macro=False):
    if not rows:
        return ''
    values = [r[k] for r in rows]
    if macro:
        values = [mean(r[k] for r in rows if r['day'] == day)
                  for day in sorted({r['day'] for r in rows})]
    return f'{mean(values):.6f}'


def summary(lean, scope, day, rows):
    valid = [r for r in rows if r['data']]
    common = [r for r in rows if 'control' in r]
    out = dict(lean=lean, scope=scope, day=day, queries=len(rows))
    for k in ('pairs', 'vertical', 'nonpositive', 'earlier_low', 'earlier_high', 'unresolved'):
        out[k] = sum(r[k] for r in rows)
    out.update(valid=len(valid), valid_pairs=sum(len(r['data']) for r in valid),
               all_mae=avg(valid, 'mae'), all_signed_mae=avg(valid, 'signed_mae'),
               common=len(common), common_pairs=sum(len(r['data']) for r in common),
               common_days=len({r['day'] for r in common}))
    for k in ('mae', 'signed_mae', 'control', 'gain'):
        out[k] = avg(common, k)
        out['macro_'+k] = avg(common, k, True)
    return out


def digest(queries):
    # Ignore unused follow-up and tolerate floating point drift only in the check.
    records = [[q['day'], q['a'], q['b'], q['t'], q['i'],
                [[r['j'], float(r['lag']), [round(y, 9) or 0. for y in r['y']]]
                 for r in q['alts']]] for q in queries]
    return sha256(json.dumps(records, allow_nan=False).encode()).hexdigest()


def main(path):
    queries = json.loads(path.read_bytes())
    if digest(queries) != DIGEST:
        raise ValueError('Check fork.json version')
    assert len({(q['a'], q['b']) for q in queries}) == len(queries)
    result = []
    for lean in (1.7, 0):
        rows = scores(queries, lean)
        result.append(summary(lean, 'all', 'all', rows))
        for day in sorted({r['day'] for r in rows}):
            result.append(summary(lean, 'held', day, [r for r in rows if r['day'] == day]))
            result.append(summary(lean, 'omit', day, [r for r in rows if r['day'] != day]))
    with Path(__file__).with_name('id-raydelay.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=result[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
