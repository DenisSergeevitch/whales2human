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


def multimodal(root):
    raw=read(root,"anchors.csv");eligible=[r for r in raw if all(r[k] in ("0","1") for k in ("overlap","A","B")) and r["id"][0] in "DM"]
    strata=defaultdict(list)
    for r in eligible:strata[(r["id"][0],r["A"],r["B"])].append(r)
    def score(labels=None):
        by=defaultdict(list)
        for k,rows in strata.items():
            present=[r for r in rows if (labels[id(r)] if labels is not None else r["overlap"])=="1"]
            absent=[r for r in rows if (labels[id(r)] if labels is not None else r["overlap"])=="0"]
            for x in present:
                for y in absent:
                    by[k[0]].append([int(f(x[m])>f(y[m]))+.5*int(f(x[m])==f(y[m])) for m in ("n25","n80")])
        return {k:{"pairs":len(v),"rank_fraction":np.mean(v,axis=0).tolist()} for k,v in by.items() if v}
    observed=score();stat=float(np.mean([v["rank_fraction"][0] for v in observed.values()])) if observed else None
    if observed:
        rng=np.random.default_rng(20261229);shams=[]
        for _ in range(199):
            lab={}
            for rows in strata.values():
                for r,y in zip(rows,rng.permutation([r["overlap"] for r in rows])):lab[id(r)]=str(y)
            sh=score(lab);shams.append(float(np.mean([v["rank_fraction"][0] for v in sh.values()])))
        p=(1+sum(x>=stat for x in shams))/200
    else:p=None
    return {"raw_anchors":len(raw),"eligible":len(eligible),"eligible_by_label":dict(Counter(r["overlap"] for r in eligible)),
            "groups":observed,"equal_group_n25_fraction":stat,"shuffle_p":p,"verdict":"UNDER_SUPPORTED",
            "note":"Two camera encounter groups at most, projected overlap rather than contact."}

if __name__=="__main__":
    root=Path(sys.argv[1])
    print(json.dumps(multimodal(root),indent=2,sort_keys=True))
