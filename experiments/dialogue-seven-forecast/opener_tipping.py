"""Fixed-predictor evaluation-label tipping points following the opener bounds."""
import sys,json,math
from collections import Counter
def run(rows,recorded_fixed,threshold,direction):
    n=Counter(r["date"] for r in rows)
    def losses(r,h):
        w=1/(len(n)*n[r["date"]]);b=2*w*(r["p0"]-h)**2;a=2*w*(r["p1"]-h)**2
        return b,a,b-a-threshold*b
    y=[];opts=[];allowed=0;free=0
    for i,r in enumerate(rows):
        fixed=r["status"]=="retained" or (recorded_fixed and r["y"] is not None)
        if fixed:h=r["y"]
        else:
            h=min([0,1],key=lambda h:losses(r,h)[2]);free+=1
        y.append(h)
        if r["status"]=="retained" and (direction=="either" or (direction=="H0_to_H1" and h==0) or (direction=="H1_to_H0" and h==1)):
            allowed+=1
            drop=losses(r,h)[2]-losses(r,1-h)[2]
            if drop>0:opts.append((drop,r["anchor"],i))
    def total():
        b=sum(losses(r,h)[0] for r,h in zip(rows,y))
        a=sum(losses(r,h)[1] for r,h in zip(rows,y))
        return b,a,b-a-threshold*b
    start=total()[2];changed=[]
    for drop,anchor,i in sorted(opts,key=lambda x:(-x[0],x[1])):
        if total()[2]<=0:break
        old=y[i];y[i]=1-old
        changed.append({"anchor":anchor,"date":rows[i]["date"],"from":old,"to":y[i],"residual_decrease":drop})
    b,a,res=total()
    return dict(n=len(rows),free=free,allowed=allowed,adverse=len(opts),threshold=threshold,direction=direction,
                initial_min_residual=start,minimum_flips=len(changed) if res<=0 else None,applied=changed,
                final_residual=res,baseline=b,added=a,gain=b-a,relative=(b-a)/b if b>0 else None,
                unknown_assignment=[[r["anchor"],y[i]] for i,r in enumerate(rows)
                                    if r["status"]!="retained" and not (recorded_fixed and r["y"] is not None)])
def main(path):
    obj=json.load(open(path));rr=obj["case_predictions"];out={}
    for key in ("primary","recorded_fixed","without_largest","without_largest_recorded_fixed"):
        z=[r for r in rr if not key.startswith("without_largest") or r["date"]!=obj["largest_date"]]
        out[key]=[run(z,key.endswith("recorded_fixed"),T,d) for T in (0.,.02) for d in ("H0_to_H1","H1_to_H0","either")]
    print(json.dumps(out,sort_keys=True,indent=2,allow_nan=False))
if __name__=="__main__":main(sys.argv[1])
