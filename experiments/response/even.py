"""Recount dialogue losses from original gaps. Assess an even template."""
import csv
from collections import defaultdict
from decimal import Decimal
from math import log
from pathlib import Path
from statistics import mean
import sys

root, output = map(Path, sys.argv[1:])
for panel, name in [('dev','S01/sperm-whale-dialogues.csv'),('extra','Assayag/roles.csv')]:
    with (root/name).open(encoding='utf-8-sig', newline='') as stream:
        raw = dict(enumerate(csv.DictReader(stream), 2))
    for key in ('span','position'):
        with (output/f'{panel}-{key}.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        groups = defaultdict(list)
        for row in rows:
            values = []
            for field in ('old','recent','cue','target'):
                v = raw[int(row[field+'_id'].split(':')[1])]
                assert row['rec'] == v['REC']
                a, b = Decimal(v['ICI1']), Decimal(v['ICI2'])
                values.append(log(float(a+b)) if key == 'span' else float(a/(a+b)))
            groups[row['rec']].append((row, *values))
        by = defaultdict(list)
        changes = variable = shared = same = n = 0
        for seq in groups.values():
            cues = [x[3] for x in seq]
            for row, old, recent, cue, y in seq:
                def choose(x):
                    return (old-recent)*(2*x-old-recent)>0
                choices = list(map(choose,cues))
                variable += len(set(choices))>1
                changes += choose(cue) != (row['move']=='True')
                n += choose(cue)
                same += choose(cue)==choose(.5)
                shared += choose(cue) and choose(.5)
                r = (recent-y)**2
                h = ((old+recent)/2-y)**2
                by[row['day']].append((r,h,h if choose(cue) else r,
                    h if choose(.5) else r,r+(h-r)*mean(choices),
                    (r-h)*choose(.5)*choose(cue),row['target_id']))
        def summarize(group):
            return [mean(col) for col in list(zip(*group))[:-1]]
        print(panel,key, 'changed',changes,'variable',variable,'moves',n)
        print('repeat average rule even rotation shared-gain',
              [mean(col) for col in zip(*(summarize(g) for g in by.values()))])
        if key == 'position':
            print('same, shared moves',same,shared)
            for day, group in by.items():
                print(day,len(group),*[round(v,8) for v in summarize(group)])
            best = max((x[0]-x[2], x[-1]) for g in by.values() for x in g)
            print('largest raw gain',best)
            print('without it', [mean(col) for col in zip(*(
                summarize([x for x in g if x[-1]!=best[1]]) for g in by.values() if
                any(x[-1]!=best[1] for x in g)))])
