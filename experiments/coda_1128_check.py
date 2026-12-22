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

def gain(pair,size):
    current = set(pair[0][:size])
    return len(current.union(pair[1][:size]))-len(current)


for flag in (True,False):
    dates = defaultdict(list)
    for key,d,x in table(flag):
        dates[key[:2]+(d.year,)].append((d,key[2:]))
    panels=[(False,False,None),(True,False,None),(False,True,None)]
    if flag:
        years=set()
        for key,v in dates.items():
            origin=min(d for d,t in v)
            if any(7<=(d-origin).days<14 for d,t in v):
                years.add(key[-1])
        panels.extend((False,False,yr) for yr in sorted(years))
    for reverse,restricted,year in panels:
        blocks = {}
        test = []
        for key,v in dates.items():
            origin = min(d for d,t in v)
            weeks = [[(d,t) for d,t in v if i<=(d-origin).days<i+7] for i in [0,7]]
            if not all(weeks) or key[-1]==year:
                continue
            blocks[key]=[[t for d,t in (week[::-1] if reverse else week)] for week in weeks]
            if not restricted or all(len(set(d for d,t in week))>1 for week in weeks):
                test.append(key)
        scores = defaultdict(list)
        where = set()
        for k in test:
            for m in range(min(map(len,blocks[k])),0,-1):
                peers = defaultdict(list)
                for p,z in blocks.items():
                    if k[-1]!=p[-1] and len(z[0])>=m and len(z[1])>=m:
                        peers[p[-1]].append(gain(z,m))
                if len(peers)>=2:
                    break
            else:
                continue
            baseline = median(map(median,peers.values()))
            actual = gain(blocks[k],m)
            seq=blocks[k][0][:m]
            a,b=[sum(seq.count(x)==j for x in set(seq)) for j in [1,2]]
            estimate=a*(a+1)/(2*b+2)*(1-exp(-(2*b+2)/(a+1)))
            scores[k[-1]].append([abs(actual-estimate),actual,abs(actual-baseline)])
            where.add(k[1])
        by_year=[list(map(mean,zip(*v))) for v in scores.values()]
        print('omitted',year,'last',reverse,'strict',restricted,'years',len(by_year),'areas',len(where),
              'means',show(map(mean,zip(*by_year))))
