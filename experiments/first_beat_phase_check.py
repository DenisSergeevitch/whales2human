"""Independently rebuild exact-phase matched pairs using integer times."""
import csv
from collections import defaultdict
from bisect import bisect_left,bisect_right
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import first_beat_recount as source  # noqa: E402

D,O=map(Path,sys.argv[1:])
U,M=source.U,source.M
options=[]
for block,marks,limit in source.load(D/"dswp-2014-2016-retagged-maor-2025.csv"):
    other=[c.t for c in block if c.valid and c.role!=1]
    w=[c for c in block if c.valid and c.role==1]
    ids={c.uid:c for c in block}
    def age(t):
        k=bisect_left(other,t)
        return min(12*U,t-other[k-1]) if k else 12*U
    used=set()
    for r in source.check(block,marks,limit):
        if r["status"]!="scored" or r["mode"]!="to_wearer" or r["target"] in used:
            continue
        used.add(r["target"])
        x=ids[r["uid"]]
        last=ids[r["prior2"]]
        p=last.t-ids[r["prior1"]].t
        elapsed=x.t-last.t
        cue_age=age(x.t)
        if cue_age<=250*M:
            continue
        gap=x.marks[1]-x.t
        lag=ids[r["target"]].t-x.t
        for a,b,y in zip(w,w[1:],w[2:]):
            t=b.t+elapsed
            period=b.t-a.t
            if (not U<=period<=8*U or abs(period-p)>250*M
                or (p-elapsed<=260*M)!=(period-elapsed<=260*M)
                or y.uid==r["target"] or not 10*M<y.t-t<=6*U+10*M or y.t>=limit):
                continue
            if bisect_left(marks,t-10*M)!=bisect_right(marks,t+10*M):
                continue
            if not source.isolated(marks,y.t,2*M) or age(t)<=250*M or abs(age(t)-cue_age)>U:
                continue
            options.append(dict(cost=4*abs(p-period)+abs(age(t)-cue_age),day=x.day,
                                uid=x.uid,target=r["target"],control=y.uid,
                                delta=abs(period-p),gap=gap,lag=lag,shadow=y.t-t))
with (O/"phase.csv").open() as f:
    reference=list(csv.DictReader(f))
ledger=[]
for tol in [250,50]:
    for strict in [0,1]:
        left,right=set(),set()
        pairs=[]
        for entry in sorted(options,key=lambda r:(r["cost"],r["uid"],r["control"])):
            i,j=entry["target"],entry["control"]
            if (entry["delta"]>tol*M or i in left or j in right or (strict and (i in right or j in left))):
                continue
            left.add(i)
            right.add(j)
            pairs.append(entry)
        ref=[r for r in reference if int(r["distinct"])==strict and float(r["tol"])*1000==tol]
        assert {(r["uid"],r["target"],r["control"]) for r in pairs}=={
            (int(z["uid"]),int(z["case_id"]),int(z["control_id"])) for z in ref}
        def counts(rows):
            return len(rows),sum(r["lag"]<=260*M for r in rows),sum(r["shadow"]<=260*M for r in rows),sum(
                r["lag"]<r["gap"] for r in rows),sum(r["shadow"]<r["gap"] for r in rows)
        print(tol,strict,counts(pairs))
        if tol==250 and strict:
            print("later dates",counts([r for r in pairs if r["day"]>="2015-04-01"]))
            print("in first window and before second",sum(r["lag"]<=260*M and r["lag"]<r["gap"] for r in pairs))
            ledger=pairs
source.output(O/"matched-ns.csv",ledger)
