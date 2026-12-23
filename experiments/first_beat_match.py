"""Descriptive control windows at comparable points in a calling cycle."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import first_beat as fb  # noqa: E402

D,O=map(Path,sys.argv[1:])
v=pd.read_csv(O/"features.csv")
p=v[v.direction=="in"]
c=p[p.real.eq(1)].sort_values("t").drop_duplicates("next_id")
z=p[p.real.eq(0)&p.a_age.gt(.25)]
options=[]
for i in c[c.a_age.gt(.25)].itertuples():
    h=z[(z.tag==i.tag)&(z.rec==i.rec)&(z.next_id!=i.next_id)&((z.due<=.25)==(i.due<=.25))]
    for j in h.itertuples():
        delta=(abs(i.period-j.period)/.25,abs(i.elapsed-j.elapsed)/.25,abs(i.a_age-j.a_age))
        if max(delta)<=1+1e-8:
            options.append((sum(delta),i.Index,j.Index))
results=[]
for disjoint in [False,True]:
    used=set()
    probes=set()
    for score,i,j in sorted(options):
        x,y=v.loc[i],v.loc[j]
        if x.next_id in used or y.next_id in probes:
            continue
        if disjoint and (x.next_id in probes or y.next_id in used):
            continue
        used.add(x.next_id)
        probes.add(y.next_id)
        results.append(dict(disjoint=int(disjoint),day=x.day,rec=x.rec,score=score,uid=x.uid,
                            cue_target=int(x.next_id),control_target=int(y.next_id),control_t=y.t,
                            elapsed_delta=x.elapsed-y.elapsed,period_delta=x.period-y.period,
                            age_delta=x.a_age-y.a_age,due=int(x.due<=.25),real=x.wait,probe=y.wait,
                            cue_hit=int(x.soon),probe_hit=int(y.soon)))
s=pd.DataFrame(results)
s.to_csv(O/"matched.csv",index=False)
for key,t in s.groupby("disjoint"):
    for label,q in [("all",t),("due",t[t.due==1]),("omit 061b",t[t.day!="2015-03-02"])]:
        print(key,label,len(q),q.day.nunique(),q.rec.nunique(),"by 250ms",
              q.cue_hit.sum(),q.probe_hit.sum(),"equal date",
              q.groupby("day")[["cue_hit","probe_hit"]].mean().mean().round(4).to_list(),
              "median signed",round((q.real-q.probe).median(),5))
blocks,_=fb.load(D)
sound=v[v.real.eq(1)&v.direction.eq("out")&v.band0.notna()].copy()
for r in sound.itertuples():
    prev=[p for p in blocks[r.tag,r.rec] if p.valid and p.role==1 and p.g and p.g[0]>fb.L
          and p.t+p.g[0]<round(r.t*fb.S)]
    if prev:
        sound.loc[r.Index,"lastgap"]=prev[-1].g[0]/fb.S
sound=sound.dropna(subset=["lastgap"])
rows=[]
for day,b in sound.groupby("day"):
    train=sound[(sound.dev==1)&(sound.day!=day)]
    z=train[["second_s","soon","before2"]].to_numpy()
    a=fb.ridge(train,b,fb.SHARE+["lastgap"],z)
    h=fb.ridge(train,b,fb.SHARE+["lastgap"]+fb.BANDS,z)
    rows.append(dict(day=day,n=len(b),last=abs(b.lastgap-b.second_s).mean(),
                     timing=abs(a[:,0]-b.second_s).mean(),sound=abs(h[:,0]-b.second_s).mean()))
m=pd.DataFrame(rows)
m.to_csv(O/"caller.csv",index=False)
print("gap",m.n.sum(),m[["last","timing","sound"]].mean().to_dict())
