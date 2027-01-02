import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sys,numpy as np;from speed import *
def world(kind,seed,days=220,p=.4):
    g=np.random.default_rng(seed);D=[]
    for _ in range(days):
        k=g.integers(2,6);X=g.uniform(-28,28,(k,2));ev=[]
        for i in range(k):
            t=g.uniform(0,400)
            while t<5*3600:ev.append((t,i));t+=max(60,g.normal(400,110))
        ev.sort();done=[];mood=np.sort(g.uniform(0,5*3600,40))
        import heapq;heapq.heapify(ev);keep=[]
        while ev:
            t,i=heapq.heappop(ev);hold=False
            for tt,j in done[-12:]:
                if j==i:continue
                d=np.hypot(*(X[i]-X[j]))
                a={'listens':d/1.5,'same moment':12.,'recorders lose calls':0}[kind]
                if kind=='recorders lose calls':
                    # each call is placed by recorders near the middle; a call arriving there 10 to 30 s after another is lost
                    a=(np.hypot(*X[j])-np.hypot(*X[i]))/1.5
                if 10<=t-tt-a<=30 and d<50 and g.random()<p:hold=True
            if hold and kind!='recorders lose calls':heapq.heappush(ev,(t+g.uniform(20,60),i));continue
            done.append((t,i))
            if not hold:keep.append((t,i))
        D.append([(np.round([t for t,q in keep if q==i]),*X[i]) for i in range(k)])
    return D
kind=sys.argv[1]
for seed in range(*map(int,sys.argv[2:4])):
    C=[cases(d) for d in world(kind,seed)];a=fit([table(c) for c in C]);P=[pairs(c) for c in C];b=fit([table(c) for c in P])
    print(f'{kind:22s} world {seed}: all {sum(map(len,C)):6d} cases  s {a[0]:.2f} ({a[1]:.2f} to {a[2]:.2f}) gain {a[3]:.0f};  one call, two listeners {sum(map(len,P)):6d}  s {b[0]:.2f} ({b[1]:.2f} to {b[2]:.2f}) gain {b[3]:.0f}')
