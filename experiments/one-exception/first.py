"""Independent count of a missed first defect by subtraction at the looks."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hard import earliest,rosters


def subtract(n,k,looks,credit=0):
    # unweighted counts. Place d of the k defects in the prefix,
    # f flags among these d but never on the first defect.
    seen=[]
    total=0
    for f,t in enumerate(looks[credit:]):
        layer=[]
        for d in range(k+1):
            alive=comb(t,d)*comb(max(0,d-1),f)
            for j,(u,ways) in enumerate(seen):
                for a,v in enumerate(ways[:d+1]):
                    # if a=0 the first defect is still ahead
                    eligible=d-a-int(a==0 and d>0)
                    if eligible>=f-j and v:
                        alive-=v*comb(t-u,d-a)*comb(eligible,f-j)
            assert alive>=0
            layer.append(alive)
            total+=alive*4**f*comb(n-t,k-d)*5**(k-d-int(d==0))
        seen.append((t,layer))
    return F(total,comb(n,k)*5**(k-1))


if __name__=="__main__":
    for n,(k,looks) in rosters().items():
        moved={2829:152,2863:154,1563:144,1597:147}[n]
        check=[moved]+looks[1:]
        v=subtract(n,k,check)
        u=subtract(n,k,looks,credit=1)
        assert v==earliest(n,k,check) and u==earliest(n,k,looks,credit=1)
        print(n,moved,f"{float(subtract(n,k,[moved])):.10f}",f"{float(v):.10f}",f"{float(u):.10f}")
