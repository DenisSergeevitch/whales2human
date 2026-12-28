"""Matrix audit of competing delays. Prints aggregates only."""
from collections import defaultdict
from itertools import permutations
import json
from pathlib import Path
import runpy
import sys
import numpy as np


def cells(delta, lag):
    h = np.abs(delta - lag) <= 15000
    assert (h.sum(axis=0) <= 1).all() and (h.sum(axis=1) <= 1).all()
    return h


def compare(m, assign, rows):
    offsets = {(a,b,t): (ax,by) for t,a,ax,b,by in m['windows']()}
    for r in rows:
        key = r['a'], r['b'], r['t']
        groups, late = [], []
        for dev, stamp, s in zip((m['A'], m['B']), key[:2], offsets[key]):
            g = m['groups'](*m['early'](dev, stamp, s))
            groups.append(g)
            late.append(assign(*m['early'](dev, stamp, s+30), np.stack([u for u,_ in g])))
        x = late[0][r['i']]
        for i,j in permutations(r['alts'], 2):
            y, z = late[1][i['j']], late[1][j['j']]
            assert (len(x),len(y),len(z)) == (i['na'],i['nb'],j['nb'])
            assert m['link'](groups[0][r['i']][1], groups[1][i['j']][1])[1] == i['lag']
            delta = x[:, None] - y
            p, q = (cells(delta, h['lag']) for h in (i,j))
            assert p.sum() == i['hits']
            own, swap = p.sum() >= 6, q.sum() >= 6
            shared = [(p & q).any(), (p.any(1) & q.any(1)).any(), (p.any(0) & q.any(0)).any()]
            value = [own, swap, own and not swap, swap and not own, own and swap,
                     not (own or swap), *shared]
            yield 'all',r['day'],key,value
            if min(len(x), len(y), len(z)) >= 6:
                yield 'supported',r['day'],key,value
                if abs(i['lag'] - j['lag']) > 30000:
                    assert not shared[0]
                    yield 'disjoint',r['day'],key,value


def report(panel, dates):
    print(panel, 'date queries pairs own swap own_only swap_only both neither difference')
    means, values = [], []
    for day, groups in sorted(dates.items()):
        avg = np.mean([np.mean(group, axis=0) for group in groups.values()], axis=0)
        means.append(avg[:6])
        print(day, len(groups), sum(map(len,groups.values())), avg[:6].round(8), avg[0]-avg[1])
        values.extend(v for group in groups.values() for v in group)
    d = np.subtract(*np.array(means).T[:2])
    omit = (d.sum()-d)/(len(d)-1)
    print('queries pairs', sum(map(len, dates.values())), len(values))
    print('raw counts incl shared pair, A, B', np.sum(values, axis=0))
    print('macro', np.mean(means,axis=0), d.mean(), 'omission', min(omit), max(omit))


if __name__ == '__main__':
    folder = Path(__file__).parent
    helper = runpy.run_path(str(folder / 'id_bandnull_approach.py'))
    assign = runpy.run_path(str(folder / 'id_landholdtime.py'))['assign']
    rows = json.loads((Path(sys.argv[1]) / 'fork.json').read_text())
    panels = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for panel, day, key, value in compare(helper, assign, rows):
        panels[panel][day][key].append(value)
    for panel, dates in panels.items():
        report(panel, dates)
