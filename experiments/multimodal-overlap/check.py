"""Independent numerical check of one companion track (no shared scorer code)."""
import csv,json,math,sys
from collections import Counter,defaultdict
from statistics import median,mean
from datetime import datetime
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);out={'multimodal':json.load(open(sys.argv[2]))}
def rows(n):return list(csv.DictReader((root/n).open(encoding="utf-8-sig")))
def num(s):
    try:return float(s)
    except ValueError:return math.nan

def visual():
    r=[x for x in rows("anchors.csv") if set(x[k] for k in ("A","B","overlap"))<=set("01")]
    by=defaultdict(list)
    for x in r:
        for y in r:
            if x["overlap"]!="1" or y["overlap"]!="0":continue
            if (x["id"][0],x["A"],x["B"])!=(y["id"][0],y["A"],y["B"]):continue
            by[x["id"][0]].append(tuple((1 if float(x[k])>float(y[k]) else .5 if float(x[k])==float(y[k]) else 0) for k in ("n25","n80")))
    for k,v in by.items():
        assert len(v)==out["multimodal"]["groups"][k]["pairs"]
        assert [mean(t) for t in zip(*v)]==out["multimodal"]["groups"][k]["rank_fraction"]
    return {"eligible":len(r),"pair_counts":{k:len(v) for k,v in by.items()}}
print(json.dumps({'multimodal':visual(),"status":"PASS"},indent=2))
