"""Signed reflection diagnostic. The observed lag is A minus B, in microseconds."""
from collections import defaultdict
import csv
from itertools import combinations, product
import json
from math import asin, atan2, cos, degrees, pi, radians, sin
from pathlib import Path
from statistics import median
import sys
import runpy
import numpy as np


def delay(a, b):
    return 2*868/1.5 * sin((b-a)/2)/cos((a+b)/2)  # ms


def measure(y):
    d = np.asarray(y, dtype=float)
    d /= np.linalg.norm(d)
    elevation = asin(np.clip(d @ vertical, -1, 1))
    horizontal = d - (d @ vertical)*vertical
    return elevation, horizontal / np.linalg.norm(horizontal)


theta, phi = radians(1.7), radians(125)
vertical = np.array([sin(theta)*cos(phi), sin(theta)*sin(phi), cos(theta)])
rows = json.loads((Path(sys.argv[1])/'fork.json').read_text())
here = Path(__file__).parent
frame = runpy.run_path(str(here/'id_rayframe.py'))
m = runpy.run_path(str(here/'id_bandnull_approach.py'))
offsets = {(a,b,t):by for t,a,_,b,by in m['windows']()}
strata = defaultdict(lambda: defaultdict(list))
data = defaultdict(list)
for row in rows:
    start = offsets[row['a'],row['b'],row['t']]
    groups, flags, _, _ = frame['marks'](m, Path(sys.argv[1]), row['b'], start)
    marked = {j for j, (_,times) in enumerate(groups) if any(flags[k] != {0} for k in times)}
    query = []
    sub = defaultdict(list)
    for first, last in combinations(sorted(row['alts'], key=lambda r: -r['lag']), 2):
        a, u = measure(first['y'])
        b, v = measure(last['y'])
        observed = (first['lag']-last['lag'])/1000
        assert a+b > 0 and observed > 0
        bearing = degrees(atan2(np.linalg.norm(np.cross(u, v)), u @ v))
        aligned = degrees(b-a) > 1.5 and bearing*cos((a+b)/2) < 4.
        ordered = b > a
        corners = [delay(max(-pi/2, min(pi/2, a+i)), max(-pi/2, min(pi/2, b+j)))
                   for i, j in product([radians(-3), radians(3)], repeat=2)]
        inside = ordered and min(corners) <= observed <= max(corners)
        query.append((observed, abs(delay(a,b)), ordered, aligned, inside))
        kind = 'flagged' if marked.intersection((first['j'],last['j'])) else 'clear'
        sub[kind].append((abs(delay(a,b)), observed, inside and aligned))
    for k, v in sub.items():
        strata[k][row['day']].append(v)
    data[row['day']].append(query)

daily = {}
for d, queries in sorted(data.items()):
    baseline = median(z[0] for day, group in data.items() if day != d for q in group for z in q)
    errors = []
    counts = np.zeros(5, dtype=int)
    for query in queries:
        pairs = []
        for obs, model, ordered, aligned, inside in query:
            counts += [1, ordered, aligned, inside, inside and aligned]
            pairs.append([abs(obs-model), abs(obs-baseline)])
        errors.append(np.mean(pairs, axis=0))
    daily[d] = np.mean(errors, axis=0), len(queries), counts, baseline

with Path(__file__).with_name('id-raypath.csv').open('w', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow('dates queries pairs ordered aligned inside joint median_ms model_mae_ms median_mae_ms gain_ms'.split())
    def emit(name, keys):
        group = [daily[k] for k in keys]
        m, c = np.mean([r[0] for r in group], axis=0)
        out.writerow([name, sum(r[1] for r in group), *sum(r[2] for r in group),
                      f'{group[0][3]:.6f}' if len(group)==1 else '',
                      *(f'{x:.6f}' for x in (m,c,c-m))])
    emit('all', daily)
    for d in daily:
        emit(d, [d])
        emit('omit-'+d, [day for day in daily if day != d])

with (here/'id-raypath-flags.csv').open('w', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow('stratum dates queries pairs joint comparable_dates comparable_queries model_mae_ms reassigned_mae_ms'.split())
    for name, days in sorted(strata.items()):
        qs = [q for queries in days.values() for q in queries]
        scores = []
        n = 0
        for queries in days.values():
            if len(queries) < 2:
                continue
            n += len(queries)
            per_query = []
            for i, q in enumerate(queries):
                direct = np.mean([abs(pred-obs) for pred,obs,_ in q])
                control = np.mean([np.mean([abs(pred-alt) for pred,_,_ in q for _,alt,_ in donor])
                                   for j,donor in enumerate(queries) if j != i])
                per_query.append((direct, control))
            scores.append(np.mean(per_query, axis=0))
        out.writerow([name,len(days),len(qs),sum(map(len,qs)),sum(z[2] for q in qs for z in q),
                      len(scores),n,*(f'{x:.6f}' for x in np.mean(scores, axis=0))])
