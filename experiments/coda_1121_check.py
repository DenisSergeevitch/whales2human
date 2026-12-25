"""T-1121. Independent calculation from CSV positions and decimal gaps."""
import csv
import sys
from collections import defaultdict,Counter
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations,product
from pathlib import Path
from math import log,exp
from statistics import mean,median


def table(screen):
    f = Path(sys.argv[1])
    if sha256(f.read_bytes()).hexdigest()!='96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf':
        raise ValueError(f)
    seen = defaultdict(list)
    with f.open(encoding='utf-8-sig') as stream:
        reader = csv.reader(stream)
        next(reader)
        for r in reader:
            if r[0] not in ('REG','SH','PALI','FP','RI','SI','PO') or r[2] in ('','NA','#N/A'):
                continue
            try:
                d = datetime.strptime(r[6],'%Y-%m-%d').date()
            except ValueError:
                continue
            if str(d.year)!=r[5] or int(r[10]) not in range(3,11):
                continue
            iv = tuple(Decimal(x) for x in r[12:11+int(r[10])])
            if min(iv)<=0:
                continue
            day = seen[d,len(iv)]
            if screen and any(max(abs(x-y) for x,y in zip(iv,u))<Decimal('0.002') for u in day):
                continue
            day.append(iv)
            yield (r[0],r[4],r[10],r[2]),d,tuple(map(float,iv))


def show(vals):
    return ' '.join(f'{v:.11f}' for v in vals)


def verify(label):
    grouped = defaultdict(lambda:defaultdict(list))
    for (c,l,n,t),d,x in table(label=='main'):
        grouped[l,n,c][d].append((t,log(sum(x))))
    snapshots = defaultdict(dict)
    for (l,n,c),rows in grouped.items():
        history = Counter()
        past = 0
        for y in sorted({d.year for d in rows}):
            current = [rows[d] for d in sorted(rows) if d.year==y]
            for t in history:
                if len(history)<2:
                    continue
                own = [[x for a,x in calls if a==t] for calls in current]
                refs = [[x for a,x in calls if a!=t] for calls in current]
                if sum(bool(x) for x in own)<2 or not any(refs):
                    continue
                centered = mean(median(x) for x in own if x)-mean(median(x) for x in refs if x)
                snapshots[l,y,n,t][c] = centered,history[t]/past,[v/past for k,v in history.items() if k!=t]
            for calls in current:
                for name,v in calls:
                    history[name]+=1/len(calls)
                past += 1
    ok = {k:s for k,s in snapshots.items() if len(s)>=2}
    periods = Counter((l,y) for l,y,n,t in ok)
    sites = Counter(l for l,y in periods)
    a = b = e = xy = xx = 0
    comparisons = 0
    for (l,y,n,t),profiles in ok.items():
        pairs = list(combinations(profiles.values(),2))
        comparisons += len(pairs)
        w = 1/(len(sites)*sites[l]*periods[l,y]*len(pairs))
        for (v,h,r),(u,g,q) in pairs:
            resid = v-u
            diff = h-g
            a += w*abs(resid-(-diff/10))
            b += w*abs(resid)
            e += w*sum(abs(resid-(j-i)/10) for i in r for j in q)/(len(r)*len(q))
            xy += w*diff*resid
            xx += w*diff**2
    print(label,'pairs',comparisons,'types by area-year',len(ok),'area-years',
          len(periods),'areas',len(sites),'means',show([a,b,e,xy/xx]))


for name in ('main','all'):
    verify(name)
