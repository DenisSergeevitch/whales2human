"""Freeze all competing early timing links before opening the next half."""
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import runpy
import sys
import numpy as np


def matches(a, b, lag):
    i = j = n = 0
    while i < len(a) and j < len(b):
        err = a[i] - b[j] - lag
        if abs(err) <= 15000:
            i += 1
            j += 1
            n += 1
        elif err < 0:
            i += 1
        else:
            j += 1
    return n


def freeze(m):
    chosen = {}
    days = set()
    for t, a, ax, b, by in sorted(m['windows']()):
        day = datetime.fromtimestamp(t, timezone.utc).date().isoformat()
        if day >= '2019-11-05':
            continue
        days.add(day)
        if (a, b) in chosen:
            continue
        left = m['groups'](*m['early'](m['A'], a, ax))
        right = m['groups'](*m['early'](m['B'], b, by))
        for i, (x, ta) in enumerate(left):
            alts = []
            for j, (y, tb) in enumerate(right):
                edge = m['link'](ta, tb)
                if edge is not None:
                    lag = float(edge[1])
                    alts.append(dict(j=j, y=y.tolist(), lag=lag, n=matches(ta, tb, lag)))
            if len(alts) >= 2:
                row = dict(day=day, a=a, b=b, t=t, i=i, x=x.tolist(), alts=alts)
                chosen[a, b] = row, ax, by, np.stack([v for v, _ in left]), np.stack([v for v, _ in right])
                break
    return chosen, sorted(days)


def follow(m, assign, chosen):
    for row, ax, by, left, right in chosen.values():
        a = assign(*m['early'](m['A'], row['a'], ax+30), left)[row['i']]
        candidates = assign(*m['early'](m['B'], row['b'], by+30), right)
        for alt in row['alts']:
            b = candidates[alt['j']]
            alt.update(na=len(a), nb=len(b))
            for key, offset in [('hits', 0), ('plus', 10), ('minus', -10)]:
                shifted = np.sort((b + offset*1000000) % 30000000)
                alt[key] = matches(a, shifted, alt['lag'])
        yield row


def summary(day, rows):
    counts = [sum(min(h['na'], h['nb']) >= 6 for h in r['alts']) for r in rows]
    sizes = [len(r['alts']) for r in rows]
    out = dict(day=day, queries=len(rows), hypotheses=sum(sizes), supported=sum(counts),
               any_supported=sum(n > 0 for n in counts), multi_supported=sum(n >= 2 for n in counts),
               all_supported=sum(n == k for n, k in zip(counts, sizes)))
    for key in ('hits', 'plus', 'minus'):
        n = [sum(h[key] >= 6 for h in r['alts']) for r in rows]
        out[key] = sum(n)
        out[key+'_zero'] = n.count(0)
        out[key+'_one'] = n.count(1)
        out[key+'_multi'] = sum(k >= 2 for k in n)
    return out


if __name__ == '__main__':
    folder = Path(__file__).parent
    helper = runpy.run_path(str(folder / 'id_bandnull_approach.py'))
    assign = runpy.run_path(str(folder / 'id_landholdtime.py'))['assign']
    chosen, days = freeze(helper)
    rows = list(follow(helper, assign, chosen))
    (Path(sys.argv[1]) / 'fork.json').write_text(json.dumps(rows, allow_nan=False))
    result = [summary('all', rows)]
    for day in days:
        result.append(summary(day, [r for r in rows if r['day'] == day]))
    with (folder / 'id-landfork.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=result[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)
