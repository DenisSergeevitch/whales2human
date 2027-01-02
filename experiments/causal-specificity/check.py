"""Independent numerical check of one companion track (no shared scorer code)."""
import csv,json,math,sys
from collections import Counter,defaultdict
from statistics import median,mean
from datetime import datetime
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);out={'causal':json.load(open(sys.argv[2]))}
def rows(n):return list(csv.DictReader((root/n).open(encoding="utf-8-sig")))
def num(s):
    try:return float(s)
    except ValueError:return math.nan

def causal():
    # binomial recursion independently of combination formula.
    def dist(n,p):
        a=[1.0]
        for _ in range(n):
            b=[0.]*(len(a)+1)
            for i,v in enumerate(a):b[i]+=v*(1-p);b[i+1]+=v*p
            a=b
        return a
    def bound(n,p):
        null=dist(n,.5);k=next((k for k in range(n+1) if sum(null[k:])<=.05),n+1)
        return max(0,2*sum(dist(n,p)[k:])-1)
    results={}
    for p in (.6,.7,.8,.9):
        results[str(p)]=next((n for n in range(1,201) if bound(n,p)>=.8),None)
    assert results==out["causal"]["min_groups_joint_lower_80pct"]
    return results
print(json.dumps({'causal':causal(),"status":"PASS"},indent=2))
