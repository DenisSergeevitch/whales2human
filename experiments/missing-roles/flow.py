"""T-3803. Best possible retained fraction from one specified binary chain to another.

Use positive switch probabilities <=1 as decimals or fractions.
No input files. The returned policy uses only last retained and current state.
The optional last argument is a desired retention at or below the ceiling.
"""
from fractions import Fraction as F
from sys import argv


def solve(a,b,A,B,wanted=None):
    if not all(0<v<=1 for v in (a,b,A,B)):
        raise ValueError("Both chains need positive switch rates at most one")
    params=[(a,b,A),(b,a,B)]
    skips=[max((u-x)/x,(x-u)/y) for x,y,u in params]
    best=1/(1+(B*skips[0]+A*skips[1])/(A+B))
    r=best if wanted is None else wanted
    if not 0<r<=best:
        raise ValueError(f"Retention must be positive and no greater than {best}")
    out=[]
    for (x,y,u),m in zip(params,skips):
        z=m+1/r-1/best
        d=(u-x+y*z)/(x+y)
        e=z-d
        same=(1-u)/(1-u+d) if 1-u+d else F(1)
        flip=u/(u+e)
        assert 0<=same<=1 and 0<flip<=1
        # Check via the determinant formula in coordinates relative to the last label.
        product=same*flip
        den=product+x*(1-same)*flip+y*(1-flip)*same
        assert x*flip==u*den
        # Inverting I-P(I-D) for the expected total number of candidates.
        assert (x+y+(1-x-y)*flip)==(1+z)*den
        out.append((same,flip,1+z))
    assert B*out[0][2]+A*out[1][2]==(A+B)/r
    return best,r,out


if __name__=='__main__':
    if len(argv) not in (5,6):
        raise SystemExit("python3 -I flow.py a b A B [retention]")
    best,r,out=solve(*map(F,argv[1:]))
    print("ceiling",best,"requested",r)
    for i,(same,flip,wait) in enumerate(out):
        print("last",i,"accept same",same,"accept opposite",flip,"mean steps",wait)
