"""Retrospective score on held-fixed opportunities from T-3674."""
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
import hashlib
import math
import runpy
import sys

A = runpy.run_path(str(Path(__file__).with_name('anchor.py')))
lib = A['lib']


def log_scores(y):
    # Each entry is joint density through the penultimate or final mark.
    # No common t normalizer is needed for a ratio between models.
    total = [[0.,0.] for _ in range(4)]
    for s in (.25,.5,1,2,4,8,16):
        def f(j,k,m=1):
            a=s*m
            return 1/(a*(1+((y[j]-y[k])/a)**2/3)**2)
        one=alt=1.
        for j in range(1,7):
            one*=f(j,j-1)
            alt*=f(j,j-2) if j>1 else f(j,0,8)
            if j>=5:
                total[0][j-5]+=one
                total[1][j-5]+=alt
        for p in (.25,.5,.75,.9):
            # Key is last visit to the state other than the current one.
            dp={None:1.}
            reset=1.
            for j in range(1,7):
                stay=(1-p)*f(j,j-1)
                reset*=stay+p*f(j,j-1,8)
                new=defaultdict(float)
                for k,w in dp.items():
                    new[k]+=w*stay
                    new[j-1]+=w*p*(f(j,j-1,8) if k is None else f(j,k))
                dp=new
                if j>=5:
                    total[2][j-5]+=reset/4
                    total[3][j-5]+=sum(dp.values())/4

    def ll(z):
        return math.log(z[1]/z[0])
    one,alt,reset,flex=total
    rivals=[one,alt,reset,[a+b for a,b in zip(one,alt)],
            [a+b+c for a,b,c in zip(one,alt,reset)]]
    return [ll(flex)-ll(r) for r in rivals]


def designs(root):
    rows=dict(enumerate(lib['read'](root,'s.csv'),2))
    _,groups=lib['blocks'](root)
    base=[]
    report=[[],[],[]]
    for index,(key,group) in enumerate(sorted(groups.items()),1):
        table=[]
        for t,y,i,j in sorted(group,key=lambda x:(x[0], x[2:])):
            a,b=[A['clicks'](rows[r]) for r in (i,j)]
            paths=A['align'](a,b)
            bad=bool(paths) and all(p[0][:2]!=(0,0) for p in paths)
            med={median([m[2] for m in p]) for p in paths}
            assert not bad or len(med)==1
            z=next(iter(med)) if len(med)==1 else y
            table.append((i,j,a,b,[y,z if bad else y,z],bad))
            for k,d in enumerate([y,z if bad else y,z if i in (1354,2034,2267,2678,3508) else y]):
                report[k].append((index,t,d))
        base.append((key[0][2:5],table))
    for label,items in zip(['start','only15','only5'],report):
        data=defaultdict(list)
        for n,t,d in items:
            data[n].append((t,{d}))
        print(label,'one',sum(A['classify'](r)[0] for r in data.values()),
              'alternating failures',[n for n,r in data.items() if not A['classify'](r)[2]])
    return base


def histories(base,rev):
    for day,rows in base:
        usable=[]
        for i,j,a,b,ys,bad in rows:
            view=b if rev else a
            if len(view)>=3:
                usable.append((view[0],j if rev else i,view[-1],ys,bad,i if rev else j))
        usable.sort()
        for i,row in enumerate(usable):
            prior=[x for x in usable[:i] if x[2]<row[0] and row[0]-x[0]<=30000][-6:]
            if len({x[0] for x in prior})==6:
                yield day,prior+[row]


def compare(vectors):
    return list(map(mean,zip(*vectors)))


def fmt(v):
    return ' '.join(f'{x:+.6f}' for x in v)


def main(root,check=None):
    base=designs(root)
    if check:
        # Optional check against the pinned enumeration, after source review.
        digest='953274980a4fbd5efc8fd7b4421072fecdaf0fb3a0d7c5705b5579a26d97ed37'
        if hashlib.sha256(check.read_bytes()).hexdigest()!=digest:
            raise ValueError('wrong enumeration version')
        recalc=runpy.run_path(str(check))['recalc']
        import numpy as np
    for rev in [False,True]:
        panel=list(histories(base,rev))
        print('reverse',rev,'targets',len(panel),'affected target',sum(w[-1][4] for d,w in panel))
        for m,label in enumerate(['start','only15','all_unique','without15']):
            bydate=defaultdict(list)
            ys,scores=[],[]
            for day,w in panel:
                if m==3 and any(x[4] for x in w):
                    continue
                y=[float(x[3][m%3])*(-1 if rev else 1) for x in w]
                ys.append(y)
                scores.append(log_scores(y))
                bydate[day].append(scores[-1])
            if check:
                assert np.max(np.abs(recalc(np.array(ys))-scores))<1e-8
            daily=[compare(v) for _,v in sorted(bydate.items())]
            overall=compare(daily)
            worst=list(map(min,zip(*(compare(daily[:i]+daily[i+1:]) for i in range(len(daily))))))
            wins=[sum(x>1e-9 for x in xs) for xs in zip(*daily)]
            enough=sum(len(v)>=5 for v in bydate.values())>=3
            ok=enough and min(overall+worst)>1e-9 and min(wins)*2>len(daily)
            print(label,len(ys),'pass',ok,'coverage',enough,fmt(overall))
            for (d,v),x in zip(sorted(bydate.items()),daily):
                print(' ',d,len(v),fmt(x))
            print(' minima',fmt(worst),'wins',*wins)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
