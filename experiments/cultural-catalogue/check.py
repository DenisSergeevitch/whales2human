"""Independent numerical check of one companion track (no shared scorer code)."""
import csv,json,math,sys
from collections import Counter,defaultdict
from statistics import median,mean
from datetime import datetime
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);out={'culture':json.load(open(sys.argv[2]))}
def rows(n):return list(csv.DictReader((root/n).open(encoding="utf-8-sig")))
def num(s):
    try:return float(s)
    except ValueError:return math.nan

def culture():
    # Build unique donor events instead of counting rows, independently of scorer's loops.
    raw=rows("DominicaCodas.csv");counts=Counter(int(x["codaNUM2018"]) for x in raw);events=set();effort=Counter()
    for x in raw:
        try:
            k=int(x["codaNUM2018"]);n=int(x["nClicks"]);i=x["IDN"].strip()
            c,u,t=(x[z].strip() for z in ("Clan","Unit","CodaType"))
            if not 1<=k<=4930 or counts[k]!=1 or not 3<=n<=10 or len(i)!=4 or not i.isdigit() or i in ("0000","9999"):continue
            if any(not q or q.lower() in ("unknown","na","nan","0") for q in (c,u,t)) or "NOISE" in t.upper():continue
            if any(not math.isfinite(num(x["ICI"+str(j)])) or num(x["ICI"+str(j)])<.015 for j in range(1,n)):continue
            d=datetime.strptime(x["Date"].replace("-","/"),"%d/%m/%Y").date()
        except (ValueError,KeyError):continue
        events.add((i,d,c,u,t));effort[i,d]+=1
    assert sum(effort.values())==out["culture"]["flow"]["eligible_named_rows"]
    trials=defaultdict(list)
    for i,d,c,u,t in events:trials[i,d.year].append(d)
    case=[]
    for (i,y),dates in trials.items():
        eligible=sorted({d for d in dates if effort[i,d]>=5})
        if not eligible:continue
        day=eligible[0];prior=[e for e in events if e[0]==i and e[1]<day]
        if len({e[1] for e in prior})<3:continue
        current=[e for e in events if e[0]==i and e[1]==day]
        lab={(e[2],e[3]) for e in prior+current}
        if len(lab)!=1:continue
        c,u=next(iter(lab));past=[e for e in events if e[0]!=i and e[1]<day and e[2]==c];same=[e for e in past if e[3]==u];other=[e for e in past if e[3]!=u]
        if min(len({(e[0],e[1]) for e in z}) for z in (same,other))<3:continue
        p,s,o=[Counter(e[2] for e in {(a,b,t) for a,b,c,u,t in z}) for z in (past,same,other)]
        choices=set(p)-{e[4] for e in prior};novel={e[4] for e in current}&choices
        if not novel:continue
        den=[sum(1+z[t] for t in choices) for z in (p,s,o)]
        losses=[]
        for t in novel:
            a,b,c=[(1+z[t])/d for z,d in zip((p,s,o),den)]
            losses.append([-math.log(x) for x in (a,(a+b)/2,(a+c)/2)])
        case.append((y,u,len(novel),[mean(v) for v in zip(*losses)]))
    assert len(case)==out["culture"]["focal_years"] and sum(c[2] for c in case)==out["culture"]["novel_type_targets"]
    by=defaultdict(list)
    for y,u,n,l in case:by[y].append(l)
    means=[mean(mean(v[j] for v in rs) for rs in by.values()) for j in range(3)]
    err=max(abs(x-y) for x,y in zip(means,out["culture"]["log_loss"]))
    assert err<1e-10,err
    return {"focal_years":len(case),"targets":sum(c[2] for c in case),"max_difference":err}
print(json.dumps({'culture':culture(),"status":"PASS"},indent=2))
