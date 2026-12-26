"""Independent T-2923 SQL pair extraction + direct augmented ridge fitting."""
import csv
import hashlib
import json
import math
import sqlite3
import sys
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np

folder=Path(sys.argv[1])
db=sqlite3.connect(":memory:")
for table,file in [("tracks","listeners.csv"),("looks","looks.csv")]:
    with (folder/file).open(newline="") as f:
        reader=csv.reader(f); fields=next(reader)
        db.execute("CREATE TABLE "+table+"("+",".join('"'+x+'"' for x in fields)+")")
        db.executemany("INSERT INTO "+table+" VALUES ("+",".join("?" for _ in fields)+")",reader)

def finite(x):
    try:return math.isfinite(float(x))
    except (ValueError,TypeError):return False
db.create_function("finite",1,finite)
db.create_function("ln",1,math.log)
db.create_function("log2",1,math.log2)
q="""
WITH p AS (
 SELECT training tr,encounter e,deployment dep,CAST(moment AS REAL) t,what w,call,
 CAST(delay AS REAL) d,CAST(before AS REAL) b,CAST(strength AS REAL) s,
 CAST(last AS REAL) z,CAST(age AS REAL) a,
 CASE WHEN finite(way) THEN CAST(way AS REAL) ELSE NULL END y,caller
 FROM tracks
 WHERE ((training='1' AND what='quiet') OR (training='0' AND what IN ('bout','quiet','120 s before')))
 AND NOT EXISTS(SELECT 1 FROM looks WHERE looks.call=tracks.call AND eye='not')
 AND delay<>'' AND own_ms='' AND finite(delay) AND finite(before) AND finite(strength)
 AND finite(last) AND finite(age) AND CAST(age AS REAL)>0
), rank AS (
 SELECT *, row_number() OVER (PARTITION BY tr,e,dep,t,w,call ORDER BY d) lo,
 row_number() OVER (PARTITION BY tr,e,dep,t,w,call ORDER BY d DESC) hi,
 count(*) OVER (PARTITION BY tr,e,dep,t,w,call,d) tie,
 count(*) OVER (PARTITION BY tr,e,dep,t,w,call) n
 FROM p
)
SELECT l.tr,l.e,l.dep,l.t,l.w,l.call,
 abs(l.b-h.b),(l.b+h.b)/2,(abs(l.b)+abs(h.b))/2,
 (l.s+h.s)/2,(l.z+h.z)/2,(ln(l.a)+ln(h.a))/2,(l.d+h.d)/2,
 h.d-l.d,log2(1+l.n),abs(l.y-h.y)
 FROM rank l JOIN rank h USING(tr,e,dep,t,w,call)
 WHERE l.lo=1 AND h.hi=1 AND l.tie=1 AND h.tie=1 AND h.d-l.d>=30
 ORDER BY 1,2,3,4,5,6
"""
R=db.execute(q).fetchall()
assert len({r[:6] for r in R})==len(R)
x=np.array([r[6:15] for r in R]);t=np.array([r[3] for r in R])
w=np.floor(t/604800).astype(int)
y=np.array([np.nan if r[15] is None else r[15] for r in R])
dev=[i for i,r in enumerate(R) if r[0]=="1" and np.isfinite(y[i])]
bouts=[i for i,r in enumerate(R) if r[0]=="0" and r[4]=="bout"]
bank=defaultdict(list); leads={}
for i,r in enumerate(R):
    if r[0]=="0" and r[4]=="quiet":bank[(r[1],r[2])].append(i)
    if r[0]=="0" and r[4]=="120 s before":
        assert r[5] not in leads
        leads[r[5]]=i

def weekly(a):
    return float(np.mean([np.mean(v) for v in a.values()])) if a else None
con=defaultdict(list); paired=defaultdict(list); placebo=defaultdict(list); specs=defaultdict(list)
folds=[]; cases=[]; ids=[]; quiet=set(); qc=[]
for wk in sorted(set(w[bouts])):
    B=[i for i in bouts if w[i]==wk]
    enc={R[i][1] for i in B}
    E=[r[3] for r in R if r[0]=="0" and r[1] in enc]
    tr=[i for i in dev if w[i]!=wk and R[i][1] not in enc and all(abs(t[i]-v)>86400 for v in E)]
    folds.append([int(wk),len(B),len(tr),len(set(w[tr])),len(dev)-len(tr)])
    if len(tr)<50 or len(set(w[tr]))<8:continue
    n=Counter(w[tr]);wt=np.array([1/n[w[i]] for i in tr]);wt/=wt.sum()
    mu=np.average(x[tr],axis=0,weights=wt)
    sd=np.sqrt(np.average((x[tr]-mu)**2,axis=0,weights=wt));sd[sd<1e-12]=1
    z=(x-mu)/sd
    A=np.c_[np.ones(len(tr)),z[tr]]
    P=np.c_[np.zeros(9),np.eye(9)*math.sqrt(.1)]
    coef=np.linalg.lstsq(np.vstack((A*np.sqrt(wt[:,None]),P)),np.r_[y[tr]*np.sqrt(wt),np.zeros(9)],rcond=None)[0]
    residual=y-(coef[0]+z@coef[1:])
    def compare(i):
        Q=bank[R[i][1:3]]
        if len(Q)<3:return None
        def metric(j):
            dif=(z[j]-z[i]).tolist()
            return 4*dif[0]**2+sum(a*a for a in dif[1:])
        match=sorted(Q,key=lambda j:(metric(j),t[j]))[:3]
        if not all(np.isfinite(y[j]) for j in [i]+match):return None
        return (float(np.mean(residual[match])-residual[i]),match)
    for i in B:
        C=compare(i)
        if C is None:continue
        a,match=C
        con[int(wk)].append(a);quiet.update(match)
        j=leads.get(R[i][5]);L=None
        if j is not None and abs(t[j]+120-t[i])<=.0011 and R[j][1:3]==R[i][1:3]:L=compare(j)
        if L is not None:
            l,lmatch=L
            paired[int(wk)].append(a);placebo[int(wk)].append(l);specs[int(wk)].append(a-l)
        else:lmatch=[]
        cases.append([int(wk),int(t[i]//86400),R[i][1],R[i][2]])
        ids.append([R[i][5],[t[j] for j in match],[t[j] for j in lmatch]])
digest=hashlib.sha256(json.dumps(sorted(ids,key=lambda z:z[0]),separators=(",",":")).encode()).hexdigest()
print(json.dumps(dict(pre_pairs=len(R),calls=len(cases),dates=len({c[1] for c in cases}),
                      encounters=len({c[2] for c in cases}),deployments=len({c[3] for c in cases}),
                      weeks=len(con),paired_calls=sum(map(len,paired.values())),quiet_controls=len(quiet),
                      primary=weekly(con),matched_bout=weekly(paired),lead=weekly(placebo),
                      specificity=weekly(specs),match_sha256=digest,fold_train=folds,
                      fold_means=[[k,len(a),float(np.mean(a))] for k,a in sorted(con.items())]),indent=2))
