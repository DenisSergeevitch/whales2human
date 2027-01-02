"""Rebuild the comparison with a second search and integer augmenting paths."""
import ast
import csv
import gzip
import io
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gulf_inputs import inputs


def load(tables, name):
    with io.StringIO(gzip.decompress(tables.read(name)).decode()) as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            if r.get('marked') == '1':
                continue
            r['x'] = np.array([float(v) for v in list(r.values())[-8:]])
            r['t'] = float(r['clock'])
            r['date'] = int(r['t'] / 86400)
            r['line'] = line
            yield r


def rebuild(tables):
    q = list(load(tables, 'call'))
    p = list(load(tables, 'pool'))
    # Invert full-rank centered scatter. Residualize with a QR factorization.
    x = np.stack([r['x'] for r in p])
    xc = x-x.mean(axis=0)
    w = np.linalg.inv(xc.T @ xc)*(len(p)-1)
    sites = sorted({r['place'] for r in p})
    design = np.array([[*r['x'], *[r['place'] == s for s in sites]] for r in p+q])
    u, v = np.linalg.qr(design[:len(p)])
    estimates = design @ np.linalg.solve(v, u.T @ [float(r['after']) for r in p])
    for r, f in zip(p+q, estimates):
        r['y'] = float(r['after'])
        r['e'] = r['y'] - f
    for group, size, dates, expected in tables.panels:
        graph, averages = {}, []
        for a in q:
            if a['kind'] != group or (group == 'old' and int(a['ascent']) == 0):
                continue
            byblock = {}
            for b in p:
                if (a['place'], a['ascent']) != (b['place'], b['ascent']) or a['date'] == b['date']:
                    continue
                dt = a['t']-b['t']
                if abs((dt/3600+12) % 24 - 12) > 4:
                    continue
                if abs((dt/86400+182.625) % 365.25 - 182.625) > 60:
                    continue
                dx = a['x']-b['x']
                item = (float(dx @ w @ dx), b['line'], b)
                if b['block'] not in byblock or item < byblock[b['block']]:
                    byblock[b['block']] = item
            candidates = sorted(byblock.values())[:8]
            if len(candidates) < 5:
                continue
            edges = [(b['date'], int(b['block']), j, round(d*1e8),
                      round((a['y']-b['y'])*1e8), round((a['e']-b['e'])*1e8))
                     for d, j, b in candidates]
            graph[a['line']] = (a['date'], edges)
            averages.append(np.mean([e[4:] for e in edges], axis=0))
        assert len(graph) == size and len({day for day, _ in graph.values()}) == dates
        assert abs(np.mean(averages, axis=0)[1]/1e8 - expected) <= .001
        print(group, len(graph), 'parent raw / adjusted',
              *(f'{x/1e8:.6f}' for x in np.mean(averages, axis=0)))
        yield group, graph


def flow(edges, field, metric, capacity):
    # Residual graph. Negative edge costs allowed. Augment a shortest
    # source-to-sink path until none is left. Parallel edges retained.
    adj = {}

    def add(a, b, cost, n):
        x, y = [b, cost, n], [a, -cost, 0]
        x.append(y)
        y.append(x)
        adj.setdefault(a, []).append(x)
        adj.setdefault(b, []).append(y)

    right = set()
    for i, candidates in edges.items():
        add('s', ('q', i), 0, capacity)
        for e in candidates:
            resource = ('p', e[field])
            add(('q', i), resource, e[abs(metric)]*(1 if metric > 0 else -1), 1)
            right.add(resource)
    for k in right:
        add(k, 't', 0, 1)
    value = sent = 0
    while True:
        dist, parent, todo, pending = {'s': 0}, {}, deque(['s']), {'s'}
        while todo:
            a = todo.popleft()
            pending.remove(a)
            for edge in adj[a]:
                b, cost, cap, _ = edge
                new = dist[a]+cost
                if cap and (b not in dist or new < dist[b]):
                    dist[b], parent[b] = new, (a, edge)
                    if b not in pending:
                        pending.add(b)
                        todo.append(b)
        if 't' not in dist:
            return sent, value
        k = 't'
        while k != 's':
            k, e = parent[k]
            e[2] -= 1
            e[-1][2] += 1
        sent += 1
        value += dist['t']


