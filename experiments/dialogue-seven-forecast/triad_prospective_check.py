"""Independent conditioning on successes (rather than coverage) and exact null threshold."""
import json,sys,math
from scipy.stats import binom
import numpy as np
def power(n,k,c,p):
    if k>n:return 0.
    w=np.arange(k,n+1)
    q=c*p
    min_other=(4*n+4)//5-w
    # Conditional on W wins, remaining n-W are covered nonwins or missing.
    more=np.where(min_other<=0,1.,binom.sf(min_other-1,n-w,c*(1-p)/(1-q)))
    return float(binom.pmf(w,n,q)@more)
def threshold(n):
    # Probability of at least k fair-coin outcomes via survival recurrence.
    # scipy's quantile is deliberately not reused.
    lo,hi=0,n+1
    while lo<hi:
        mid=(lo+hi)//2
        if binom.sf(mid-1,n,.5)<=.05/3:hi=mid
        else:lo=mid+1
    return lo
def main(path):
    r=json.load(open(path));checks=0;err=0.
    for q in r["cases"].values():
        c=q["coverage"];p=q["conditional_win"];pick=[None,None];mx=(-1.,0)
        for n in range(1,q["searched_through"]+1):
            k=threshold(n);v=power(n,k,c,p)
            if v>mx[0]:mx=v,n
            for j,t in enumerate((.8,14/15)):
                if pick[j] is None and v>=t:pick[j]=(n,k,v)
        for name,val in zip(("marginal80","joint80"),pick):
            x=q[name];assert (x is None)==(val is None)
            if x is None:continue
            n,k,v=val;assert (n,k)==(x["n"],x["wins"])
            diff=abs(v-x["power"]);err=max(err,diff);checks+=1;assert diff<1e-10
            null=power(n,k,c,.5);diff=abs(null-x["null"]);err=max(err,diff);checks+=1;assert diff<1e-10 and 3*null<=.05+1e-10
            assert abs(max(0.,3*v-2)-x["joint_lower"])<1e-10
        assert abs(mx[0]-q["max_power_searched"])<1e-10
    print(json.dumps(dict(scenarios=len(r["cases"]),minimal_n_and_null_checks=checks,max_error=err,method="condition on wins, then covered nonwins"),sort_keys=True))
if __name__=="__main__":main(sys.argv[1])
