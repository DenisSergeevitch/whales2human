"""A mixture of two explicit finite adaptive policies. All weights are rational."""
from fractions import Fraction as F
from pathlib import Path
from decimal import Decimal,localcontext
import subprocess

DEN=1<<30


def witness(binary,n=614,k=128,span=66):
    m=span*k
    with localcontext() as ctx:
        ctx.prec=45
        G=Decimal(11)/9
        r=G**(Decimal(1)/k)
        spec=[f"{m} {k} {n}"]
        for d in range(1,k):
            t=r**d
            x=(G-t)/(G-1)
            p,q=1+int(DEN*x/t),int(DEN*x)
            assert 0<p<q<DEN and 9*q*(DEN-p) <= 11*p*(DEN-q)
            spec.append(f"{p} {q}")
        # Approximate priorities play no role in validating a selected rule.
        z=r**(-m-k)
        for _ in range(-m-k,m+k+1):
            spec.append(str(max(0,int(DEN*(1-z)))))
            z*=r
    run=subprocess.run([str(Path(binary).resolve())],input="\n".join(spec)+"\n",check=True,
                       capture_output=True,text=True,timeout=240)
    pairs=[tuple(map(int,s.split())) for s in run.stdout.splitlines()]
    assert [r[0] for r in pairs]==list(range(-m,m+1))
    assert all(0<=a<=DEN and 0<=b<=DEN for _,a,b in pairs)
    # Mix two neighboring policies to respect the size using the upper risks.
    candidates=[]
    for (i,a,b),(j,c,d) in zip(pairs,pairs[1:]):
        if 20*a>=DEN>=20*c and a>c:
            rho=(F(DEN,20)-c)/(a-c)
            assert 0<=rho<=1 and (rho*a+(1-rho)*c)/DEN==F(1,20)
            candidates.append(((rho*b+(1-rho)*d)/DEN,i,rho))
    val,i,rho=max(candidates)
    return dict(n=n,k=k,span=span,den=DEN,states=pairs[m+i:m+i+2],
                first_weight=str(rho),power_lower=str(val),power=float(val))
