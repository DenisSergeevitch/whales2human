"""Independent order enumeration, exact Fraction sign-tail and dense bound check."""
import argparse, itertools, json, math
from pathlib import Path
from fractions import Fraction
from decimal import Decimal, localcontext
import numpy as np
import score
FS=[Fraction(1,16),Fraction(1,8),Fraction(1,4),Fraction(1,2),Fraction(3,4),Fraction(1)]
# Enumerate through a tree of literal wealth updates. Walk every length-16
# path, counting crossings by number of positive signs. No DP state merging.
def count_paths(bound,margin,naive=False):
    N=16; winners=[0]*(N+1); finals=[0]*(N+1); nodes=0
    bound=Fraction(str(bound)); margin=Fraction(str(margin)); delta=Fraction(3,50)
    factor={sign:[1+f*(sign*delta-margin)/(bound+margin) for f in FS] for sign in (1,-1)}
    sign_cut={}
    for n in range(8,N+1):
        sign_cut[n]=[20*sum(math.comb(n,j) for j in range(k,n+1))<=2**n for k in range(n+1)]
    def go(n,k,w,ever):
        nonlocal nodes
        nodes+=1
        if n>=8:
            now=sign_cut[n][k] if naive else sum(w)>=120
        else:now=False
        ever=ever or now
        if n==N:
            winners[k]+=int(ever);finals[k]+=int(now);return
        for sign in (-1,1):
            go(n+1,k+int(sign==1),w if naive else [a*b for a,b in zip(w,factor[sign])],ever)
    go(0,0,[Fraction(1)]*6,False)
    assert nodes==2**17-1
    return winners,finals
def prob(count,p):
    p=Fraction(str(p)) if p!=7/12 else Fraction(7,12)
    return float(sum(c*p**i*(1-p)**(16-i) for i,c in enumerate(count)))
def reverse_crossing(bound,margin,p,horizon,naive=False):
    # Separate backward recurrence for the full 192/384 horizon. Decimal
    # thresholds from exact fractional bet factors, no forward mass pruning.
    with localcontext() as ctx:
        ctx.prec=60
        D=lambda x: Decimal(x.numerator)/Decimal(x.denominator)
        b=Fraction(str(bound)); m=Fraction(str(margin)); delta=Fraction(3,50)
        prob=Decimal(str(p)); one=Decimal(1); zero=Decimal(0)
        ups=[]; downs=[]
        if not naive:
            for f in FS:
                u=D(1+f*(delta-m)/(b+m));v=D(1+f*(-delta-m)/(b+m))
                ups.append([u**j for j in range(horizon+1)])
                downs.append([v**j for j in range(horizon+1)])
        def reject(n,k):
            if n<8:return False
            if naive:
                return 20*sum(math.comb(n,j) for j in range(k,n+1))<=2**n
            return sum(ups[i][k]*downs[i][n-k] for i in range(6))>=120
        # Cache exact integer-tails rather than recomputing combinations.
        if naive:
            cuts={}
            for n in range(8,horizon+1):
                tail=0;cut=n+1
                for k in range(n,-1,-1):
                    tail+=math.comb(n,k)
                    if 20*tail<=2**n:cut=k
                    else:break
                cuts[n]=cut
            def reject(n,k):return n>=8 and k>=cuts[n]
        nxt=[one if reject(horizon,k) else zero for k in range(horizon+1)]
        for n in range(horizon-1,-1,-1):
            nxt=[one if reject(n,k) else (one-prob)*nxt[k]+prob*nxt[k+1] for k in range(n+1)]
        return float(nxt[0])
def run():
    checks=[]
    for b in [.19,1.]:
        for m in [0.,.01]:
            c,f=count_paths(b,m)
            for p in [.5,.65]:
                a,z=prob(c,p),prob(f,p)
                expect=score.exact(p,b,m,[16])["16"]
                assert abs(a-expect["crossing"])<1e-12 and abs(z-expect["final_only"])<1e-12
                checks.append({"bound":b,"margin":m,"p":p,"crossing":a,"final_only":z,"max_difference":max(abs(a-expect["crossing"]),abs(z-expect["final_only"]))})
    c,f=count_paths(1.,0.,True)
    for p in [.5,.65]:
        a,z=prob(c,p),prob(f,p);expect=score.exact(p,1,0,[16],True)["16"]
        assert abs(a-expect["crossing"])<1e-12 and abs(z-expect["final_only"])<1e-12
        checks.append({"naive":True,"p":p,"crossing":a,"final_only":z,"max_difference":max(abs(a-expect["crossing"]),abs(z-expect["final_only"]))})
    # All 1001x1001 probability grid coordinates within fixed cap; compare
    # direct two squared losses at each binary outcome. Endpoint reaches .19.
    p=np.arange(1001)/1000
    a=p[:,None];b=p[None,:];eligible=np.abs(a-b)<=.10000000000001
    max_abs=max(float(np.max(np.abs((a-y)**2-(b-y)**2)[eligible])) for y in [0,1])
    assert abs(max_abs-.19)<1e-12
    full=[]
    for b,m,p,h,naive in [(.19,0,.65,192,False),(1.,0,.65,192,False),(.19,0,.5,384,False),(1.,0,.5,384,False),(1.,0,.5,384,True)]:
        z=reverse_crossing(b,m,p,h,naive)
        expected=score.exact(p,b,m,[h],naive)[str(h)]["crossing"]
        assert abs(z-expected)<1e-12
        full.append({"bound":b,"margin":m,"p":p,"horizon":h,"naive":naive,"crossing":z,"difference":abs(z-expected)})
    return {"paths_per_rule":65536,"rules":5,"checks":checks,"full_backward_decimal":full,"grid_points_within_cap":int(eligible.sum()),"max_abs_Brier_gain":max_abs}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(),indent=2,sort_keys=True)+"\n")
