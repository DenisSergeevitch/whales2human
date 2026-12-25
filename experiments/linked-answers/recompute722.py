"""Post hoc #722 counterexamples. Synthetic changes, never forecast validation.
Run with python3 -IB recompute722.py /path/to/stale_gap.py S01.csv.
"""
import csv
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import mean, median
from types import SimpleNamespace


def flags_after(data, changes):
    # Recompute cross-view flags, including tags outside the primary panels.
    groups = defaultdict(list)
    with data.open(newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            gaps = changes.get(i) or tuple(Decimal(row[f'ICI{k}'] or '0')*1000
                                            for k in range(1, int(row['nClicks'])))
            if gaps and min(gaps)>0:
                groups[row['REC'][2:5],len(gaps)].append((i,row['REC'][:6],gaps))
    flags = set()
    for seq in groups.values():
        for (i,t,g), (j,u,h) in combinations(seq,2):
            if t!=u and all(abs(x-y)<=2 for x,y in zip(g,h)):
                flags.update((i,j))
    return flags


def counterexample(m, data, table, old_flags, tags, number):
    original = m.sample(table, old_flags, tags)
    marks = {r.line: r for seq in table.values() for r in seq}
    # Rank by potential lift against always-latest on the original forecasts.
    cases = [c for seq in original.values() for c in seq]
    counts = Counter(c.rec[:6] for c in cases)
    rank = []
    for c in cases:
        if c.long:
            i = c.lines[-1]
            y, z = marks[i].first, marks[c.lines[-2]].first
            p = median(marks[j].first for j in c.lines[:-1])
            lift = (abs(z-p)-abs(z-y)+abs(p-y))/counts[c.rec[:6]]
            rank.append((lift,i,p))
    changes = {}
    for _, i, new in sorted(rank,reverse=True)[:number]:
        before = marks[i].gaps
        k = len(before)-1
        q, r = divmod(int((sum(before)-new)*10000), k)
        after = (new, *(Decimal(q+(j<r))/10000 for j in range(k)))
        assert min(after)>=15 and sum(after)==sum(before)
        changes[i] = after
        print('edit', i, before[0], new, 'min', min(after))
    flags = flags_after(data,changes)
    assert flags == old_flags
    updated = {k:[r._replace(gaps=changes.get(r.line,r.gaps)) for r in seq] for k,seq in table.items()}
    new = m.sample(updated, flags, tags)
    assert {k:[c.lines for c in seq] for k,seq in new.items()} == {
        k:[c.lines for c in seq] for k,seq in original.items()}
    out = defaultdict(list)
    n = 0
    support = Counter()
    for seq in new.values():
        share = mean(c.long for c in seq)
        for c in seq:
            n += int(c.lines[-2] in changes)
            support[c.long] += 1
            if c.spread:
                support[c.long,'disagree'] += 1
            loss = m.losses(c,share)
            out[c.rec[:6]].append([x-loss[0] for x in loss[1:]])
    assert len(out)>=3 and all(support[b]>=30 and support[b,'disagree']>=5 for b in (False,True))
    days = [m.avg(out[d]) for d in tags]
    omit = [mean(row[0] for j,row in enumerate(days) if j!=i) for i in range(len(days))]
    print('windows, changed latest forecasts, gains',sum(map(len,out.values())), n, *m.avg(days))
    print('min omit',min(omit),tags[omit.index(min(omit))], 'support',support)


if __name__ == '__main__':
    source, data = map(Path, sys.argv[1:])
    if hashlib.sha256(source.read_bytes()).hexdigest() != (
            'd40d12076745f2ed0c522d3e7f199d1765f63c42a6afaa49777d4df92a4e63a6'):
        raise ValueError('Expected stale_gap.py at #722 revision 0ad7a994')
    module = SimpleNamespace(**runpy.run_path(str(source)))
    table, flags = module.load(data)
    for block, n in [(module.EARLY,4), (module.EARLY,5), (module.LATE,1)]:
        counterexample(module,data,table,flags,block,n)
