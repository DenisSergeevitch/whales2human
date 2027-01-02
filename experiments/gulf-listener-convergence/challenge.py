"""Post-score challenge only: no quiet control reuse plus independent match digest."""
import hashlib
import json
import math
import runpy
import sys
from collections import Counter
from pathlib import Path
import numpy as np

mod=runpy.run_path(str(Path(__file__).with_name("test.py")))
rows,_=mod["load"](Path(sys.argv[1]));D=mod["design"](rows)
X=D["X"];Y=D["Y"];rec=D["records"];summary=mod["summary"]
t=np.array([r["t"] for r in rows]);w=np.array([r["week"] for r in rows])
train=np.array([i for i,r in enumerate(rows) if r["train"]==1 and math.isfinite(r["y"])])
bouts=[i for i,r in enumerate(rows) if r["train"]==0 and r["w"]=="bout"]
ids=[[rows[z["b"]]["call"],[float(t[i]) for i in z["q"]],[float(t[i]) for i in z["lq"]]] for z in rec]
digest=hashlib.sha256(json.dumps(sorted(ids,key=lambda z:z[0]),separators=(",",":")).encode()).hexdigest()
raw=lambda z: [X[z["b"],0],Y[z["b"]],float(np.mean(X[z["q"],0])),float(np.mean(Y[z["q"]]))]
means=[summary(np.array([raw(z)[i] for z in rec]),rec)["mean"] for i in range(4)]
used=set();rr=[];scores=[];skips=Counter()
for wk in sorted(set(w[bouts])):
    B=[i for i in bouts if w[i]==wk]
    enc={rows[i]["encounter"] for i in B}
    E=[r["t"] for r in rows if r["train"]==0 and r["encounter"] in enc]
    tr=[i for i in train if w[i]!=wk and rows[i]["encounter"] not in enc and all(abs(t[i]-s)>86400 for s in E)]
    if len(tr)<50 or len(set(w[tr]))<8:
        skips["unsupported_fold"]+=1;continue
    weights=Counter(w[tr]);wt=np.array([1/weights[w[i]] for i in tr]);wt/=wt.sum()
    mu=np.average(X[tr],axis=0,weights=wt);sd=np.sqrt(np.average((X[tr]-mu)**2,axis=0,weights=wt));sd[sd<1e-12]=1
    Z=(X-mu)/sd;A=np.c_[np.ones(len(tr)),Z[tr]]
    P=np.c_[np.zeros(9),np.eye(9)*math.sqrt(.1)]
    beta=np.linalg.lstsq(np.vstack((A*np.sqrt(wt[:,None]),P)),np.r_[Y[tr]*np.sqrt(wt),np.zeros(9)],rcond=None)[0]
    residual=Y-(beta[0]+Z@beta[1:])
    for i in sorted(B,key=lambda j:(t[j],rows[j]["call"])):
        q=[j for j,r in enumerate(rows) if r["train"]==0 and r["w"]=="quiet" and
           r["encounter"]==rows[i]["encounter"] and r["dep"]==rows[i]["dep"] and j not in used]
        if len(q)<3:
            skips["no_unused_quiet"]+=1;continue
        def distance(j):
            z=Z[j]-Z[i];return float(z@z+3*z[0]**2)
        Q=sorted(q,key=lambda j:(distance(j),t[j]))[:3]
        used.update(Q)   # reserve even if follow-up unavailable, no outcome replacement
        if not all(np.isfinite(Y[j]) for j in [i]+Q):
            skips["missing_followup"]+=1;continue
        scores.append(float(np.mean(residual[Q])-residual[i]))
        rr.append(dict(b=i,wk=int(wk),date=rows[i]["date"]))
# Extra check of documented bad S9 dates (date and deployment only).
s9=[z for z in rec if rows[z["b"]]["dep"]=="dep04_s9" and t[z["b"]]>=1585785600]
out=dict(match_sha256=digest,raw_means=dict(zip(["bout_prior_spread","bout_post_spread","quiet_prior_spread","quiet_post_spread"],means)),
         unique_control_challenge=dict(calls=len(rr),dates=len({z["date"] for z in rr}),encounters=len({rows[z["b"]]["encounter"] for z in rr}),
                                       used_controls=len(used),skips=dict(skips),score=summary(np.array(scores),rr)),
         scored_bouts_in_excluded_s9_period=len(s9))
print(json.dumps(out,indent=2))
