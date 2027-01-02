"""Primitive-vector extraction only. Never deserialize executable R objects."""
from pathlib import Path
from collections import Counter
import csv, gzip, hashlib, sys
import numpy as np

HERE=Path(__file__).resolve().parent
DATA=HERE.parent
PAIRS=[('05_199a','05_199b'),('17_182a','17_182b'),('17_186a','17_186b'),('19_241a','19_241b'),
       ('19_244a','19_245a'),('19_254a','19_255b'),('19_259a','19_259b')]
PAIRS=[('sw'+a,'sw'+b) for a,b in PAIRS]
TAGS=[t for pair in PAIRS for t in pair]
DIGEST="22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
READER="1708c7856cad17d700caf01c696113001b7771ca0150d9721c6efee3732c612e"


def read():
    if not __debug__: raise ValueError("Enable assertions")
    assert hashlib.sha256((DATA/"table.py").read_bytes()).hexdigest()==READER
    with (DATA/"input.RData").open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==DIGEST
    sys.path.insert(0,str(DATA))
    import table
    with gzip.open(DATA/"input.RData") as f:
        f.seek(177151528)
        m=table.frame(f.read(112000000),0,("Deploy","datetime","sfromtot","depth_first","Session","UPAS","SON"))
        f.seek(527381899)
        c=table.frame(f.read(42000000),0,("ind","GMTtime","sfromtot","duration","label","label_orig"))
    return m,c


def inventory():
    m,c=read()
    print("S2648R",len(m["Deploy"]),len(c["ind"]))
    print("All labels",Counter(c["label"]).most_common(24))
    for k in ("UPAS","SON","Session"):
        print(k,Counter(map(str,m[k])).most_common(8))
    for tag in TAGS:
        idx=m["Deploy"]==tag
        rows=c["ind"]==tag
        if not idx.any() or not rows.any():
            print(tag,idx.sum(),rows.sum(),"absent")
            continue
        diff=m["datetime"][idx]-m["sfromtot"][idx]
        dd=c["GMTtime"][rows]-c["sfromtot"][rows]
        print(tag,idx.sum(),rows.sum(),"origin spans (s)",round(float(np.ptp(diff)),4),round(float(np.ptp(dd)),4),
              "difference",round(float(np.median(diff)-np.median(dd)),4),
              Counter(c["label"][rows]).most_common(9))
    path=DATA/"coda-pairs.csv"
    assert hashlib.sha256(path.read_bytes()).hexdigest()=="61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    with path.open() as f:
        links=[row for row in csv.DictReader(f) if row["table"]=="S19A"]
    print("S19A tag days",Counter(r["tag"][2:5] for r in links))
    print("Complete equal links",Counter(r["tag"][2:5] for r in links if
           r["clicks"]==r["other_clicks"]==r["together"] and r["part"]=="0" and not r["click_twice"]))


if __name__=="__main__":
    inventory()
