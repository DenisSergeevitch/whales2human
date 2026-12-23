"""Post hoc support check on independent Galapagos codes and Dominica workbook fields."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
import zipfile
from xml.etree import ElementTree as ET


def source(folder,name,pin):
    path = folder/name
    if sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError(name)
    return path


def codes(folder):
    path = source(folder,"S03/codasp.galapagos.20260423.csv",
                  "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d")
    with path.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    print("S03",len(rows),len(set(r["date"] for r in rows)),*rows[0])
    out = {"isolate-slow":Counter(),"front-vs-tail":Counter(),"minority-double":Counter()}
    dates = Counter()
    for r in rows:
        s = r["autovpkcodastr"]
        if len(s)!=5 or not set(s)<=set("ai"):
            continue
        if [i for i in range(1,26) if r[f"ICI{i}"] and float(r[f"ICI{i}"])>0]!=[1,2,3,4]:
            continue
        dates[r["date"]] += 1
        out["isolate-slow"][int(s[1]==s[3]!=s[2])] += 1
        changes = [int(a!=b) for a,b in zip(s,s[1:])]
        out["front-vs-tail"][sum(changes[2:])-sum(changes[:2])] += 1
        minority = [i for i,k in enumerate(s) if s.count(k)==2]
        if minority:
            out["minority-double"][int(minority[1]==minority[0]+1)] += 1
    print("S03 five",sum(dates.values()),len(dates),dict(dates))
    for name,counts in out.items():
        print(name,dict(counts))
    return out


def headers(folder):
    path = source(folder,"S120/IPI_dataset.xlsx",
                  "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e")
    with zipfile.ZipFile(path) as f:
        strings = [e.findtext("{*}t") for e in ET.fromstring(f.read("xl/sharedStrings.xml"))]
        links = {r.get("Id"):r.get("Target") for r in ET.fromstring(f.read("xl/_rels/workbook.xml.rels"))}
        for sheet in ET.fromstring(f.read('xl/workbook.xml')).findall('.//{*}sheet'):
            ref = next(v for k,v in sheet.items() if k.endswith("}id"))
            with f.open("xl/"+links[ref]) as sourcefile:
                head = next(r for _,r in ET.iterparse(sourcefile) if r.tag.endswith("}row"))
            print("S120",sheet.get("name"),[strings[int(c.findtext("{*}v"))] for c in head
                                           if c.get("t")=="s"])


def stress(out,panel,model):
    """Sensitivity only. Impose a foreign frequency on the same May pools."""
    from functools import lru_cache
    import numpy as np
    from scipy.optimize import linear_sum_assignment
    for key,freq in out.items():
        train = [r for d in panel[key] if d not in model.MAY and len(panel[key][d])>=2
                 for r in panel[key][d]]
        _,x,c,y = map(np.array,zip(*train))
        base,_ = model.fit(x,y)
        aug,_ = model.fit(np.c_[x,c],y)
        total = sum(out["isolate-slow"].values())
        # A separate category marks ineligible 5-click calls (no 3:2 split).
        dist = sorted(freq.items())+[(None,total-sum(freq.values()))]
        for d in model.MAY:
            _,hist,_,ans = map(np.array,zip(*panel[key][d]))
            n = len(ans)
            quot = [divmod(f*n,total) for _,f in dist]
            counts = [z[0] for z in quot]
            for i in sorted(range(len(dist)),key=lambda i:-quot[i][1])[:n-sum(counts)]:
                counts[i] += 1
            def loss(p):
                return abs(p-ans) if key==model.LABEL[1] else (np.clip(p,0,1)-ans)**2
            ref = loss(base(hist))
            options = np.stack([ref-loss(aug(np.c_[hist,np.full(n,v)])) if v is not None
                                else np.zeros(n) for v,_ in dist],axis=1)
            matrix = np.repeat(options,counts,axis=1)
            eligible = n-counts[-1]
            for high in (False,True):
                pairs = linear_sum_assignment(matrix,maximize=high)
                gain = matrix[pairs].sum()/eligible
                @lru_cache(None)
                def recur(left):
                    i = sum(left)-1
                    if i<0:
                        return 0.
                    return (max if high else min)(
                        options[i,j]+recur(left[:j]+(z-1,)+left[j+1:])
                        for j,z in enumerate(left) if z)
                assert abs(gain-recur(tuple(counts))/eligible)<1e-12
                print("stress",key,d,eligible,high,gain,dict(zip([v for v,_ in dist],counts)))


if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import cue_envelope as model
    folder = Path(sys.argv[1])
    source_root = Path(sys.argv[2]) if len(sys.argv)>2 else folder
    labels = Path(sys.argv[3]) if len(sys.argv)>3 else folder
    pins = Path(sys.argv[4]) if len(sys.argv)>4 else Path(__file__).with_name("inputs.sha256")
    out = codes(folder)
    headers(folder)
    stress(out,model.pools(source_root,labels,pins),model)
