"""Match at exactly the same elapsed time in a different wearer cycle."""
from itertools import product
from pathlib import Path
import sys
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import first_beat as fb  # noqa: E402

D,O=map(Path,sys.argv[1:])
v=pd.read_csv(O/"features.csv")
u=v[(v.direction=="in")&v.real.eq(1)].sort_values("t").drop_duplicates("next_id")
blocks,marks=fb.load(D)
options=[]
for r in u[u.a_age>.25].itertuples():
    block=blocks[r.tag,r.rec]
    w=[x for x in block if x.role==1 and x.valid]
    for a,b,c in zip(w,w[1:],w[2:]):
        if c.uid==r.next_id or abs((b.t-a.t)/fb.S-r.period)>.25000001:
            continue
        t=b.t+round((r.elapsed-.01)*fb.S)
        if c.t<=t+fb.L or c.t>t+fb.L+6*fb.S:
            continue
        q,status=fb.trial(block,t,None,marks[r.tag],{})
        if status!="scored" or q["a_age"]<=.25 or abs(q["a_age"]-r.a_age)>1:
            continue
        assert q["next_id"]==c.uid and abs(q["elapsed"]-r.elapsed)<1e-8
        if (q["due"]<=.25)!=(r.due<=.25):
            continue
        delta=abs(q["period"]-r.period)
        cost=delta/.25+abs(q["a_age"]-r.a_age)
        options.append(dict(score=cost,uid=r.uid,day=r.day,rec=r.rec,real=r.wait,
                            probe=q["wait"],at=t/fb.S,b0=b.uid,case_id=int(r.next_id),
                            control_id=c.uid,delta=delta,due=int(r.due<=.25)))

results=[]
for tol in (.25,.05):
    for distinct in (False,True):
        treated=set()
        controls=set()
        for row in sorted(options,key=lambda x:(x["score"],x["uid"],x["control_id"])):
            i,j=row["case_id"],row["control_id"]
            if row["delta"]>tol+1e-9 or i in treated or j in controls:
                continue
            if distinct and (i in controls or j in treated):
                continue
            treated.add(i)
            controls.add(j)
            results.append(dict(**row,tol=tol,distinct=int(distinct)))
z=pd.DataFrame(results)
z.to_csv(O/"phase.csv",index=False)
daily=[]
for (tol,distinct),group in z.groupby(["tol","distinct"]):
    for start in [0,.25]:
        e=group[["real","probe"]]
        h=((e>start)&(e<=start+.25)).astype(int)
        d=h.groupby(group.day).mean()
        dif=d.real-d.probe
        signs=np.array(list(product([-1,1],repeat=len(dif))))
        prob=(signs@dif.to_numpy()>=dif.sum()-1e-10).mean()
        print(tol,distinct,start,len(group),len(d),int(h.real.sum()),int(h.probe.sum()),
              "date gain",round(dif.mean(),4),"min omitted",round(dif.drop(dif.idxmax()).mean(),4),
              "tail",round(prob,4))
        for day,b in h.groupby(group.day):
            daily.append(dict(tolerance=tol,distinct=distinct,start=start,day=day,
                              n=len(b),real=b.real.sum(),control=b.probe.sum()))
pd.DataFrame(daily).to_csv(O/"phase-days.csv",index=False)
