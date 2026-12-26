"""Compare every specified sensitivity against independent integer-time calculations."""
from pathlib import Path
import runpy
from math import exp,log,log1p,fsum
from itertools import accumulate
from collections import Counter
from types import SimpleNamespace
import sys

here=Path(__file__).resolve().parent
s=SimpleNamespace(**runpy.run_path(str(here/'second.py')))
root,reader=map(Path,sys.argv[1:])
future=list(s.events(root,reader))
api=runpy.run_path(str(reader))
bad, groups=api['marks'](root)
training,plain=api['choices'](root)
view=api['VIEWS']
index={line:(t,g) for rec,rows in groups.items() for g in [sorted(rows)] for t,line,*_ in rows}
T=api['T']
summary=(here/'score.txt').read_text().splitlines()
bench={(a[0],int(a[1])):a[2:] for a in [l.split() for l in summary] if len(a)==15 and a[1] in ('0','1')}
def curves(drop=None,freeze=False):
    clocks={}
    for n,tag in enumerate(view[3:],start=3):
        allow=set(view[:3 if freeze else n])-{drop}
        clocks[tag]=api['train'](tag,[r for r in training if r[0] in allow],[r for r in plain if r[0] in allow])
    return clocks
def convert(drop=None,freeze=False):
    clocks=curves(drop,freeze)
    for tag,a,b,joined,y,p in future:
        tag=tag[2:]
        if tag==drop:continue
        w,rows=index[a]
        arrival,seq=index[b]
        assert seq is rows
        now=w+T
        obs=[v for v in rows if v[0]<=now]
        pre={v[2] for v in obs if now-v[0]<=30*T}
        opener=next(v for v in obs if v[1]==a)
        seen=opener[5][2]<=now
        if joined:
            joiner=next(r for r in obs if r[2]!=1 and r[0]>=w+s.NEAR and not api['copied'](r,opener,now))
            seen=seen and joiner[5][2]<=now
        nu,clock=clocks[tag]
        segments=[]
        for who in pre:
            own=sorted(r[0] for r in obs if r[2]==who)
            gap=None if len(own)==1 else (own[-1]-own[-2])/T
            cut,rates=clock[who==1]
            segments.append((who!=1,own[-1],rates[api['bucket'](gap,cut)]))
        yield (tag,joined,y,p,a in bad,seen,nu,segments,now,arrival)
def metrics(arms,name,radius=0,drop=None,K=1,slack=0,add=.01):
    label=Counter()
    result=[]
    for arm in (1,0):
        terms=[]; count=[0]*4
        for tag,j,y,base,bad,visible,nu,parts,now,arrival in arms:
            if arm!=j or (name in ['sw'+t for t in view[3:]] and 'sw'+tag!=name):continue
            if (name=='2015' and tag not in view[3:10]) or (name=='2016' and tag not in view[10:]):continue
            if (name=='three' and not visible) or (name=='clean' and bad):continue
            floor=max(now+1,arrival-radius)
            ceil=min(now+15*T,arrival+radius)
            evaluate={floor,ceil,arrival}
            for who,start,rates in parts:
                for m in range(1,121):
                    edge=start+m*(T//4)
                    if floor<=edge<=ceil:evaluate.add(edge)
                    if floor<=edge-1<=ceil:evaluate.add(edge-1)
                    if radius and edge in (floor,ceil):label[('endpoint',j,edge==ceil)]+=1
            def instantaneous(t):
                w,c=add,nu+add
                for who,start,rates in parts:
                    val=rates[min(120,(t-start)//(T//4))]
                    if who:c+=val
                    else:w+=val
                return w,c
            w,c=instantaneous(arrival)
            if w+c==0:count[0]+=1;continue
            count[1]+=bool(w==0)
            count[2]+=bool(c==0)
            count[3]+=bool((w,c)[y]==0)
            p=max(0.,min(b/(K*a+b) for a,b in map(instantaneous,evaluate))-slack)
            terms.append((p,y))
        logsteps=[log((2-y)/(2-p)) for p,y in terms]
        peak,k=max((v,-i) for i,v in enumerate(accumulate(logsteps,initial=0.)))
        total=fsum(logsteps)
        rev=fsum(log((1+y)/(1+p)) for p,y in terms)
        vals=[len(terms),sum(y for p,y in terms),fsum(p for p,y in terms),total,peak,-k,exp(total),exp(peak),rev,*count]
        ref=[float(x) for x in bench[name,arm]]
        assert len(vals)==len(ref)
        for idx,(a,b) in enumerate(zip(vals,ref)):
            assert abs(a-b)<(1.e-6 if idx not in (6,7) else 1e-6*max(1,abs(a))),(name,arm,idx,a,b)
        result.append(total)
    print(name,*(f'{x:.6f}' for x in result))
main=list(convert())
for s0 in ['primary','2015','2016','three','clean']+['sw'+tag for tag in view[3:]]:
    metrics(main,s0)
for f in (0,.001,.1):metrics(main,'floor'+str(f),add=f)
for k in (1.25,1.5,2):metrics(main,'odds'+str(k),K=k)
for v in (.02,.05,.1):metrics(main,'subtract'+str(v),slack=v)
for r in (10,125):metrics(main,'timing.%03d'%r,radius=r*T//1000)
for tag in view[3:]:metrics(list(convert(drop=tag)),'removesw'+tag)
metrics(list(convert(freeze=True)),'only2014')
assert len(bench)==74
print('matched rows',len(bench))
