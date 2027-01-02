"""Descriptive half-minute comparison. See LOCAL-PLAN.md for prior exposure."""
import csv
from decimal import Decimal as D
import json
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat

sys.path.insert(0,str(Path(__file__).resolve().parent))
import case


def main():
    case.check()
    sample=json.loads((case.ROOT/"case.json").read_text())
    marks=dict(enumerate(case.read("S19A.csv"),2))
    answer={}
    for role,idx in [("R",2150),("S",2438)]:
        r=marks[idx]
        start=D(r["TsTo"])
        tag=r["Tag"].strip()
        z=loadmat(case.DATA/("sw15_"+tag[2:]+"prh10.mat"),variable_names=["p"])["p"].ravel()[::10]
        other=[D(x["TsTo"]) for j,x in marks.items() if j!=idx and x["Tag"].strip()==tag]
        decisions={}
        for shift,anchors in sample[role]["shifts"].items():
            a,b=anchors["pre"],anchors["post"]
            ref=start+D(shift)/10
            shallow=np.flatnonzero(z[a-120:a+1]<=22.5)
            crossing=None
            if len(shallow):
                t=a-120+int(shallow[-1])+1
                assert t<=a and np.all(z[t:a+1]>22.5)
                crossing=float(D(t)-ref)
            v1=float((z[a]-z[a-30])/30)
            v2=float((z[b+30]-z[b])/30)
            decisions[shift]=dict(cross_s=crossing,before=v1,after=v2,change=v2-v1,
                                  more_marks=sum(b<t+D(shift)/10<=b+30 for t in other))
        answer[role]=decisions
        print(role,decisions["0"])
        for k in ("cross_s","change","more_marks"):
            values=[a[k] for a in decisions.values()]
            print(k,min(values),max(values))
    (case.ROOT/"local.json").write_text(json.dumps(answer,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
