"""T-4443. Endpoint tolerances chosen after the primary comparison."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from collections import Counter
from statistics import median
from fractions import Fraction as F
from inputs import M,PAD,G,panel,inputs
from gates import BINS,contrast
from phase import Support

TOLS = (0,1,10,100,1000,2000)


def phases(f,o,w,a,b):
    # All times in [0,w). Original endpoints are a and b.
    split = {0}
    for x in f:
        split.update((x,x+G,x-G))
    for tol in TOLS:
        for x in (a,b):
            split.update((x+1000*tol,x-1000*tol))
    cuts = {0,w}
    for t in o:
        for x in split:
            if 0<=x<w:
                z=(x-t)%w
                cuts.update((z,z+1))
    cuts=sorted(cuts)
    keep={k:[] for k in ("gaps",*TOLS)}
    for x,y in zip(cuts,cuts[1:]):
        z=sorted(f+[(u+x)%w for u in o])
        if all(0<v-u<=G for u,v in zip(z,z[1:])):
            keep["gaps"].append((x,y))
            dev=max(abs(z[0]-a),abs(z[-1]-b))
            for k in TOLS:
                if dev<=1000*k:
                    keep[k].append((x,y))
    yield "free",Support(w,[(0,w)])
    for key,v in keep.items():
        yield key,Support(w,v)


def run(data,left):
    rows = {k:[] for k in ("free","gaps",*TOLS)}
    fractions = {k:[] for k in rows}
    for tag,date,cues,fixed,moved in panel(data,False,Counter()):
        b = max(fixed+moved)
        w = b+PAD
        f = [x+left for x in fixed]
        o = [x+left for x in moved]
        for k,r in phases(f,o,w,left,b+left):
            if o:
                fractions[k].append(r.total/w)
            for who,dive,s in cues:
                vals = []
                for lo,hi in BINS:
                    i,j=left+s+lo*M,left+s+hi*M
                    z=sum(i<x<=j for x in o)-F(r.pairs(o,i,j),r.total)
                    vals.append([z])
                rows[k].append((tag,date,who,dive,vals))
    print("left padding in seconds",left//M)
    print("rule or ms, median fraction, quick, signed late, total, kept half")
    for k,data in rows.items():
        x,y,u,v,s,*_=contrast(data,0)
        if k==0 and left==0:
            assert abs(s-.038910109)<1e-9
        print(k,f"{median(fractions[k]):.7g} {x:+.7f} {y-v:+.7f} {s:+.7f}",
              s>=.173399/2)


if __name__=="__main__":
    data=inputs(*sys.argv[1:])
    for left in (0,2*M):
        run(data,left)
