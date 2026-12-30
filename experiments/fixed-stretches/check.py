"""An independent coverage construction and exhaustive small-circle tests."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from collections import Counter
from itertools import product
from math import fsum,sqrt
from fractions import Fraction as F
from inputs import M,G,PAD,inputs,panel
from phase import phase
from gates import BINS


def combine(pieces):
    ans = []
    for x,y in sorted(pieces):
        if x>=y:
            continue
        if ans and x<=ans[-1][1]:
            ans[-1] = ans[-1][0],max(ans[-1][1],y)
        else:
            ans.append((x,y))
    return ans


def move(x,lo,hi,w):
    # Preimage of [lo,hi) modulo w under t -> x+t.
    return [(max(0,lo-x+offset),min(w,hi-x+offset)) for offset in (0,w)]


def intersect(a,b):
    found = []
    i = j = 0
    while i<len(a) and j<len(b):
        x,y = a[i]
        u,v = b[j]
        if max(x,u)<min(y,v):
            found.append((max(x,u),min(y,v)))
        i += y<=v
        j += v<=y
    return found


def cover(f,o,w,b,g):
    # Disallow occupation outside the observed range or on fixed marks.
    banned = []
    for x in o:
        banned.extend(move(x,b+1,w,w))
        for y in f:
            banned.extend(move(x,y,y+1,w))
    cuts = [(0,0)]+combine(banned)+[(w,w)]
    ok = [(s,t) for (_,s),(t,_) in zip(cuts,cuts[1:]) if s<t]
    # Endpoints must be occupied. Every nonfinal point must have a
    # successor within g. Cover each fixed point missing a fixed successor.
    must = [(y,y+1) for y in {0,b} if y not in f]
    for i,x in enumerate(f):
        if x<b and (i+1==len(f) or f[i+1]-x>g):
            must.append((x+1,min(x+g,b)+1))
    for lo,hi in must:
        ok = intersect(ok,combine(ab for x in o for ab in move(x,lo,hi,w)))
    # A moved point lacking a close cyclic successor needs a fixed
    # one within g unless this is the final point. A close successor
    # wrapping past w already guarantees that b is close enough.
    for i,x in enumerate(o):
        y = o[i+1] if i+1<len(o) else w+o[0]
        if y-x>g:
            hit = move(x,b,b+1,w)
            for z in f:
                hit.extend(move(x,max(0,z-g),z,w))
            ok = intersect(ok,combine(hit))
    return ok


def audit(f,o,w,b,g):
    ref = phase(f,o,w,b,g)
    spans = cover(f,o,w,b,g)
    assert spans==list(zip(ref.left,ref.end))
    return ref,spans


def examples():
    total=0
    for b in range(1,7):
        for roles in product(range(3),repeat=b+1):
            if min(roles[0],roles[-1])==0:
                continue
            f,o = ([i for i,z in enumerate(roles) if z==k] for k in (1,2))
            x = sorted(f+o)
            for g in range(max(y-x for x,y in zip(x,x[1:])),b+2):
                for w in (b+1,b+3,b+6):
                    ref,spans = audit(f,o,w,b,g)
                    direct=[]
                    for t in range(w):
                        z=set(f)|{(a+t)%w for a in o}
                        if len(z)!=len(x) or min(z)!=0 or max(z)!=b:
                            continue
                        if all(any(a<y<=a+g for y in z) for a in z if a!=b):
                            direct.append(t)
                    assert direct==[t for u,v in spans for t in range(u,v)]
                    for lo,hi in [(-1,0),(0,1),(b-1,b+2),(-2,w+1)]:
                        assert ref.pairs(o,lo,hi)==sum(lo<(x+t)%w<=hi for t in direct for x in o)
                    total+=1
    print("exhaustive circles",total)


def aggregate(data,guard):
    rows = []
    used = Counter()
    seen = 0
    for _,_,cues,f,o in panel(data,guard,Counter()):
        b = max(f+o)
        w = b+PAD
        good,spans = audit(f,o,w,b,G)
        seen+=1
        for who,dive,t in cues:
            parts = []
            for lo,hi in BINS:
                i,j = t+lo*M,t+hi*M
                z = sum(i<u<=j for u in o)
                hits = sum(max(0,min(s,y)-max(r,x)) for u in o
                           for x,y in move(u,max(0,i+1),min(w,j+1),w) for r,s in spans)
                assert hits==good.pairs(o,i,j)
                parts.append(z-F(hits,good.total))
            rows.append((who,dive,parts))
            used[who,dive]+=1
    weights = {}
    for who,dive in used:
        a,c = used[who,0],used[who,1]
        if min(a,c)>=5:
            weights[who] = 1/sqrt(1/a+1/c)
    coeff = {(i,d):(2*d-1)*weights[i]/used[i,d] for i,d in used if i in weights}
    v = [fsum(float(u[k])*coeff.get((i,d),0) for i,d,u in rows)/fsum(weights.values())
         for k in range(4)]
    print("guarded" if guard else "primary","stretches",seen,"kept score",
          *(f"{x:+.9f}" for x in v+[v[0]+v[1]-v[2]-v[3]]))


if __name__=="__main__":
    examples()
    data=inputs(*sys.argv[1:])
    for guard in (False,True):
        aggregate(data,guard)
