"""Independent S58B join and T-886 transfer using the original second solver."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import groupby, product
from math import log
from pathlib import Path
from runpy import run_path
import sys

import numpy as np


def load(path, pin):
    if sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError(path)
    with path.open(encoding="utf-8-sig",newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows)==len({r.get("codanum",r.get("codaNUM2018")) for r in rows})
    return rows


def test_rows(root):
    automatic = load(root/"S58B/codasp.csv",
        "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b")
    manual = load(root/"S58B/codamd.csv",
        "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899")
    retag = load(root/"S19A/retag.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    ms = {r["codanum"]:r for r in manual if r["focal"]=="True"}
    au = {r["codanum"]:r for r in automatic if r["focal"]=="True"}
    groups = defaultdict(list)
    stamps = defaultdict(set)
    for r in retag:
        tag = r["Tag"]
        stamps[tag[:5]].add(r["Date"].replace("מרץ","03").replace("מאי","05"))
        n = int(r["nClicks"])
        if n < 6 or n>41 or D(r["Focal"] or -1)!=1:
            continue
        times = tuple(D(r[f"ICI{j}"] or "0") for j in range(1,n))
        if min(times)>0:
            groups[tag[:5],n].append((r,times))
    assert all(len(z)==1 for z in stamps.values()) and len(set.union(*stamps.values()))==len(stamps)
    for (date,n), calls in groups.items():
        for r,intervals in calls:
            k = r["codaNUM2018"]
            if k not in au or k not in ms or "_" not in r["REC"] or r["Whale"]!="1":
                continue
            if int(r["IDN"]) in (0,9999):
                continue
            if not all(w["whale"].strip().lower()==r["Name"].strip().lower() for w in (au[k],ms[k])):
                continue
            if abs(D(ms[k]["Duration"])-sum(intervals))>D("0.001"):
                continue
            if any(r["Tag"]!=s["Tag"] and all(abs(u-v)<=D(".002") for u,v in zip(intervals,t))
                   for s,t in calls):
                continue
            word = au[k]["autovpkcodastr"]
            if len(word)!=n or not set(word)<={"a","i"}:
                continue
            prefix = word[:5]
            minority = "a" if prefix.count("a")<=2 else "i"
            pos = [i for i in range(4) if prefix[i+1]==minority]
            if not pos:
                continue
            first = np.array(intervals[:4],float)
            binary = tuple(map(int,(s=="a" for s in prefix)))
            word_flags = [int(seq==binary) for seq in product((0,1),repeat=5)]
            last = len(list(next(groupby(reversed(prefix)))[1]))
            history = [*np.log(first),log(sum(first)),*binary,*word_flags,*abs(np.diff(binary)),
                       last,prefix.count(prefix[-1]),*np.eye(4)[np.argmax(first)],np.ptp(np.log(first))]
            cues = [np.mean(np.log(np.roll(first,-i)[pos])) for i in range(4)]
            yield date,r["Name"],prefix,int(word[5]==minority),history,cues


def verify(source,root):
    original = run_path(str(Path(__file__).with_name("sixth_code_check.py")))
    all_train = list(original["records"](source,True))
    counts = Counter(x[0] for x in all_train)
    train = [x for x in all_train if counts[x[0]]>=2]
    assert len(train)==91
    _,words,y,base,cues = map(np.asarray,zip(*train))
    local = list(test_rows(root))
    counts = Counter(x[0] for x in local)
    retained = [x for x in local if counts[x[0]]>=2]
    dates,names,test_words,obs,hist,extras = map(np.asarray,zip(*retained))
    print("eligible",len(local),len(counts),"retained",len(retained),sum(obs),Counter(names))
    all_rows = np.ones(len(y),dtype=bool)
    plain, = original["estimate"](base,y,all_rows,[hist])
    designs = [np.c_[hist,c] for c in extras.T]
    designs += [np.c_[hist,np.full(len(obs),v)] for v in cues[:,0]]
    preds = original["estimate"](np.c_[base,cues[:,0]],y,all_rows,designs)
    loss = (np.asarray(preds)-obs)**2
    prefix, donor = [], []
    for j,k in enumerate(test_words):
        mask = words==k
        prefix.append((sum(y[mask])+5*np.mean(y))/(5+sum(mask)))
        donor.append(np.mean(loss[4:,j][mask]) if any(mask) else np.nan)
    most = min(set(names), key=lambda w:(-np.count_nonzero(names==w),w))
    for drop in ("",most):
        for cols in ([loss[0],(plain-obs)**2,(obs-prefix)**2,loss[:4].mean(axis=0)],
                     [loss[0],donor]):
            a = np.stack(cols,axis=1)
            keep = (names!=drop) & np.isfinite(a).all(axis=1)
            scores = [a[keep & (dates==d)].mean(axis=0) for d in sorted(set(dates[keep]))]
            print("omit",drop or "none",sum(keep),len(scores),*np.round(np.mean(scores,axis=0),9))


if __name__=="__main__":
    verify(*map(Path,sys.argv[1:]))
