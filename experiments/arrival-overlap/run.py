"""Run from this directory or pass an input directory path from the repo root."""
from collections import Counter,defaultdict
from itertools import combinations,product
from pathlib import Path
from bisect import bisect_right
import sys
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
from records import S,PANELS,read,sound,same

def geometry(series,bad,inputs):
    # All views for calibration, only one version of each row on each recorder.
    seen=set()
    for v,w in combinations(sorted(series),2):
        a,b=series[v],series[w]
        if a[0].tag==b[0].tag or a[0].tag[:3]!=b[0].tag[:3]:
            continue
        links=[(x,y) for x in a if len(x.clicks)>=4 for y in b if same(x,y)]
        if not links:
            continue
        offset,votes=Counter(round((y.t-x.t)/S) for x,y in links).most_common(1)[0]
        if votes<5:
            continue
        def at(shift):
            return [(x,y) for x,y in links if abs(y.t-x.t-(offset+shift)*S)<=1.5*S]
        close=at(0)
        freq=Counter(z for xy in close for z in xy)
        uniq=[(x,y) for x,y in close if freq[x]==freq[y]==1]
        directed=[(x,y) for x,y in uniq if x.b!=y.b and x not in bad and y not in bad]
        print('links',v,w,'votes,near,unique,opposite,decoys',votes,len(close),
              len(uniq),len(directed),len(at(-30)),len(at(30)))
        for (x,y),(u,z) in combinations(directed,2):
            if x.b==u.b or max(abs(x.t-u.t),abs(y.t-z.t))>1.5*S:
                continue
            if (u.t-x.t)+(z.t-y.t)<0:
                x,y,u,z=u,z,x,y
            if not x.b:
                x,y,u,z=y,x,z,u
            # x is early at source, y early at receiver, u late at first tag, z late at source.
            da,db=(u.t-x.t)/1000,(z.t-y.t)/1000
            tau,lag=(da-db)/2,(da+db)/2
            margin=(y.clicks[1]-z.t)/1000
            print('reciprocal',x.view,x.line,y.view,y.line,u.line,z.line,
                  'lag,travel,B1 before A2 by (ms)',*(round(i,4) for i in (lag,tau,margin)))
            seen.add((x,y,u,z))
    print('reciprocal pairs by day (potentially shared calls)',dict(Counter(x.tag[:3] for x,*_ in seen)))

if __name__=='__main__':
    root=Path(sys.argv[1])
    series,bad,inputs=read(root)
    geometry(series,bad,inputs)
