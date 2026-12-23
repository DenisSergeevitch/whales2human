"""Case-level chronology. Read S01 to challenge S19A and S06 to examine shared movement."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import csv
import sys
import numpy as np
from scipy.io import loadmat
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import skipped as core
from skipped_score import enrich

D,M,L,O=map(Path,sys.argv[1:])
manifest={}
for name in ["inputs.sha256","recipient-pace.sha256"]:
    for line in Path(__file__).with_name(name).read_text().splitlines():
        h,f=line.split()
        manifest[f]=h
source="S01/sperm-whale-dialogues.csv"
core.verify(L/source,manifest[source])
s01=defaultdict(list)
with (L/source).open(encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        s01[r["REC"][:6]].append((float(r["TsTo"]),int(r["Whale"])))

blocks={g[0].rec:{x.uid:x for x in g} for g in core.read(D,M)}
records=enrich(O/"primary"/"forecast.csv",blocks)
weak=enrich(O/"short"/"forecast.csv",blocks)
ids={(r["rec"],r["b"]) for r in records if r["status"]=="score" and r["exposure"]=="skip"}
print("One-interval apparent skips: (source, direction, also selected by full rule, B before)")
print(Counter((r["source"],r["direction"],(r["rec"],r["b"]) in ids,r["before"]) for r in weak
              if r["status"]=="score" and r["exposure"]=="skip"))
for q in (records,weak):
    for src in ["S19A","S04"]:
        for di in ["to_wearer","from_wearer"]:
            v=[r for r in q if r["source"]==src and r["direction"]==di and
                    not any(r[k] for k in ("bad","dual","collision"))]
            definite=[r for r in v if r["exposure"]=="skip" and r["astatus"]=="good"]
            unknown=[r for r in v if r["astatus"]!="good"]
            known=[r for r in definite if r["bstatus"]=="good"]
            print("forecast",len(q),src,di,len(v),"A unknown",len(unknown),"skip",len(definite),
                  "verified order",sum(r["before"] for r in known),len(known))
cases,chronology=[],[]
for r in records:
    if (r["rec"],r["b"]) not in ids:
        continue
    rec=r["rec"]
    v=blocks[rec]
    x={k:r[k] for k in ("source","day","rec","direction","a","b","na","nb",
        "dueA","dueB","A","B","nextA","nextB","pa","pb","before","response","strict","after","distinct")}
    ah,bh=[[v[int(k)] for k in r[key].split()] for key in ["ah","bh"]]
    near=[z for z in v.values() if min(ah[0].t,bh[0].t)<=z.t<=max(v[r["na"]].t,v[r["nb"]].t)]
    x["any_slot"]=sum(r["start_slot"]<=t/core.S<=r["end_slot"] for z in v.values() for t in z.marks)
    x["beyond_slot"]=r["nextB"]-r["end_slot"]
    x["double_error"]=r["errorA"]-r["pa"]
    x["from_pred_B"]=r["errorB"]
    x["B_lead"]=r["nextA"]-r["nextB"]
    marks=sorted((t,z.uid) for z in v.values() for t in z.marks)
    collisions={i for (t,a),(u,b) in zip(marks,marks[1:]) if u-t<=2_000_000 and a!=b for i in [a,b]}
    x["train_overlap"]=" ".join(str(z.uid) for z in near if z.uid in collisions)
    for symbol,hist in [("A",ah),("B",bh)]:
        fst=(hist[1].t-hist[0].t)/core.S
        snd=(hist[2].t-hist[1].t)/core.S
        x[symbol+"_interval1"],x[symbol+"_interval2"]=fst,snd
        x[symbol+"_linear"]=r[symbol]+2*snd-fst
        nxt=[z for z in v.values() if z.t>hist[-1].t and z.role==hist[-1].role][:2]
        assert nxt[0].uid==r["n"+symbol.lower()]
        x[symbol+"_clicks"]=" ".join(str(len(z.marks)) for z in hist+nxt)
        if len(nxt)==2:
            x[symbol+"2"]=nxt[1].t/core.S
            x[symbol+"2_ok"]=int(nxt[1].good)
            period=r["p"+symbol.lower()]
            x[symbol+"2_phase"]=x[symbol+"2"]-r[symbol]-(3 if symbol=="A" else 2)*period
            x[symbol+"2_reset"]=x[symbol+"2"]-r["next"+symbol]-period
        for seq,z in enumerate(hist+nxt,start=-2):
            chronology.append(dict(rec=rec,anchor=r["b"],role=symbol,sequence=seq,uid=z.uid,
                 onset=z.t/core.S,relative=z.t/core.S-r["B"],clicks=len(z.marks),usable=int(z.good)))
    if r["source"]=="S19A":
        l=s01["sw"+r["tag"]]
        x["legacy_n"]=len(l)
        x["legacy_linked"]=sum(any(abs(t-z.t/core.S)<.002 and w==z.role for t,w in l)
                                   for z in ah+bh+[v[r["na"]],v[r["nb"]]])
        x["legacy_extra"]=" ".join(str(t) for t,w in l if w==r["ar"] and r["A"]+.002<t<r["nextA"]-.002)
        file="S06/sw"+r["day"][2:4]+"_"+r["tag"]+"prh10.mat"
        core.verify(D/file,manifest[file])
        raw=loadmat(D/file,squeeze_me=True,variable_names=["p","fs"])
        p,fs=raw["p"],float(raw["fs"])
        pressure=lambda t: float(np.interp(t*fs,np.arange(len(p)),p))
        for key in ["B","dueA","dueB","nextA","nextB"]:
            x["depth_"+key]=pressure(r[key])
        x["dz_prior5"]=pressure(r["B"])-pressure(r["B"]-5)
        x["dz_toB"]=pressure(r["nextB"])-pressure(r["B"])
    cases.append(x)
    print(rec,r["b"],"double error, B delay, trend miss, B lead, A second phase, A reset, B second phase",
          *(round(y,3) for y in (x["double_error"],r["errorB"],r["nextB"]-x["B_linear"],x["B_lead"],
              x.get("A2_phase",np.nan),x.get("A2_reset",np.nan),x.get("B2_phase",np.nan))),
          x["train_overlap"],x.get("legacy_linked"),x.get("legacy_extra"))
core.save(O/"primary"/"context.csv",cases)
core.save(O/"primary"/"chronology.csv",chronology)
