"""Post-score date weighting checks. Keep the original decisions and matches."""
import csv
import json
import math
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import optimal
from relink import graph, solve


def weeks(daily, issued):
    monday = lambda d: d-timedelta(days=d.weekday())
    index = sorted(set(map(monday, issued)))
    vals = [[x for d,x in daily.items() if monday(d)==wk] for wk in index]
    draws = np.random.default_rng(2310).integers(len(index),size=(10000,len(index)))
    s,n = np.array([(sum(v),len(v)) for v in vals])[draws].sum(axis=1).T
    return np.percentile(s[n>0]/n[n>0],[2.5,97.5]).tolist(), int(sum(n==0))


def components(adj):
    """Count matchings by direct enumeration within connected components."""
    todo = set(adj)
    while todo:
        group = {min(todo)}
        while True:
            targets = {y for x in group for y in adj[x]}
            enlarged = {x for x in todo if not targets.isdisjoint(adj[x])}
            if enlarged == group:
                break
            group = enlarged
        todo -= group
        keys = sorted(group, key=lambda x: (len(adj[x]),x))

        def count(i,used):
            if i == len(keys):
                return 1
            return sum(count(i+1, used|{y}) for y in adj[keys[i]] if y not in used)

        yield count(0,set())


def run(out):
    edges, first = graph()
    with (out/'decisions.csv').open() as f:
        dates = {(r['deployment'],int(r['B'])):date.fromisoformat(r['date']) for r in csv.DictReader(f)}
    days = defaultdict(list)
    for k,v in first.items():
        days[dates[k]].append(edges[k,v][0])
    daily = {d:mean(x) for d,x in days.items()}
    n = len(daily)
    assert n==46
    high_day = min(days,key=lambda d:(-len(days[d]),d))
    exc = {d:mean(x for t,x in daily.items() if t!=d) for d in days}
    interval,empty = weeks(daily, dates.values())
    stat = dict(date_n=n, dates_better=sum(v>1e-10 for v in daily.values()),
                ties=sum(abs(v)<=1e-10 for v in daily.values()),
                original=mean(daily.values()), interval=interval, empty=empty,
                omit_one=[min(exc.values()),max(exc.values())], largest=str(high_day),
                omit_largest_date=exc[high_day],
                omit_largest_issue=mean(x for d in days if d!=high_day for x in days[d]))
    for label, select in [('one',lambda x:x==1),('two_four',lambda x:2<=x<=4),('five_up',lambda x:x>=5)]:
        sub = [v for v in days.values() if select(len(v))]
        flat = [x for v in sub for x in v]
        stat[label] = [len(sub),len(flat),mean(flat)]
    # Solve weighted matches, once by linear assignment and once by frontier counting.
    adj = defaultdict(dict)
    rows, cols = sorted(first), sorted(set(v for u,v in edges))
    cost = np.full((len(rows),len(cols)), np.inf)
    for (u,v),(g,d,s) in edges.items():
        w = g / len(days[dates[u]])
        adj[u][v] = (w,d,s)
        cost[rows.index(u),cols.index(v)] = w
    lo, hi, near, num = optimal(adj)
    assert abs(solve(cost)[0]-lo)<1e-9
    assert abs(solve(np.where(np.isfinite(cost),-cost,np.inf))[0]+hi)<1e-9
    counts = list(components(adj))
    assert math.prod(counts)==num
    stat.update(link_limits=[lo/n,hi/n], nearest=sum(adj[k][v][0] for k,v in near.items())/n,
                components=len(counts), choices=num)
    def tidy(x):
        if isinstance(x,list):
            return [tidy(v) for v in x]
        return round(float(x),8) if isinstance(x,float) else x
    with (out/'weights.json').open('x') as f:
        print(json.dumps({k:tidy(v) for k,v in stat.items()},indent=2,allow_nan=False),file=f)
    print('Dates',n,'assignments',num)


if __name__=='__main__':
    run(Path(sys.argv[1]))
