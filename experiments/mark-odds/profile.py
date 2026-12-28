"""Post-score challenge with arbitrary common odds recalibration."""
from collections import defaultdict
from math import fsum,log,log1p,exp
from pathlib import Path
import runpy
import sys

replay=runpy.run_path(str(Path(__file__).with_name('replay.py')))


def sigmoid(x):
    if x<0:
        return exp(x)/(1+exp(x))
    return 1/(1+exp(-x))


def gain(x):
    return min(x,0)-log1p(exp(-abs(x)))


def ordinary(xy):
    return fsum(gain(x if y else -x) for x,y in xy)


def shifted(xy):
    """Bracket the intercept score and check the optimum by golden section."""
    target=sum(y for _,y in xy)
    if not 0<target<len(xy):
        return 0.
    def value(a):
        return ordinary([(x+a,y) for x,y in xy])
    a,b=-60.,60.
    for _ in range(70):
        c=(a+b)/2
        if fsum(sigmoid(x+c) for x,_ in xy)<target:
            a=c
        else:
            b=c
    best=value((a+b)/2)
    a,b=-60.,60.
    tau=(5**.5-1)/2
    for _ in range(88):
        u=a+(b-a)*(1-tau)
        v=a+(b-a)*tau
        if value(u)<value(v):
            a=u
        else:
            b=v
    assert abs(value((a+b)/2)-best)<1e-7
    return best


def grouped(py):
    counts=defaultdict(list)
    for p,y in py:
        counts[p].append(y)
    return [(sum(v),len(v)) for _,v in sorted(counts.items())]


def saturated(k,n):
    return (k*log(k/n) if k else 0.)+((n-k)*log((n-k)/n) if k<n else 0.)


def isotonic(groups):
    stack=[]
    for block in groups:
        stack.append(block)
        while len(stack)>1:
            x,m=stack[-2]
            y,n=stack[-1]
            if x*n<=y*m:
                break
            stack[-2:]=[(x+y,m+n)]
    return fsum(saturated(k,n) for k,n in stack)


def panel(rows,segmentation,rule='shift',daily=False):
    groups=defaultdict(list)
    for v in rows:
        groups[segmentation(v)].append(v)
    deltas=[]
    for key,cases in groups.items():
        base=[(log(p)-log1p(-p),m.y) for m,p in cases]
        alt=[(x-log(2)*m.join,y) for (x,y),(m,p) in zip(base,cases)]
        top=ordinary(alt)
        if rule=='shift':
            ref=shifted(base)
        else:
            py=[(p if rule=='iso' else round(p,8),m.y) for m,p in cases]
            ref=isotonic(grouped(py))
        assert ref+1e-7>=ordinary(base) or rule=='rounded'
        deltas.append(top-ref)
        if daily:
            print('date',key,len(cases),sum(v.join for v,_ in cases),
                  f'{top-ordinary(base):.8f}',f'{ref-ordinary(base):.8f}',f'{top-ref:.8f}')
    return len(groups),fsum(deltas)


def run(folder,source):
    api,days=replay['dates'](folder,source)
    rates=replay['train'](api,days)
    rows,_=replay['detail'](rates)
    # Identify last mark by printed onset and then file line.
    last={}
    for m,p in rows:
        codas=days[m.tag][0]
        now=next(v.t for v in codas if v.line==m.anchor)+1
        x=max((v for v in codas if v.rec==m.rec and v.t<=now),key=lambda v:(v.t,v.line))
        last[m.line]=x.focal
    one=lambda v:0
    date=lambda v:v[0].tag
    record=lambda v:(v[0].tag,v[0].rec)
    final=lambda v:(v[0].tag,last[v[0].line])
    print('date tag n joined gain_fixed gain_recalibration difference')
    print('test groups log_ratio ratio')
    def emit(label,comparison):
        n,v=comparison
        print(label,n,f'{v:.8f}',f'{exp(v):.7g}')
        return v
    value=emit('shift_date',panel(rows,date,daily=True))
    for title,key in [('all',one),('record',record),('date_last',final)]:
        emit('shift_'+title,panel(rows,key))
    for name in ('iso','rounded'):
        for title,key in [('all',one),('date',date)]:
            emit(name+'_'+title,panel(rows,key,name))
    extra=0.
    for t in replay['ORDER'][3:]:
        alt=[(log(p)-log1p(-p)-log(2)*m.join,m.y) for m,p in rows if m.tag==t]
        extra+=shifted(alt)-ordinary(alt)
    emit('both_shifted_descriptive',(10,value+extra))
    barred={'sw061b','sw085a'}
    keep=[r for r in rows if r[0].tag not in barred]
    emit('omit_evaluation',panel(keep,date))
    prior,keys,short=[],[],[]
    for t in replay['ORDER']:
        if t in barred:
            continue
        codas,cases,marks,_=days[t]
        if t in replay['ORDER'][3:]:
            clock=api.Clocks(prior,keys)
            short.extend((m,clock) for m in marks)
        prior.extend(codas)
        keys.extend(cases)
    reduced,_=replay['detail'](short)
    assert [m.line for m,p in reduced]==[m.line for m,p in keep]
    emit('omit_training_too',panel(reduced,date))
    print('prediction',value>log(20))


if __name__=='__main__':
    run(*sys.argv[1:])