def certificate(tables, name, edges, reference):
    # Recount the reversal and verify a lower bound without the optimizer.
    text = tables.report('changes')
    k = text.index(name)
    numbers, labels = text[k+1].split(': ', 1)[1].split(' {')
    bound, fee = map(int, numbers.split())
    prices = ast.literal_eval('{' + labels)
    assert fee >= 0 and min(prices.values(), default=0) >= 0
    n = int(text[k+2].split(': ')[1].split()[0])
    changed = dict(reference)
    for row in text[k+5:k+5+n]:
        i, old, new, gain = map(int, row.split())
        assert reference[i][2] == old != new
        changed[i], = [e for e in edges[i] if e[2] == new]
        assert reference[i][4]-changed[i][4] == gain*1000
    assert len({e[0] for e in changed.values()}) == len(edges)
    assert sum(changed[i][2] != reference[i][2] for i in reference) == n
    start, _, witness = map(int, text[k+3].split(': ')[1].split())
    assert sum(e[4] for e in reference.values()) == start*1000 > 0
    assert sum(e[4] for e in changed.values()) == witness*1000 <= 0
    assert all(e[4] % 1000 == 0 for pool in edges.values() for e in pool)
    low = sum(min(e[4]//1000 + prices.get(e[0], 0) + fee*(e[2] != reference[i][2])
                  for e in pool) for i, pool in edges.items())
    assert low - fee*(n-1) - sum(prices.values()) == bound > 0
    print(name, 'replacement witness and certificate checked:', n, bound)


def main():
    tables = inputs()
    report = tables.report('result')
    panels = []
    for name, graph in rebuild(tables):
        banned = {day for day, _ in graph.values()}
        for field, ban in [(0, banned), (1, banned), (0, set())]:
            prefix = name + (' block' if field else ' day') + (' ban ' if ban else ' open ')
            idx = next(i for i, line in enumerate(report) if line.startswith(prefix))
            expected = report[idx].split()[3:]
            edges = {i: [e for e in es if e[0] not in ban] for i, (_, es) in graph.items()}
            n5, _ = flow(edges, field, 3, 5)
            assert n5 == int(report[idx-1].split('slots ')[1].split()[0])
            for m, col, pos in [(3, 1, 1), (4, 2, 3), (-4, 3, 4), (5, 4, 5), (-5, 5, 6)]:
                count, cost = flow(edges, field, m, 1)
                assert count == int(expected[0])
                if m != 3:
                    mean = cost*(1 if m > 0 else -1)/count/1e8
                    assert abs(mean-float(expected[pos])) < 5.01e-7
                if not field and ban:
                    ids, actual, matched = set(), 0, {}
                    for line in report[idx+2:idx+2+len(edges)]:
                        fields = line.split()
                        if fields[col] == '-':
                            continue
                        i = int(fields[0])
                        edge, = [e for e in edges[i] if e[2] == int(fields[col])]
                        ids.add(edge[0])
                        actual += edge[abs(m)]
                        matched[i] = edge
                    assert len(ids) == len(matched) == count
                    assert abs(actual-cost*(1 if m > 0 else -1)) <= 1  # independent floating point
                    if m == 3:
                        certificate(tables, name, edges, matched)
                        panels.append((banned, ids, {e[2] for e in matched.values()}))
                        for j in [1, 2]:
                            assert abs(sum(e[3+j] for e in matched.values())/count/1e8 -
                                       float(expected[j])) < 5.01e-7
            print(prefix, count, 'matched,', n5, 'slots. Endpoints checked.')
    print('Shared case dates, nearest control dates, control lines:',
          *(len(a & b) for a, b in zip(*panels)))


if __name__ == '__main__':
    main()
