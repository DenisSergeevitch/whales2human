"""Second lower certificate via relocation, with a separate input reader."""

from collections import Counter
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from fractions import Fraction as Q
from itertools import pairwise
from math import ceil
from pathlib import Path

from geometry import Group, Slot
from solver import Solver, SCALE


@dataclass
class Label:
    role: int


def original_runs(path, tools, reduced):
    # The main reader already checked both hashes. Start again from the CSVs.
    tagmap = {}
    with open(Path(tools)/'encounters.csv', encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            v = [k.split(':')[-1] for k in r['views'].split() if k.startswith('S19A:')]
            if v:
                tagmap[r['date']] = 'sw'+v[0]
    table = {tag: [] for tag in tagmap.values()}
    with open(path, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            if r['Tag'] in table:
                table[r['Tag']].append((D(r['TsTo']), r['REC'], r['Focal']))
    dates = {}
    for d, tag in sorted(tagmap.items()):
        entries = sorted(table[tag])
        seen = Counter(t for t, rec, x in entries)
        dates[d] = []
        prev = None
        for t, rec, x in entries:
            if seen[t] != 1 or not x or D(x) not in (0, 1):
                prev = None
                continue
            if prev != rec:
                dates[d].append([])
            dates[d][-1].append((Q(t), int(D(x))))
            prev = rec
    assert len(dates) == 14
    if reduced:
        key = max(dates, key=lambda d: sum(map(len, dates[d])))
        del dates[key]
    return [run for runs in dates.values() for run in runs]


def by_relocation(runs, budget, limit):
    """Allow an imaginary internal slot for a lone mark. See proof.md."""
    graph = []
    for run in runs:
        n = len(run)
        h = [ceil((y[0]-x[0])/10)-1 for x, y in pairwise(run)]
        cuts = [0]+[k+1 for k, need in enumerate(h) if need]+[n]
        base = len(graph)
        for i, a in enumerate(cuts[:-1]):
            paths = []
            for j in range(i+1, len(cuts)):
                b = cuts[j]
                demand = h[a:b-1]
                if sum(demand) > budget:
                    break
                x = [bit for t, bit in run[a:b]]
                slots = [Slot(x[0], 1, 0, budget if a else limit, 0)]
                for (u, v), k in zip(pairwise(x), demand):
                    slots.append(Slot(u if u == v else None, 2, k, budget, 0))
                if len(x) == 1:
                    slots.append(Slot(x[0], 2, 0, budget, 0))
                slots.append(Slot(x[-1], 1, 0, budget if b < n else limit, 0))
                paths.append(Group(0, tuple(map(Label, x)), tuple(slots), Q(0), base+j))
            graph.append(paths)
    optimizer = Solver(graph, budget)
    row = optimizer.solve()[0]
    # Even granting wholly hidden blocks -0.5 per addition, ignoring switches.
    return min(Q(int(row[k])-len(graph), SCALE)-Q(budget-k, 2) for k in range(budget+1))
