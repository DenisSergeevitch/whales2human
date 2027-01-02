"""Single-question exploratory analysis; see plan.md."""
import csv, hashlib, json, math, sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import numpy as np
EXPECTED = {
"DominicaCodas.csv":"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
"hours-other.csv":"52b78ad12439eed24f2ebbf9ba031b0efbdd28fbda1dae4486d9520a225830ed",
"pace-other.csv":"96f19743a4a2a8e1de705f7653856e1b536b18f8f1cd438221d74d9f2427d06e",
"anchors.csv":"1d9de1fb05b025b2d9898b223c685cc99c72c6036ca84b7a4cb087457fdf737c"}
def read(root,name):
    p=root/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED[name]
    return list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
def f(x):
    try:return float(x)
    except (ValueError,TypeError):return float("nan")
def finite(xs):return all(map(math.isfinite,xs))
def boot(d,seed):
    a=np.array(d);rng=np.random.default_rng(seed)
    return np.quantile(a[rng.integers(0,len(a),(10000,len(a)))].mean(axis=1),[.025,.975]).tolist()


def causal():
    def tail(n,k,p):return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
    def threshold(n):return next((k for k in range(n+1) if tail(n,k,.5)<=.05),n+1)
    def row(n,p):
        k=threshold(n);a=tail(n,k,p);return {"required_positive":k,"marginal_power":a,"joint_lower":max(0,2*a-1),"joint_upper":a}
    return {"prior_descriptive":{"post":10/31,"pre":8/32,"risk_difference":10/31-8/32,"group_count":4,"hypothetical_min_one_sided_p":1/16,"hypothetical_min_two_sided_p":2/16},
            "sensitivity":{str(p):{str(n):row(n,p) for n in (4,8,12,16,24,32)} for p in (.6,.7,.8,.9)},
            "min_groups_joint_lower_80pct":{str(p):next((n for n in range(1,201) if row(n,p)["joint_lower"]>=.8),None) for p in (.6,.7,.8,.9)},
            "verdict":"DESIGN_ONLY_NO_CAUSAL_CONTENT_CLAIM"}

if __name__=="__main__":
    root=Path(sys.argv[1])
    print(json.dumps(causal(),indent=2,sort_keys=True))
