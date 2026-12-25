"""An ordinary pace control, transport to the May worksheets and an alarm ledger."""
import hashlib
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import xlrd

sys.path.insert(0,str(Path(__file__).parent.resolve()))
import first_beat as fb  # noqa: E402

D,O,M=map(Path,sys.argv[1:])
v=pd.read_csv(O/"features.csv")
p=v[(v.real==1)&(v.direction=="in")].copy()
a=pd.read_csv(O/"advance.csv")
lag=pd.read_csv(O/"lag.csv")
g=lag.merge(p,on=["day","uid","dev"],validate="one_to_one",suffixes=("","_feat"))
blocks,_=fb.load(D)
register={r.uid:r for block in blocks.values() for r in block}
g["same"]=[int([x.role for x in blocks[r.tag,r.rec] if x.role!=1 and x.t<r.t*fb.S][-1]
               ==register[r.uid].role) for r in g.itertuples()]
g["clear"]=(g[["disputed","intervening","prior_ambiguous","ongoing","bad_train"]].sum(axis=1)==0)
g["old_period"]=np.where(g.has3.eq(1),g.period-g.prevchange,np.nan)
# Reject older periods over 8 s, including those truncated for the ridge model.
for k,r in g.iterrows():
    w=[x.t for x in blocks[r.tag,r.rec] if x.role==1 and x.t<r.t*fb.S]
    if len(w)>=3:
        g.loc[k,"old_period"]=(w[-2]-w[-3])/fb.S
controls=[]
for day,block in g.groupby("day"):
    g.loc[block.index,"typical"]=a[(a.dev==1)&(a.day!=day)].observed.median()


def score(sample,name,t):
    sub=t.copy()
    sub["typical_wait"]=(sub.typical-sub.elapsed).clip(0,6)
    sub["smoothed"]=(sub.own+sub.typical_wait)/2
    sub["older"]=(sub.own+(sub.old_period-sub.elapsed).clip(0,6))/2
    sub.loc[~sub.old_period.between(1,8),"older"]=np.nan
    for filt,z in [("all",sub),("apart",sub[sub.conflict==1])]:
        if z.empty:
            continue
        for split,b in [("all",z),("dev",z[z.dev==1]),("later",z[z.dev==0])]:
            if b.empty:
                continue
            for alt in ["own","lag","smoothed","typical_wait","older"]:
                q=b.dropna(subset=[alt])
                if q.empty:
                    continue
                daily=q[[alt,"half"]].sub(q.actual,axis=0).abs().groupby(q.day).mean()
                gain=daily[alt]-daily.half
                controls.append(dict(source=sample,guard=name,which=filt,split=split,n=len(q),
                                     dates=len(daily),alt=alt,alternative=daily[alt].mean(),
                                     midpoint=daily.half.mean(),gain=gain.mean(),wins=int((gain>0).sum()),
                                     min_omit=gain.drop(gain.idxmax()).mean()))
    if name=="base":
        sub[["day","uid","actual","own","lag","half","typical_wait","smoothed","older",
             "conflict"]].to_csv(O/(sample+"-midpoint.csv"),index=False)


score("tags","base",g)
score("tags","same",g[g.same==1])
score("tags","clear",g[g.clear])
score("tags","unique",g.sort_values("t").drop_duplicates("next_id"))

may=[]
for line in Path(__file__).with_name("first-beat-may.sha256").read_text().splitlines():
    digest,name=line.split()
    if not name.endswith(".xls"):
        continue
    path=M/name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    sheet=xlrd.open_workbook(str(path)).sheet_by_index(0)
    calls=[]
    for i in range(1,sheet.nrows):
        n,r,_,_,*values=sheet.row_values(i)
        times=[round(x*60000) for x in values if x!=""]
        assert n==len(times) and min(np.diff(times))>0
        calls.append((times[0],int(r),i+1,times))
    calls.sort()
    marks=sorted(t for a1,b1,k1,w1 in calls for t in w1)
    for j,(t,r,k,_) in enumerate(calls):
        if r or j<3 or fb.number(marks,t,600)!=1:
            continue
        prior=calls[:j]
        if [x[1] for x in prior[-2:]]!=[0,1]:
            continue
        b=[x[0] for x in prior if x[1]]
        if len(b)<2:
            continue
        period=(b[-1]-b[-2])/60000
        earlier=(b[-2]-b[-3])/60000 if len(b)>2 else np.nan
        elapsed=(t-b[-1])/60000+.01
        last=(b[-1]-prior[-2][0])/60000
        if not (1<=period<=8 and elapsed<=8.01 and last<=6):
            continue
        future=next((x for x in calls[j+1:] if x[1]),None)
        if not future or future[0]-t>360600 or fb.number(marks,future[0],120)!=1:
            continue
        own=np.clip(period-elapsed,0,6)
        other=max(0,last-.01)
        may.append(dict(day=name[2:5],dev=0,uid=f"{name}:{k}",actual=(future[0]-t-600)/60000,
                        own=own,lag=other,half=(own+other)/2,elapsed=elapsed,old_period=earlier,
                        typical=a[a.dev==1].observed.median(),conflict=int(abs(own-other)>=.5)))
if may:
    score("may","base",pd.DataFrame(may))
pd.DataFrame(controls).to_csv(O/"controls.csv",index=False)

rows=[]
for direction,s in v[v.real==1].groupby("direction"):
    for guard,x in [("all",s),("unique",s.sort_values("t").drop_duplicates("next_id"))]:
        for day,y in [*x.groupby("day"),("pooled",x),("dev",x[x.dev==1]),("later",x[x.dev==0])]:
            for label,b in [("any",y),("overdue",y[y.due<0]),("due",y[y.due.between(0,.25)]),
                            ("alarm",y[y.due<=.25]),("later",y[y.due>.25])]:
                rows.append(dict(direction=direction,guard=guard,day=day,bin=label,n=len(b),
                                 early=int(b.before2.sum()),soon=int(b.soon.sum()),
                                 false_alarm=len(b)-int(b.before2.sum()) if label=="alarm" else ""))
pd.DataFrame(rows).to_csv(O/"alarms.csv",index=False)
print("May eligible",len(may))
