"""T-1130. Independent replay with rational sample variances and explicit weights."""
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


def var(rows,total):
    normalized=[[total*x/sum(g) for x in g] for g in rows]
    for v in zip(*normalized):
        yield (sum(x*x for x in v)-sum(v)**2/len(v))/(len(v)-1)


def build(screen):
    groups=defaultdict(list)
    for who,u,t,n,d,g in table(screen,4):
        groups[who,u,t,n,d].append(g)
    refs=defaultdict(dict)
    for key,v in groups.items():
        if len(v)>2:
            refs[key[:4]][key[-1]]=v
    out={}
    for key,entries in refs.items():
        if len(entries)<2:
            continue
        d,e=min(entries),max(entries)
        targets=[median(v)**2 for v in zip(*entries[d])]
        total=sum(map(median,zip(*entries[d])))
        first=list(var(entries[d],total))
        out[key]=(d,e,targets,mean(v/m for v,m in zip(first,targets)),mean(first),list(var(entries[e],total)))
    return out


for screened in (True,False):
    data=build(screened)
    # Last two panels are post-score equal-total checks.
    for noise,restricted,equal in ((0,False,0),(4,False,0),(0,True,0),(0,False,1),(0,False,2)):
        pool={k:v for k,v in data.items() if not restricted or k[-2:]==('1+1+3',5)}
        losses={}
        size=[]
        for k,v in pool.items():
            weights=Counter(key[0] for key,x in pool.items() if key[0]!=k[0] and x[0]!=v[1])
            if len(weights)<3:
                continue
            size.append(len(weights))
            costs=[]
            for j in range(2):
                coeff=sum(x[(5-equal) if equal else j+3]/weights[p[0]] for p,x in pool.items()
                          if p[0] in weights and x[0]!=v[1])/len(weights)
                if equal==1 and not j:
                    coeff/=mean(v[2])
                if equal==2 and j:
                    coeff*=mean(v[2])
                pred=[max(1,coeff*(1 if j else msq))+noise for msq in v[2]]
                costs.append(sum(log(x)+float(z/x) for x,z in zip(pred,v[-1]))/(2*len(pred)))
            losses[k]=costs
        cells=Counter(k[0] for k in losses)
        a,b=[sum(v[j]/cells[k[0]] for k,v in losses.items())/len(cells) for j in [0,1]]
        print('same total',equal,'noise',noise,'subset',restricted,'trained',min(size),max(size),'cells',len(size),
              'dates',len({x[1] for x in pool.values()}),'codes',len(cells),
              'units',len(set(k[1] for k in losses)),'means',f'{a:.10f} {b:.10f} {b-a:.10f}')
