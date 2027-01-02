"""Count each unordered pair of held views once at each peer screen."""
from collections import Counter
import csv
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
blind = runpy.run_path(str(HERE/'blind.py'))
old = blind['M']


def compatible(x, y, offset, split):
    # The minimax lag is the midrange within a group, clipped to bounds.
    # Work in doubled microseconds so half-integer optima are exact.
    for group in split:
        d = [y[k] - offset - x[k] for k in group]
        twice = min(600000, max(-600000, min(d) + max(d)))
        if any(abs(2*v - twice) > 6000 for v in d):
            return False
    return True


def select(views, clocks, method):
    edges = [set(), set(), set()]
    for i, x in enumerate(views):
        if method not in x['issued']:
            continue
        proposed = x['offers'][method][1]
        options = [j for j, y in enumerate(views)
                   if (x['tag'], y['tag']) in clocks and len(x['t']) == len(y['t'])
                   and compatible(x['t'], y['t'], clocks[x['tag'], y['tag']], proposed)]
        if len(options) != 1:
            continue
        j = options[0]
        edges[0].add((i,j))
        if method in views[j]['issued']:
            edges[1].add((i,j))
            if proposed == views[j]['offers'][method][1]:
                edges[2].add((i,j))
    return edges


def summarize(views, day, method, stage, edges):
    directed = [(i,j) for i,j in edges if day in ('all', views[i]['tag'][:-1])]
    unique = Counter(tuple(sorted(edge)) for edge in directed)
    right = lambda i: method in views[i]['right']
    n = sum(right(i) for i,j in directed)
    counts = Counter()
    for (i,j), multiplicity in unique.items():
        direction = 'reciprocal' if multiplicity == 2 else 'one_way'
        if not all(method in views[k]['issued'] for k in (i,j)):
            status = 'silent_peer'
        else:
            status = ('both_wrong','conflict','both_exact')[right(i)+right(j)]
        counts[direction, status] += 1
    row = dict(day=day, method=method, stage=stage, directed=len(directed),
               exact=n, wrong=len(directed)-n, edges=len(unique),
               endpoints=len({k for edge in unique for k in edge}))
    for d in ('reciprocal','one_way'):
        row[d] = sum(v for (key,_), v in counts.items() if key == d)
        for label in ('both_exact','conflict','both_wrong','silent_peer'):
            row[d+'_'+label] = counts[d,label]
    assert 2*row['reciprocal'] + row['one_way'] == len(directed)
    return row


def main(path):
    views = [v for v in blind['evaluate'](path) if v['role'] == 'held']
    assert len(views) == 670
    _, rows, _ = old['load'](path)
    clocks = {}
    for a,b in old['HELD']:
        delta = round(old['offset'](rows,a,b)[0] * 1000000)
        clocks[a,b], clocks[b,a] = delta, -delta
    days = ['all'] + sorted({v['tag'][:-1] for v in views})
    output = [summarize(views, d, m, s, edges)
              for m in ('gap','timing','pulse')
              for s, edges in zip(('time','dual','agree'), select(views, clocks, m))
              for d in days]
    with (HERE/'ppair.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
