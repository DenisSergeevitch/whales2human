"""Screen pairs within AMAR705 using the first 30 s only."""
from collections import Counter, defaultdict
import csv
from itertools import permutations, product
import json
from math import asin, atan2, cos, degrees, pi, radians, sin
from pathlib import Path
import runpy
import sys
import numpy as np


def axes(groups):
    theta, phi = radians(1.7), radians(125)
    up = np.array([sin(theta)*cos(phi), sin(theta)*sin(phi), cos(theta)])
    for y, _ in groups:
        d = y / np.linalg.norm(y)
        horizontal = d - (d @ up)*up
        norm = np.linalg.norm(horizontal)
        yield asin(np.clip(d @ up, -1, 1)), horizontal/norm if norm >= 1e-12 else None


def interval(lower, higher):
    a, u = lower
    b, v = higher
    if u is None or v is None or a+b <= 0 or degrees(b-a) <= 1.5:
        return None
    az = degrees(atan2(np.linalg.norm(np.cross(u, v)), u @ v))
    if az*cos((a+b)/2) >= 4:
        return None

    def shift(x, delta):
        return max(-pi/2, min(pi/2, x+radians(delta)))

    delays = []
    for i, j in product((-3, 3), repeat=2):
        x, y = shift(a, i), shift(b, j)
        delays.append(2*868/1500*sin((y-x)/2)/cos((x+y)/2))
    return min(delays), max(delays)


def screen(groups, link):
    rays = list(axes(groups))
    edges = dict(edges=[], plus=[], minus=[])
    aligned = 0
    for i, j in permutations(range(len(groups)), 2):
        bounds = interval(rays[i], rays[j])
        if bounds is None:
            continue
        aligned += 1
        low, high = groups[i][1], groups[j][1]
        for name, shift in [('edges', 0), ('plus', 10), ('minus', -10)]:
            times = np.sort((high + shift*1000000) % 30000000)
            hit = link(low, times)
            if hit is not None and hit[1] < 0 and bounds[0] <= -hit[1]/1e6 <= bounds[1]:
                edges[name].append([i, j])
    return edges, aligned


def build(root):
    here = Path(__file__).parent
    m = runpy.run_path(str(here/'id_bandnull_approach.py'))
    beam = runpy.run_path(str(here/'id_landbeam.py'))
    raw = (root/'roster.json').read_bytes()
    assert beam['check_roster'](raw) == beam['DIGEST']
    rows = json.loads(raw)
    tests = beam['score'](rows)
    assert len(tests) == 102
    index = {(r['a'], r['b'], r['t'], r['i']): r['ys'] for r in rows}
    offsets = {(a,b,t):by for t,a,_,b,by in m['windows']()}
    counts = defaultdict(Counter)
    results = []
    for q in tests:
        key = {k:q[k] for k in ('a','b','t','i')}
        a,b,t,i = key.values()
        groups = m['groups'](*m['early'](m['B'], b, offsets[a,b,t]))
        np.testing.assert_allclose([v for v,_ in groups], index[a,b,t,i], atol=1e-9, rtol=0)
        edges, aligned = screen(groups, m['link'])
        results.append({**key, **edges})
        c = counts[q['day']]
        n = len(groups)
        c.update(queries=1, groups=n, pairs=n*(n-1)//2, aligned=aligned)
        for name, pairs in edges.items():
            source = {x for x,y in pairs}
            target = {y for x,y in pairs}
            c[name] += len(pairs)
            c[name+'_queries'] += bool(pairs)
            c[name+'_lower'] += len(source)
            c[name+'_higher'] += len(target)
            c[name+'_both'] += len(source & target)
    return results, counts


if __name__ == '__main__':
    root = Path(sys.argv[1])
    results, counts = build(root)
    (root/'screen.json').write_text(json.dumps(results, allow_nan=False))
    total = Counter()
    for c in counts.values():
        total.update(c)
    with Path(__file__).with_name('id-landscreen.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['day', *total])
        for day,c in [('all',total), *sorted(counts.items())]:
            out.writerow([day, *(c[k] for k in total)])
