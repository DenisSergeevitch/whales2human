"""Prospective synthetic exact coverage+win assurance for three correlated claims."""
import math,json
import numpy as np
from scipy.stats import binom
CAP=2000;ALPHA=.05/3;COVERAGES=(1.,.9,.8);WIN_RATES=(.60,.65,.70,.75);TARGETS=(.8,14/15)
def threshold(n):
    k=int(binom.isf(ALPHA,n,.5))+1
    assert binom.sf(k-1,n,.5)<=ALPHA+1e-14 and binom.sf(k-2,n,.5)>ALPHA-1e-14
    return k
def power(n,k,c,p):
    cmin=(4*n+4)//5
    if k>n:return 0.
    if c==1:return float(binom.sf(k-1,n,p))
    x=np.arange(max(cmin,k),n+1)
    return float(binom.pmf(x,n,c)@binom.sf(k-1,x,p))
def main():
    report={"hypothetical_only":True,"cap":CAP,"alpha_per_claim":ALPHA,"target_marginal_for_joint":14/15,"cases":{}}
    for c in COVERAGES:
        for p in WIN_RATES:
            key=f"{c:.2f}/{p:.2f}";r=dict(coverage=c,conditional_win=p);pick=[None,None];best=(-1.,0)
            for n in range(1,CAP+1):
                k=threshold(n);v=power(n,k,c,p)
                if v>best[0]:best=v,n
                for j,t in enumerate(TARGETS):
                    if pick[j] is None and v>=t:
                        null=power(n,k,c,.5)
                        pick[j]=dict(n=n,wins=k,min_covered=(4*n+4)//5,power=v,joint_lower=max(0.,3*v-2),null=null,family_null_upper=min(1.,3*null))
                if all(q is not None for q in pick):break
            r.update(marginal80=pick[0],joint80=pick[1],max_power_searched=best[0],max_power_n=best[1],searched_through=n)
            report["cases"][key]=r
    print(json.dumps(report,sort_keys=True,separators=(",",":"),allow_nan=False))
if __name__=="__main__":main()
