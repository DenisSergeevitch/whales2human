"""T-1135. Independent cross-check using decimal intervals and a type-first index."""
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
            yield (r[0],r[4],r[10],r[2]),d,iv


def show(vals):
    return ' '.join(f'{v:.11f}' for v in vals)

from math import dist


def centre(seq):
    return tuple(map(median,zip(*seq)))


def aggregate(rows):
    return tuple(map(mean,zip(*rows)))


def ref(points,anchor):
    data=defaultdict(list)
    for d,v in points:
        if anchor and (sum(v)*11<anchor*10 or sum(v)*10>anchor*11):
            continue
        data[d].append([x/sum(v) for x in v])
    return centre([centre(x) for x in data.values()])


for use_screen in [True,False]:
    cells=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    days=defaultdict(set)
    for (c,l,n,t),d,g in table(use_screen):
        cells[l,n,t][c][d.year].append((d,g))
        days[l,c,d.year].add(d)
    for tempo in (True,False):
        support=Counter()
        scores=[defaultdict(list),defaultdict(list)]
        with_middle=defaultdict(list)
        for (l,n,t),clans in cells.items():
            for c,years in clans.items():
                for loc,name,yr in days:
                    if (loc,name)!=(l,c) or len(days[l,c,yr])<2:
                        continue
                    history=sorted(y for y in years if y<yr)
                    future=[y for y in years if y>yr]
                    if len(history)<2 or not future:
                        continue
                    target=years[min(future)]
                    base=median(sum(g) for d,g in target) if tempo else None
                    earlier=[ref(years[y],base) for y in history[-2:]]
                    if not any(yr in v and k!=c for k,v in clans.items()):
                        continue
                    nearby=[ref(v[yr],base) for k,v in clans.items() if k!=c and yr in v]
                    nearby=list(filter(bool,nearby))
                    if yr not in years:
                        support[int(not all(earlier))*2+int(not nearby)]+=1
                    if not all(earlier) or not nearby:
                        continue
                    u=ref(target,None)
                    a,b=dist(u,aggregate(earlier)),dist(u,aggregate(nearby))
                    scores[int(yr in years)][c,l,yr].append((a,b))
                    mid=ref(years.get(yr,()),base)
                    if mid:
                        with_middle[c,l,yr].append((a,b,dist(u,mid)))
        print('support [both, own only, others only, neither]',*(support[j] for j in range(4)))
        paired=scores[0].keys()&scores[1].keys()
        for z,panel in enumerate(scores):
            print('artificial',bool(z),'unpaired and paired years',len(panel),'means',
                  show(aggregate([aggregate(v) for v in panel.values()])) if panel else 'none')
        common=paired&with_middle.keys()
        print('recent reference',len(common),sum(len(with_middle[k]) for k in common),'means',
              show(aggregate([aggregate(with_middle[k]) for k in common])) if common else 'none')
        print('paired',len(paired),'areas',len(set(k[1] for k in paired)),'means',
              show(aggregate([aggregate(scores[0][k])+aggregate(scores[1][k]) for k in paired])) if paired else 'none')
