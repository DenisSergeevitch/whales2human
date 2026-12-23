"""Audit whether the next B onset was well projected before A entered."""
from collections import defaultdict
from decimal import Decimal
from statistics import median,mean
import csv,sys
from pathlib import Path
src=Path(sys.argv[1])
with (src/'records.csv').open() as f:
    rows=[r for r in csv.DictReader(f) if r['status']=='scored']
ranked=sorted(rows,key=lambda r:Decimal(r['start']))
seen=set()
audit=[]
for r in ranked:
    if r['target'] in seen:
        continue
    seen.add(r['target'])
    due=Decimal(r['period_s'])-Decimal(r['age_s'])-Decimal('.01')
    observed=Decimal(r['wait_s'])
    err=abs(observed-due)
    clipped=abs(observed-Decimal(r['repeat_s']))
    audit.append(dict(day=r['day'],uid=r['uid'],target=r['target'],mode=r['mode'],early=r['before_second'],
                      predicted_ms=due*1000,observed_ms=observed*1000,error_ms=err*1000,
                      early_by_250=int(err<=Decimal('.25')),clipped_by_250=int(clipped<=Decimal('.25')),
                      overdue=int(due<0)))
audit.sort(key=lambda r:r['day'])
with (src/'unclipped.csv').open("w") as f:
    w=csv.DictWriter(f,fieldnames=list(audit[0]),lineterminator='\n');w.writeheader();w.writerows(audit)
for mode in ('to_wearer','from_wearer'):
    for early in ('1','0','all'):
        for split in ('development','later','both'):
            group=[r for r in audit if r['mode']==mode and early in ('all',r['early']) and
                   split in ('both','development' if r['day']<'2015-04-01' else 'later')]
            print(mode,early,split,len(group),sum(r['early_by_250'] for r in group),
                sum(r['clipped_by_250'] for r in group),sum(r['overdue'] for r in group),
                median(r['error_ms'] for r in group))
