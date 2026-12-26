"""Post-score sensitivity: one encounter crossed adjacent weeks; coalesce its weeks."""
import collections
import json
import runpy
import sys
from pathlib import Path
import numpy as np

load=runpy.run_path(str(Path(__file__).with_name("test.py")))["load"]
rows,_,_=load(Path(sys.argv[1]))
b=rows["bout"]
with open(sys.argv[2]) as f: result=json.load(f)
w=np.array(sorted({r["week"] for r in b}))
vals=np.array([r[6] for r in result["primary"]["folds"]])
cross=collections.defaultdict(set)
for r in b: cross[r["encounter"]].add(r["week"])
groups=[{int(k)} for k in w]
for ws in cross.values():
    if len(ws)>1:
        pieces=[g for g in groups if g&ws]
        groups=[g for g in groups if not g&ws]+[set.union(*pieces)]
idx=[np.flatnonzero(np.isin(w,list(s))) for s in groups]
gains=np.array([vals[i].sum() for i in idx])
sizes=np.array([len(i) for i in idx])
boot=np.random.default_rng(2886).integers(0,len(idx),(1999,len(idx)))
out={"n_components":len(idx),
     "multi_week_components":[w[i].tolist() for i in idx if len(i)>1],
     "ci":np.quantile(gains[boot].sum(1)/sizes[boot].sum(1),[.025,.975]).tolist(),
     "gain_omit_straddling_weeks":float(np.mean(vals[np.concatenate([i for i in idx if len(i)==1])]))}
print(json.dumps(out,indent=2))
