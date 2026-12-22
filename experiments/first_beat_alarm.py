"""Audit denominators, ordinary pace and the proxy prediction 'before click two'."""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import first_beat as fb  # noqa: E402

D,O=map(Path,sys.argv[1:])
tab=pd.read_csv(O/"opportunities.csv")
a=pd.read_csv(O/"advance.csv")
m=tab[(tab.direction=="in")&tab.due.notna()].copy()
m["alarm"]=m.due<=.25
m["ordinary"]=False
for day,b in m.groupby("day"):
    ordinary=a[(a.dev==1)&(a.day!=day)].observed.median()
    m.loc[b.index,"ordinary"]=ordinary-b.elapsed<=.25
q=m[m.status=="scored"].sort_values("t")
u=q.drop_duplicates("next_id").copy()
clean=u[~u[["disputed","intervening","ongoing","prior_ambiguous","bad_train"]].any(axis=1)]
rows=[]
for label,frame in [("all",q),("unique",u),("clean",clean),("omit",u[u.tag!="061b"])]:
    for split,r in [("both",frame),("dev",frame[frame.dev==1]),("later",frame[frame.dev==0])]:
        for rule in ("alarm","ordinary"):
            for name,b in [("flag",r[r[rule]]),("other",r[~r[rule]]),("exclusive",r[r[rule]&~r["ordinary" if rule=="alarm" else "alarm"]])]:
                rows.append(dict(scope=label,split=split,rule=rule,group=name,n=len(b),
                                 early=int(b.before2.sum()),soon=int(b.soon.sum())))
pd.DataFrame(rows).to_csv(O/"comparison.csv",index=False)
blocks,marks=fb.load(D)
tests=[]
for r in m.itertuples():
    seq=blocks[r.tag,r.rec]
    x=next(z for z in seq if z.uid==r.uid)
    cutoff=x.t+fb.L
    target=next((z for z in seq if z.t>cutoff and z.role==1),None)
    stop=(fb.CUT.get(r.tag,float("inf"))-30)*fb.S
    second=x.marks[1] if x.g else 0
    fixed=cutoff+fb.S//4
    last=max((z.t for z in seq if z.t<stop and z.valid and
              fb.number(marks[r.tag],z.t,2_000_000)==1),default=0)
    def assess(end):
        if end<=cutoff or end>=stop:
            return None
        if target and abs(target.t-end)<=2_000_000:
            return None
        if target and target.t<end:
            return 1 if target.valid and fb.number(marks[r.tag],target.t,2_000_000)==1 else None
        return 0 if last>end else None
    tests.append(dict(day=r.day,uid=r.uid,alarm=r.alarm,ordinary=r.ordinary,status=r.status,
                      extended=int(last>max(second,fixed) and second>cutoff),
                      early=assess(second),soon=assess(fixed)))
tests=pd.DataFrame(tests)
tests.to_csv(O/"censor.csv",index=False)
for lab,group in [("all",tests),("extended",tests[tests.extended==1])]:
    for alarm,g in group.groupby("alarm"):
        print(lab,"flag",alarm,len(g),[(k,int(g[k].sum()),int(g[k].isna().sum())) for k in ("early","soon")])

v=pd.read_csv(O/"features.csv")
v=v[(v.real==1)&v.band0.notna()&(v.direction=="out")]
metrics=[]
for day,block in v.groupby("day"):
    train=v[(v.dev==1)&(v.day!=day)]
    z=train[["second_s","soon","before2"]].to_numpy()
    for label,cols in [("history",fb.SHARE),("sound",fb.SHARE+fb.BANDS)]:
        pred=fb.ridge(train,block,cols,z)
        val=abs(pred[:,0]-block.second_s)
        metrics.append(dict(day=day,dev=block.dev.iloc[0],model=label,n=len(block),gap_mae=val.mean(),
                            soon_brier=np.mean((pred[:,1]-block.soon)**2),
                            early_brier=np.mean((pred[:,2]-block.before2)**2)))
s=pd.DataFrame(metrics)
s.to_csv(O/"own-gap.csv",index=False)
print(s.groupby("model")[["gap_mae","soon_brier","early_brier"]].mean())
print(s.groupby(["model","dev"])[["gap_mae","soon_brier","early_brier"]].mean())
