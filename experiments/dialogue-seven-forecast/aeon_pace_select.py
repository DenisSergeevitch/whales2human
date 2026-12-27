"""Xc: early acoustic selection, no geometry or simultaneity claim."""
import json, math, sys, runpy
from pathlib import Path
from collections import defaultdict
import numpy as np
Q=runpy.run_path(str(Path(__file__).with_name("aeon_neighbour.py")))
C=runpy.run_path(str(Path(__file__).with_name("aeon_neighbour_coverage.py")))
def cases_for(data):
    groups=defaultdict(list)
    for k in data:groups[k[:2]].append(k)
    cases=[]
    for k,a in sorted(data.items()):
        if a["late"] is None:continue
        opts=sorted((j for j in groups[k[:2]] if j!=k),key=lambda j:(abs(a["early"]-data[j]["early"]),j))
        if len(opts)<2:continue
        vals=np.array([data[j]["early"] for j in opts]);mu=float(vals.mean());sd=float(vals.std());own=a["early"]
        x=[own,mu,sd,float(vals.min()),float(vals.max()),float(np.median(vals)),math.log(len(vals)),(own-mu)**2,(own-mu)*sd]
        cases.append(dict(key=k,week=a["week"],date=a["date"],split=a["split"],deployment=a["deployment"],x=x,y=a["late"],opts=opts,residuals=(vals-mu).tolist()))
    return cases
def main(root,coverage):
    data,_=C["inventory"](root);rows=cases_for(data);c=json.load(open(coverage))["no_angle"]
    for s in ("train","test"):
        assert json.loads(json.dumps(Q["summarize"]([r for r in rows if r["split"]==s])))==c[s]
    print(json.dumps(Q["score"](rows),sort_keys=True,indent=2))
if __name__=="__main__":main(*sys.argv[1:])
