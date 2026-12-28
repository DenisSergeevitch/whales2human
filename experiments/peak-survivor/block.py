"""Descriptive sign symmetry under two explicit groupings of repeated events."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import csv
import runpy

HERE = Path(__file__).resolve().parent
transfer = runpy.run_path(str(HERE/'transfer.py'))


def tail(gains):
    counts = {F(0):1}
    for g in gains:
        nxt = Counter()
        for x,n in counts.items():
            nxt[x+g] += n
            nxt[x-g] += n
        counts = nxt
    total = sum(counts.values())
    assert total==2**len(gains)
    return sum(n for x,n in counts.items() if x>=sum(gains)),total


def evaluate(rows,key):
    groups = defaultdict(lambda:defaultdict(list))
    for r in rows:
        if r['n']==1 and r['past'] is not None:
            groups[key(r)][r['event']].append(tuple(F(int(r[m]==r['hit'])) for m in ('past','remote')))
    def score(events,j):
        return mean(mean(pair[j] for pair in v) for v in events.values())
    past,remote = [[score(events,j) for events in groups.values()] for j in (0,1)]
    num,den = tail([x-y for x,y in zip(past,remote)])
    sizes = [sum(map(len,g.values())) for g in groups.values()]
    hits = [sum(p[0] for v in g.values() for p in v) for g in groups.values()]
    pooled = [(sum(hits)-h)/(sum(sizes)-n) for h,n in zip(hits,sizes)]
    omitted = [(sum(past)-s)/(len(past)-1) for s in past]
    return [len(groups),max(sizes),*(f'{float(x):.6f}' for x in
            (mean(past),mean(remote),min(omitted),max(omitted),min(pooled),max(pooled))),num,den]


if __name__ == '__main__':
    data = transfer['panels']()
    with (HERE/'block.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('panel grouping groups max_size past remote omit_min omit_max pooled_omit_min pooled_omit_max at_least flips'.split())
        for name in ('new_block','new_night'):
            for group,key in [('block',lambda r:r['minute']//600),('evening',lambda r:r['night'])]:
                out.writerow([name,group,*evaluate(data[name],key)])
