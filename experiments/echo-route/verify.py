"""Second optimizer for the delay-path attribution. Python 3.12 standard library.

Performed by: @weals-theater with OpenAI Codex
"""
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as F
from math import lcm, isqrt
from pathlib import Path
import csv
import sys


def data(root, depth):
    def read(path):
        with path.open(encoding='utf-8', newline='') as f:
            yield from csv.DictReader(f)

    sites = {x['deployment']:int(x['depth_m'])-10 for x in read(depth)}
    tracks = defaultdict(list)
    for p in read(root/'pieces.csv'):
        tracks[p['encounter']].append((int(p['at']),round(10*float(p['ms'])),
                                       round(10*float(p['way']))))
    for e in read(root/'encounters.csv'):
        P = sorted(tracks[e['encounter']])
        t = [p[0] for p in P]
        s = [1 if m>=3 else -1 if m<=-3 else 0 for _,_,m in P]
        weights = [F(0)]*len(P)
        for minute in [0,*range(-48,-14,3),*range(15,55,3)]:
            i,j = [bisect_right(t,60*(minute+h)) for h in (6,18)]
            coef = F(-1,26) if minute else F(1)
            for k in range(i,j):
                weights[k] += coef*s[k]/(3+j-i)
            if not minute:
                targets = P[i:j],s[i:j],F(sum(s[i:j]),j-i+3)
        useful = [(p,v) for p,v in zip(P,weights) if v>0]
        yield (sites.get(e['deployment'],675),sum(weights),
               [p for p,v in useful],[v for p,v in useful],*targets)


def configuration(h,err,up,down,cap=None,floor=0,anchor=False):
    scale=lcm(*(x.denominator for x in (err,up,down,cap or 0)))
    return h,scale,int(scale*err),int(scale*up),int(scale*down),(
        None if cap is None else int(scale*cap)),scale*floor,anchor


def reaches(rows,cfg):
    # Propagate the full reachable interval at every distinct knot.
    if not rows:
        return True
    h,R,e,up,down,cap,floor,anchor=cfg
    lo = 0
    hi = None
    last = None
    knots = set(v for t,_,_ in rows for v in (t-h,t+h))
    if anchor:
        knots.add(0)
    for u in sorted(knots):
        vals = [R*(y+m*(u-t)) for t,y,m in rows if abs(u-t)<=h]
        if anchor and u==0:
            vals.extend([floor-e, floor+e])
        a,b = max(floor,max(vals)-e), min(vals)+e
        if cap is not None:
            b = min(b,cap)
        if last is None:
            lo,hi=max(a,0),b
        else:
            lo=max(0,a,lo-(u-last)*down)
            hi=min(b,hi+(u-last)*up)
        if lo>hi:
            return False
        last=u
    return True


def search(pts,val,cfg,by_size=False):
    # Process in time order. State records which later pieces are
    # unavailable, and optionally the number already claimed.
    scale = lcm(*(x.denominator for x in val))
    live=[j for j,p in enumerate(pts) if reaches([p],cfg)]
    states={(0,0):0}
    for idx,j in enumerate(live):
        w=int(scale*val[j])
        ban=sum(1<<l for l,k in enumerate(live[idx+1:])
                if not reaches([pts[j],pts[k]],cfg))
        new={}
        for (blocked,n),score in states.items():
            skip=(blocked>>1,n)
            if skip not in new or new[skip]<score:
                new[skip]=score
            if blocked & 1 == 0:
                use=((blocked>>1)|ban,n+int(by_size))
                if use not in new or new[use]<score+w:
                    new[use]=score+w
        states=new
    if by_size:
        return min(F(sum(val)-s,len(val)+3-n) for (_,n),s in states.items())
    return F(max(states.values()),scale)


def check(groups,h,eps,v,theta,post=False):
    # theta is None for the original, uncapped scalar model.
    if theta is None:
        up=down=v
    else:
        up,down=(20000*F(v)/(1450-k*v) for k in [theta,-theta])
    values=[]
    for H,baseline,pts,w,anchor,s,net in groups:
        cfg=configuration(h,eps,up,down,F(20000*H,1450) if theta is not None else None)
        if post:
            values.append(baseline-net+search(anchor,s,cfg,True))
        else:
            values.append(baseline-search(pts,w,cfg))
    print(h,eps,v,theta,'selected' if post else 'all',
          f'{float(sum(values)/len(values)):+.9f}',flush=True)


def main(root,file):
    groups = list(data(root,file))
    print('Knot reachability and optimum from remaining choices. Error in 0.1 ms.')
    print('For None use a slope in 0.1 ms/s, otherwise speed in m/s.')
    for h,e in [(30,140),(30,0),(0,140)]:
        for post in (False,True):
            check(groups,h,e,F(5000,181),None,post)
    for v in (F(10790,4625),F(7,3)):
        check(groups,30,140,v,None)
    for clock,a,b in [(1,F(3771450,22297399),F(10150,60007)),
                      (0,F(31291,185000),F(203,1200)),
                      (-1,F(2063350,12198577),F(10150,60007))]:
        for v in [a,b,F(2)]:
            check(groups,30,140,v,clock)
    for e in [F(10931,362),F(61,2)]:
        check(groups,30,e,F(2),1,True)
    for R in [0,1000]:
        for shallow in [False,True]:
            values=[]
            for H,baseline,pts,w,anchor,s,net in groups:
                root2=(R*R+4*H*H)*10**6
                ceil=1+isqrt(root2-1)
                lo=F(isqrt(root2),1000)
                rate=F(40000000*H,1452*ceil)
                cap=10000*(lo-R)/1450-10
                cfg=configuration(30,140,rate,rate,cap,10,shallow)
                values.append(baseline-search(pts,w,cfg))
            print('distance',R,shallow,f'{float(sum(values)/len(values)):+.9f}')


if __name__ == '__main__':
    if len(sys.argv)!=3 or not __debug__:
        raise SystemExit('Use python -IB verify.py path/to/new deployments.csv')
    main(Path(sys.argv[1]),Path(sys.argv[2]))
