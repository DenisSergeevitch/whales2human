"""Reweight held decisions by repeated coverage without changing decisions."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent


def grouped(path, views):
    old = runpy.run_path(str(HERE.parent/'hear-overlap-crossview/run.py'))
    _, rows, _ = old['load'](path)
    clock = {}
    for a, b in old['HELD']:
        delta = old['offset'](rows, a, b)[0]
        clock[a], clock[b] = (delta, 0) if a.startswith('sw078') else (0, -delta)
    starts = {}
    for tag in clock:
        for cluster in old['clusters'](rows, tag):
            t = float(cluster['t'][0])
            starts[tag, round(t*1e6)] = t + clock[tag]
    days = defaultdict(list)
    for v in views:
        if v['role'] == 'held' and v['confirmed']:
            assert v['right'] <= v['issued'] <= v['supported']
            t = starts.pop((v['tag'], v['t'][0]))
            days[v['tag'][:-1]].append(dict(v, start=t))
    counts = Counter(v['kind'] for items in days.values() for v in items)
    assert counts == dict(single=217, sequential=30, overlapping=13)
    for day, items in sorted(days.items()):
        labels = list(range(len(items)))
        for i, j in combinations(range(len(items)), 2):
            x, y = items[i], items[j]
            if x['tag'] != y['tag'] and abs(x['start'] - y['start']) <= .3:
                left, right = labels[i], labels[j]
                labels = [left if z == right else z for z in labels]
        yield day, [[v for v, label in zip(items, labels) if label == k]
                    for k in sorted(set(labels))]


def summary(day, groups, rule):
    def tally(g):
        return len(g), sum(rule in v['issued'] for v in g), sum(rule in v['right'] for v in g)
    counts = [tally(g) for g in groups]
    issue = sum(Fraction(i,n) for n,i,r in counts)
    exact = sum(Fraction(r,n) for n,i,r in counts)
    return dict(day=day, rule=rule, views=sum(map(len, groups)), groups=len(groups),
                repeat=sum(len(g)>1 for g in groups),
                mixed=sum(len({v['kind'] for v in g})>1 for g in groups),
                repeat_tag=sum(len({v['tag'] for v in g}) < len(g) for g in groups),
                wide=sum(max(v['start'] for v in g)-min(v['start'] for v in g)>.3 for g in groups),
                overlap_groups=sum(any(v['kind']=='overlapping' for v in g) for g in groups),
                issued=sum(i for n,i,r in counts), right=sum(r for n,i,r in counts),
                weighted_issued=str(issue), weighted_right=str(exact),
                weighted_ratio=f'{float(exact/issue):.6f}' if issue else '',
                any_issued=sum(i>0 for n,i,r in counts), any_wrong=sum(i>r for n,i,r in counts),
                hold_conflict=sum(0<i<n for n,i,r in counts),
                reference_conflict=sum(len({v['truth'] for v in g})>1 for g in groups),
                partition_conflict=sum(len({v['offers'][rule][1] for v in g if rule in v['issued']})>1
                                       for g in groups),
                verdict_conflict=sum(0<r<i for n,i,r in counts),
                min_right=sum(0<i==r for n,i,r in counts), max_right=sum(r>0 for n,i,r in counts))


if __name__ == '__main__':
    path = Path(sys.argv[1])
    driver = Path(sys.argv[2]) if len(sys.argv)>2 else HERE/'blind.py'
    sys.path.insert(0, str(driver.parent))
    data = dict(grouped(path, runpy.run_path(str(driver))['evaluate'](path)))
    data['all'] = [g for groups in data.values() for g in groups]
    rows = [summary(day, groups, rule) for day, groups in data.items()
            for rule in ('timing','pulse','count','gap')]
    with (HERE/'bviews.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
