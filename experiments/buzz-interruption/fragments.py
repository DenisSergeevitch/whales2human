"""Rebuild paired forecasts under the cross-table fragment rule of #5739."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
import csv
from decimal import Decimal as D
import gzip
import hashlib
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from records import files, load, Coverage, decisions
from score import fit,display
from check import sources, rebuild, qr


def classify(folder):
    path = Path(folder)/"S299R/Supplement_data.csv"
    with path.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()=="6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
    trial, ends, times = {}, {}, defaultdict(list)
    with path.open() as f:
        for r in csv.DictReader(f):
            if r["label"]=="RC":
                a,d,n = D(r["sfromtot"]),D(r["duration"]),D(r["ClickN"])
                trial.setdefault((r["ind"],a),(a+d,not (5<n<=5*d)))
    with gzip.open(files(folder)[0],"rt") as f:
        for r in csv.DictReader(f):
            if r["label"]!="RC":
                continue
            tag,a,d = r["ind"],D(r["sfromtot"]),D(r["duration"])
            t, length = float(r["GMTtime"]),float(r["duration"])
            times[tag].append((a,round(t*1000),round((t+length)*1000),d))
            ends.setdefault((tag,a),a+d)
    by = defaultdict(list)
    for tag,a in sorted(ends):
        by[tag].append(a)
    links = defaultdict(list)
    hits = Counter()
    eps = D(".005")
    for (tag,a),(b,bad) in trial.items():
        starts = by[tag]
        for x in starts[bisect_left(starts,a-eps):bisect_right(starts,a+eps)]:
            if abs(ends[tag,x]-b)<=eps:
                links[tag,x].append(bad)
                hits[tag,a] += 1
    # Require reciprocal uniqueness even if a source row has multiple partners.
    linked = {}
    for (tag,a),(b,bad) in trial.items():
        if hits[tag,a]!=1:
            continue
        starts = by[tag]
        for x in starts[bisect_left(starts,a-eps):bisect_right(starts,a+eps)]:
            if len(links[tag,x])==1 and abs(ends[tag,x]-b)<=eps:
                linked[tag,x] = bad
    print("S299R distinct fragments",sum(b for _,b in trial.values()),"linked",sum(linked.values()))
    assert sum(linked.values())==1462
    for name in ("sw17_182a","sw17_182b","sw17_186a","sw17_186b"):
        audit = [k for k in ends if k[0]==name]
        print(name,"distinct RC",len(audit),"flagged",sum(linked.get(k,False) for k in audit),
              "unlinked",sum(k not in linked for k in audit))
    return times,linked


if __name__=="__main__":
    folder = sys.argv[1]
    times,linked = classify(folder)
    tags = load(folder)
    original = decisions(tags)
    print("mode groups n recent neg H C F H-F C-F old-F future-F old-both")
    for mode in ("linked","short"):
        separate,cut,_ = sources(folder)
        for tag,series in separate.items():
            kept = [(start,end) for a,start,end,d in times[tag]
                    if (not linked.get((tag,a),False) if mode=="linked" else d>=D("1.2"))]
            tags[tag].rc = Coverage(kept)
            series.events = sorted([(s,e,"RC") for s,e in kept]+[z for z in series.events if z[2]=="BUZZ"])
        data = decisions(tags)
        check = rebuild(separate,cut,"base")
        np.testing.assert_allclose(data,check,rtol=0,atol=1e-10)
        chosen = set(map(tuple,data[:,:2]))
        same = original[[tuple(x) in chosen for x in original[:,:2]]]
        assert np.array_equal(data[:,:2],same[:,:2])
        result = fit(data)
        np.testing.assert_allclose(result,qr(check),rtol=0,atol=1e-8)
        print(mode,"removed",len(original)-len(data),"changed target",sum(data[:,2]!=same[:,2]))
        display(mode,result)
        print("recent coefficients"," ".join(f"{b:+.4f}" for b in result[:,3]))
        display("original",fit(same))
    print("interval scans and QR agree.")
