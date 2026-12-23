"""Independent timing links, alternate targets and raw-unit loss calculations."""

from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from itertools import accumulate
from math import log
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import second_return as sr


def source(root):
    with (root/"S19A/retag.csv").open(encoding="utf-8-sig",newline="") as f:
        rows = {}
        for i,r in enumerate(DictReader(f),2):
            def ticks(v):
                return round(Decimal(v or "0")*10**7)
            r["t"] = ticks(r["TsTo"])
            r["g"] = [ticks(r[f"ICI{j}"]) for j in range(1,min(41,int(r["nClicks"])))]
            r["points"] = list(accumulate(r["g"],initial=r["t"]))
            if int(r["nClicks"])>41:
                r["g"] = []
            rows[i] = r
    return rows


def anchors(rows):
    buckets, times = defaultdict(list),defaultdict(list)
    for i,r in rows.items():
        for t in r["points"]:
            times[r["Tag"]].append((t,i))
        if len(r["g"])>=4 and min(r["g"])>0:
            buckets[r["Date"][-4:],r["Tag"][2:5],len(r["g"])].append(i)
    bad = set()
    for seq in times.values():
        # Consecutive marks suffice for the set of affected rows.
        seq.sort()
        for (x,i),(y,j) in zip(seq,seq[1:]):
            if i!=j and y-x<=20000:
                bad.update((i,j))
    grouped = defaultdict(dict)
    for seq in buckets.values():
        for i in seq:
            for j in seq:
                a,b = rows[i],rows[j]
                if a["Tag"]>=b["Tag"]:
                    continue
                if max(abs(s-t) for s,t in zip(a["g"],b["g"]))<=10000:
                    grouped[a["Tag"],b["Tag"]][i,j] = a["t"]-b["t"]
    links = defaultdict(list)
    for pairs in grouped.values():
        freq = Counter(i for pair in pairs for i in pair)
        pairs = {(i,j):d for (i,j),d in pairs.items() if freq[i]==freq[j]==1}
        if not pairs:
            continue
        def spread(t):
            return [z for z in pairs.values() if -10**6<=z-t<=10**6]
        center = min(pairs.values(),key=lambda t:(-len(spread(t)),t))
        top = spread(center)
        if len(top)>=5:
            for (i,j),d in pairs.items():
                if abs(d-median(top))<=10**6:
                    links[i].append(j)
                    links[j].append(i)
    return {i:j for i,v in links.items() for j in v if len(v)==len(links[j])==1
            and i not in bad and j not in bad}


def other(case,key,rows,links):
    p,a,b = case.lines
    if a not in links:
        return
    x = links[a]
    t = rows[x]["t"]
    seq = sorted((r["t"],i) for i,r in rows.items()
                 if r["REC"]==rows[x]["REC"] and r["Tag"]==rows[x]["Tag"] and r["t"]>=t)
    if len(seq)<2 or seq[1][0]==t or len(seq)>2 and seq[1][0]==seq[2][0]:
        return
    y = seq[1][1]
    lag = rows[y]["t"]-t
    role1,role2 = int(rows[x]["Whale"]),int(rows[y]["Whale"])
    if role1==role2 or min(role1,role2)<=0 or abs(lag+rows[a]["t"]-rows[b]["t"])>10**6:
        return
    h,g,z = (rows[i]["g"] for i in (y,x,p))
    wait = rows[y]["t"]-rows[x]["points"][-1]
    if not (2<=len(h)<=40 and min(h)>0 and (wait>=500000 or key.endswith("opening"))):
        return
    if key in sr.LABEL:
        if wait>10**8:
            return
        target = (log(wait/1e7),log(h[1]*z[0]/(h[0]*z[1])),len(h)==2,
                  min(i-j for i,j in zip(h[:2],z[:2]))>0)[sr.LABEL.index(key)]
        focal,non = rows[y],rows[x]
    else:
        if lag>3*10**8 or min(h[:2]+g[:2])<10**5:
            return
        if key==sr.PULSE:
            target = ((h[0]<h[-1] and z[0]>z[-1]) or (h[0]>h[-1] and z[0]<z[-1]))
        else:
            if len(h)<3 or min(g[2],h[2])<10**5 or rows[y]["points"][2]-rows[x]["points"][3]<500000:
                return
            threshold = z[:3] if key.startswith("fourth") else h[:2]
            target = sum(v<h[2] for v in threshold)>=2
        focal,non = rows[x],rows[y]
    reciprocal = (focal["Focal"]=="1.0" and int(focal["Whale"])==1 and
                  int(focal["IDN"])>0 and int(focal["IDN"])!=9999 and
                  non["Focal"]=="0.0" and int(non["Whale"])>1 and not int(non["IDN"]))
    ref = rows[b]["g"]
    match = ("count" if len(ref)!=len(h) else
             "agree" if max(abs(i-j) for i,j in zip(ref,h))<=10000 else "gaps")
    return x,y,target,reciprocal,match


def losses(train,group,key):
    binary = key not in sr.LABEL[:2]
    y = [r.target for r in train]
    mat = np.array([[1]+r.history+[r.cue] for r in train],float)
    def solve(x):
        s = x.std(axis=0)
        s[s<1e-12] = 1
        s[0] = 0
        linear = np.vstack([x,np.sqrt(10)*np.diag(s)])
        return np.linalg.lstsq(linear,np.r_[y,np.zeros(len(s))],rcond=None)[0]
    simple,full = solve(mat[:,:-1]),solve(mat)
    constant = np.mean(y) if binary else median(y)
    def compute(i,target):
        def cost(p):
            return (min(1,max(0,p))-target)**2 if binary else abs(p-target)
        a = group[i]
        v = [1]+a.history
        swaps = [cost((v+[b.cue])@full) for j,b in enumerate(group) if i!=j]
        out = [cost(v@simple),cost((v+[a.cue])@full),cost(constant),np.mean(swaps)]
        if key==sr.LABEL[1]:
            out.append(cost(0))
        return out
    return compute


def check(root):
    panels,lookup,found,records = sr.setup(root)
    rows = source(root)
    matches = anchors(rows)
    assert matches==found
    links = set()
    largest = 0
    checked = count = 0
    for key,days in panels.items():
        for d,seq in days.items():
            if len(seq)<2:
                continue
            train = [a for day,v in days.items() if day!=d and len(v)>1 for a in v]
            cost = losses(train,seq,key)
            ref = sr.scores(train,seq,key)[0]
            for j,c in enumerate(seq):
                checked += 1
                result = other(c,key,rows,matches)
                state,pair = sr.alternate(c,key,lookup,found,records)
                if not result:
                    assert pair is None
                    continue
                x,y,target,opp,s = result
                assert pair[:2]==(x,y) and opp==pair[3] and s==state
                assert abs(target-pair[2])<1e-12
                links.add((*c.lines,x,y))
                for value in (c.target,target):
                    error = abs(ref(j,value)-cost(j,value))
                    largest = max(largest,max(error))
                    count += len(error)
    assert largest<1e-9
    print("links",len(matches)//2,"triples",checked,"distinct",len(links),
          "losses",count,"max",largest)


if __name__=="__main__":
    check(Path(sys.argv[1]))
