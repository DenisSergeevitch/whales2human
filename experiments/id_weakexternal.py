"""Enumerate nominal inter-device overlaps in the actual #1523 sample only."""
from pathlib import Path
import csv
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import combinations

base = Path(__file__).resolve().parent
units = defaultdict(list)
with (base/'dive-starts/recordings.csv').open() as f:
    for r in csv.DictReader(f):
        station, unit = r['recorder'].split('_')
        stamp = datetime.strptime(r['recording'].split('.')[1],'%Y%m%dT%H%M%SZ')
        units[station,unit].append((stamp,stamp+timedelta(seconds=int(r['seconds'])),
                                    r['recording'],len(r['sha256'].split())))
print('station unit recordings split4 first_start last_start')
for (station,unit),rows in sorted(units.items()):
    assert len(rows)==len({r[2] for r in rows})
    print(station,unit,len(rows),sum(r[3]==4 for r in rows),min(rows)[0].isoformat(),max(rows)[0].isoformat())
print('station unit1 unit2 positive_overlap at_least_20s both_unsplit_20s distinct_dates_unsplit20s')
for (s,a),(t,b) in combinations(sorted(units),2):
    if s!=t:
        continue
    left,right=sorted(units[s,a]),sorted(units[t,b])
    pairs = []
    j=0
    for start,end,_,n in left:
        while j<len(right) and right[j][1]<=start:
            j+=1
        for k in range(j,len(right)):
            x,y,_,m=right[k]
            if x>=end:
                break
            span=(min(end,y)-max(start,x)).total_seconds()
            if span>0:
                pairs.append((span,n==m==1,max(start,x).date()))
    long=[v for v in pairs if v[0]>=20]
    usable=[v for v in long if v[1]]
    print(s,a,b,len(pairs),len(long),len(usable),len({v[2] for v in usable}))
