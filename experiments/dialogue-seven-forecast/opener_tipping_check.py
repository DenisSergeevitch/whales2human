"""Independent minimum-residual dynamic program for exactly k flips."""
import sys,json,math
from collections import Counter
def check(rr,item,fixed):
    n=Counter(r["date"] for r in rr);threshold=item["threshold"];d=item["direction"]
    # Residual is baseline*(1-T) - added.
    def pair(r):
        w=2/(len(n)*n[r["date"]]);return [w*((1-threshold)*(r["p0"]-h)**2-(r["p1"]-h)**2) for h in (0,1)]
    base=[];increments=[]
    for r in rr:
        z=pair(r);known=r["status"]=="retained" or (fixed and r["y"] is not None)
        if not known:base.append(min(z));continue
        h=r["y"];base.append(z[h])
        if r["status"]=="retained" and (d=="either" or (d=="H0_to_H1" and h==0) or (d=="H1_to_H0" and h==1)):
            increments.append(z[1-h]-z[h])
    init=math.fsum(base);assert abs(item["initial_min_residual"]-init)<1e-9
    # DP: minimum additive residual for exactly k flips over the accepted labels.
    dp=[0.]
    for delta in increments:
        dp=[min(dp[k] if k<len(dp) else math.inf,dp[k-1]+delta if k>0 else math.inf) for k in range(len(dp)+1)]
    feasible=[i for i,x in enumerate(dp) if init+x<=0]
    k=min(feasible) if feasible else None
    assert k==item["minimum_flips"],(k,item)
    expected=init+(dp[k] if k is not None else min(dp))
    assert abs(expected-item["final_residual"])<1e-9,(expected,item["final_residual"])
    return k
def main(b,t):
    obj=json.load(open(b));tip=json.load(open(t));out={}
    for key,tests in tip.items():
        rr=[r for r in obj["case_predictions"] if not key.startswith("without_largest") or r["date"]!=obj["largest_date"]]
        out[key]=[check(rr,item,key.endswith("recorded_fixed")) for item in tests]
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=="__main__":main(*sys.argv[1:])
