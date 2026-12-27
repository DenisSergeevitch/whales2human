"""Recount all bounds by a sorted incremental distance sweep."""
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import csv

here = Path(__file__).resolve().parent
def read(k):
    with (here/f'id-sourcefrontier-{k}.csv').open() as f:
        return list(csv.DictReader(f))

data = read('distances')
checks = read('summary')
for r in checks:
    events = defaultdict(list)
    batches = {'cap','repeat'} if r['batch']=='joint' else {r['batch']}
    for z in data:
        if (z['batch'] in batches and z['mode']==r['mode'] and z['day']!=r['drop_day']
            and int(z['valid'])>=int(r['cutoff'])):
            events[Decimal(z['distance'])].append(((z['batch'],z['tag']),int(z['correct']),z['status']))
    size = defaultdict(int)
    hit = defaultdict(int)
    bad = false = absent = good = 0
    bounds = [0,0,0]
    for distance in sorted(events):
        for k,v,status in events[distance]:
            if size[k]==1:
                good -= hit[k]
                bad -= 1-hit[k]
            else:
                good += v*(size[k]==0)
                bad += (1-v)*(size[k]==0)
            size[k]+=1
            hit[k]+=v
            absent += status!='return'
            false += 1-v
        for j,count in enumerate((bad,absent,false)):
            if not count:
                bounds[j] = max(bounds[j],good)
    assert bounds==[int(r[k+'_max']) for k in ('wrong','absent','false_lists')]
print('verified',len(checks))
