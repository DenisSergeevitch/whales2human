"""Enumerate all missing rows per hidden column with exact rational weights."""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
from runpy import run_path
from statistics import mean

base = run_path(str(Path(__file__).with_name('count.py')))


def choose(graph, i, reciprocal):
    if len(graph[i])!=1:
        return None
    j, = graph[i]
    if reciprocal and any(j in offers for k,offers in graph.items() if k!=i):
        return None
    return j


def challenge(graph,i,reciprocal):
    full = choose(graph,i,reciprocal)
    absent = {k:v-{i} for k,v in graph.items()}
    alone = choose(absent,i,reciprocal)
    issues = []
    for missing in graph.keys()-{i}:
        reduced = absent.copy()
        del reduced[missing]
        issues.append(choose(reduced,i,reciprocal) is not None)
    assert alone is None or all(issues)
    return (full==i,full not in (None,i),full is None,alone is not None,
            F(sum(issues),len(issues)),any(issues))


def collect():
    results = defaultdict(list)
    for date,b,ms,delays in base['snapshots']():
        for h in (1,2,3):
            graph = {}
            for i,delay in enumerate(delays):
                _,pred = base['M']['surface'](b,delay,h,ms,True)
                graph[i] = {j for j,t in enumerate(delays[:,h]) if (abs(pred-t)<=2.5).any()}
            for i in graph:
                results[date].append([challenge(graph,i,flag) for flag in (False,True)])
    return results


def report(rows):
    rates = []
    for name,panel in zip(('row','dual'),zip(*rows)):
        counts = [sum(v) for v in zip(*panel)]
        assert sum(counts[:3])==len(rows)
        rates.append([F(n,len(rows)) for n in counts])
        print(name,len(rows),*counts)
    return rates


if __name__ == '__main__':
    data = collect()
    rates = []
    print('rule queries right wrong withheld hidden uniform_hidden worst_hidden')
    for day in sorted(data):
        print(day)
        rates.append(report(data[day]))
    print('pooled')
    pooled = report(sum(data.values(),[]))
    assert pooled[0][0]==F(642,825) and pooled[0][4]==F(152,825)
    print('equal date rates')
    for name,group in zip(('row','dual'),zip(*rates)):
        print(name,*(f'{float(mean(v)):.9f}' for v in zip(*group)))
    gains = [r[4]-d[4] for r,d in rates]
    for i,day in enumerate(sorted(data)):
        print('uniform gain omitting',day,f'{float(mean(gains[:i]+gains[i+1:])):.9f}')
