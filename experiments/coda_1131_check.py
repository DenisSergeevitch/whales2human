"""T-1131. Replay with exact hypergeometric probabilities and sorted date panels."""
import csv
from collections import Counter,defaultdict
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import comb,log,sqrt
from pathlib import Path
from statistics import mean,median
import sys


def table(flag,minimum):
    f=Path(sys.argv[1])
    if sha256(f.read_bytes()).hexdigest()!='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45':
        raise ValueError(f)
    earlier=defaultdict(list)
    with f.open(encoding='utf-8-sig') as fp:
        entries=csv.reader(fp)
        next(entries)
        for row in entries:
            idx=int(row[0])
            who=row[-1]
            t=row[13]
            unit=row[15]
            n=int(row[2])
            if idx not in range(1,4931) or not unit or not t or 'NOISE' in t:
                continue
            if n not in range(minimum,11) or len(who)!=4 or not who.isdecimal() or int(who)==0:
                continue
            y,m,d=reversed(list(map(int,row[1].split('/'))))
            dd=date(y,m,d)
            g=tuple(1000*F(x) for x in row[4:3+n])
            if min(g)<=0:
                continue
            seen=earlier[dd,n,unit,who]
            if flag and any(all(abs(i-j)<2 for i,j in zip(v,g)) for v in seen):
                continue
            seen.append(g)
            yield who,unit,t,n,dd,g


# T-27 older era facts. S27G and S27K.
panels=['F 5703 5727','F 5722 5560 5561 5130 5563','J 5978','J 5987 5979 5981',
        'A 5586 5720 5712','U 6035 6058','U 5151 5562']
keys={code:p for p in panels for code in p.split()[1:]}


def diversity(labels):
    n=len(labels)
    if n<5:
        return None
    value=F()
    for label in set(labels):
        left=n-labels.count(label)
        miss=F(1)
        for h in range(5):
            miss*=F(left-h,n-h)
        value+=1-miss
    return value


def agreement(series,a,b,truth):
    if series[a] is None or series[b] is None:
        return F(1,2)
    product=(series[a]-series[b])*(truth[a]-truth[b])
    return 1 if product>0 else 0 if product<0 else F(1,2)


for screened in (True,False):
    pool=[(i,u,(t,n),d,g) for i,u,t,n,d,g in table(screened,3)]
    allrows=[r for r in pool if r[0] in keys and r[1]==keys[r[0]][0]]
    # Last two panels are post-score sensitivities.
    for size,all_ids,crossyear in [(1,False,False),(2,False,False),(1,True,False),(1,False,True)]:
        own={}
        other={}
        target={}
        for i in keys:
            dates=sorted({d for code,u,t,d,g in allrows if i==code})
            if len(set(d.year for d in dates))<2:
                continue
            past=[]
            history=[]
            for j,day in enumerate(dates):
                calls=[(t,g) for code,u,t,d,g in allrows if code==i and day==d]
                if j<len(dates)//2:
                    if len(calls)<5 or len(past)==size:
                        continue
                    last_early=day
                    past.append(diversity([t for t,g in calls]))
                    peer=diversity([t for code,u,t,d,g in (pool if all_ids else allrows) if code!=i and u==keys[i][0] and d<=day])
                    if peer is not None:
                        history.append(peer)
                elif len(past)==size:
                    vs=[tuple(v/sum(g) for v in g) for t,g in calls if t==('1+1+3',5)]
                    if len(vs)<2:
                        continue
                    if crossyear and last_early.year==day.year:
                        break
                    own[i]=mean(past)
                    other[i]=mean(history) if history else None
                    target[i]=mean(sqrt(sum((p-q)**2 for p,q in zip(a,b))) for a,b in combinations(vs,2))
                    break
        pairs=[(a,b) for a,b in combinations(own,2) if keys[a]==keys[b]]
        weights=Counter(keys[a][0] for a,b in pairs)
        out='unavailable'
        if pairs:
            results=[sum(agreement(v,a,b,target)/weights[keys[a][0]] for a,b in pairs)/len(weights)
                     for v in (own,other)]
            out=' '.join(f'{float(x):.9f}' for x in results)
        print('all IDs',all_ids,'crossyear',crossyear,'early',size,'candidates',len(own),'matched pairs',len(pairs),'units',len(weights),'means',out)
