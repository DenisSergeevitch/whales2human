"""Select a pair of measured intervals on one archive and test on the other."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys
import numpy as np

PINS = {
    "PAC": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "MED": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
}


def read(name, path):
    if sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError("Unexpected input")
    seen = defaultdict(list)
    rows = []
    counts = Counter()
    with path.open(encoding="utf-8-sig") as f:
        for number, record in enumerate(csv.DictReader(f), 2):
            counts["all"] += 1
            n = int(record["nclicks"])
            if n not in (5, 6):
                counts["size"] += 1
                continue
            typ = record["coda_type" if name == "PAC" else "codatype"]
            if {typ, record["loc"]} & {"", "NA", "UNK", "#N/A", "unclassified"} or "NOISE" in typ:
                counts["metadata"] += 1
                continue
            try:
                fmt = "%Y-%m-%d" if name == "PAC" else "%m/%d/%Y"
                d = datetime.strptime(record["date"], fmt).date()
                if str(d.year) != record["year"]:
                    raise ValueError("year")
            except ValueError:
                counts["date"] += 1
                continue
            g = tuple(round(float(record[f"ICI{j}"])*1e9) for j in range(1,n))
            if min(g) <= 0:
                counts["gap"] += 1
                continue
            prior = seen[d,n]
            copy = any(all(abs(x-y)<2_000_000 for x,y in zip(g,h)) for h in prior)
            if not copy:
                prior.append(g)
            counts["copies" if copy else "kept"] += 1
            rows.append((d, number, n, typ, g, copy))
    dates = sorted({r[0] for r in rows if not r[-1]})
    print("read", name, dict(counts))
    print("dates", name, len(dates), *dates)
    print("cuts", name, dates[len(dates)//4], dates[len(dates)//2])
    return rows, dates[len(dates)//4], dates[len(dates)//2]


def code(cols):
    return "".join(str(x+1) for x in cols)


def panel(data, n, select, copies):
    rows, quarter, half = data
    use = [r for r in rows if r[2]==n and (copies or not r[-1])]
    cut = quarter if select else half
    train = [r for r in use if r[0]<cut]
    test = [r for r in use if r[0]>=cut and (not select or r[0]<half)]
    groups = defaultdict(list)
    days = defaultdict(set)
    for d, _, _, t, g, _ in train:
        groups[t].append(g)
        days[t].add(d)
    labels = sorted(t for t in groups if len(groups[t])>=5 and len(days[t])>=2)
    known = [r for r in test if r[3] in labels]
    if not labels or not known:
        raise ValueError("No support")
    book = np.array([np.mean(groups[t],axis=0) for t in labels])
    points = np.array([r[4] for r in known])
    truth = np.array([labels.index(r[3]) for r in known])
    errors = (points[:,None,:]-book)**2
    ids = range(n-1)
    pairs = list(combinations(ids,2))
    options = pairs + [(i,) for i in ids] + [tuple(ids)]
    dates = sorted(set(r[0] for r in known))
    masks = {d:np.array([r[0]==d for r in known]) for d in dates}
    predictions = {p:errors[:,:,p].sum(axis=2).argmin(axis=1) for p in options}
    hits = {p:(v==truth).astype(float) for p,v in predictions.items()}
    means = {p:np.mean([h[m].mean() for m in masks.values()]) for p,h in hits.items()}
    support = len(labels)>=2 and len(known)>=20 and len(dates)>=3
    summary = (len(train),len(labels),len(test),len(known),len(dates),support)
    var = np.var([r[4] for r in train],axis=0)
    spread = tuple(sorted(np.argsort(-var,kind="stable")[:2]))
    return summary, means, pairs, hits, masks, spread, test, labels, predictions


def fmt(nums):
    return " ".join(f"{x:.8f}" for x in nums)


def evaluate(donor, target, data, n, copies):
    tag = "copies" if copies else "main"
    a, means, pairs, *_ = panel(data[donor],n,True,copies)
    chosen = max(pairs,key=means.get)
    single = max([(j,) for j in range(n-1)],key=means.get)
    print("donor", tag, donor, n, *a, code(chosen), code(single), fmt(means.values()))
    b, _, _, hits, masks, spread, test, labels, pred = panel(data[target],n,False,copies)
    print("case", tag, target, n, code(chosen), code(single), code(spread), *b)
    scores = np.stack((hits[chosen],hits[0,n-2],hits[spread],
                       np.mean([hits[p] for p in pairs],axis=0),
                       hits[single],hits[tuple(range(n-1))]),axis=1)
    totals = Counter(r[0] for r in test)
    daily = []
    all_dates = []
    for d, count in sorted(totals.items()):
        h = scores[masks[d]] if d in masks else scores[:0]
        v = h.sum(axis=0)
        print("day",tag,target,n,d,count,len(h),fmt(v))
        all_dates.append(v/count)
        if len(h):
            daily.append(h.mean(axis=0))
    if not copies:
        # Added after the frozen scores. Check a frequency-only rule
        # and the influence of dates containing few examples.
        rows,_,cut = data[target]
        frequency = Counter(t for d,_,k,t,_,duplicate in rows
                            if k==n and d<cut and not duplicate and t in labels)
        majority = max(labels,key=frequency.get)
        common = np.array([t==majority for _,_,_,t,_,_ in test if t in labels])
        numerous = [scores[m].mean(axis=0) for m in masks.values() if m.sum()>=5]
        print("extra",target,n,majority,
              fmt([np.mean([common[m].mean() for m in masks.values()])]),len(numerous),
              fmt(np.mean(numerous,axis=0)) if numerous else "NA")
        j = 0
        shown = False
        for d, line, _, t, _, _ in test:
            if t in labels:
                if not shown and scores[j,0]==0 and scores[j,5]==1:
                    print("miss",target,n,d,line,t,labels[pred[chosen][j]])
                    shown = True
                j += 1
    score = np.mean(daily,axis=0)
    print("summary",tag,target,n,fmt(score))
    print("all",tag,target,n,fmt(np.mean(all_dates,axis=0)))
    omitted = np.array([(np.sum(daily,axis=0)-h)/(len(daily)-1) for h in daily])
    dif = omitted[:,0,None]-omitted[:,1:]
    print("range",tag,target,n,fmt(dif.min(0)),fmt(dif.max(0)))
    result = "held" if score[0]>max(score[1:5]) and score[0]>=score[5]-.02 else "failed"
    print("decision",tag,target,n,result if a[-1] and b[-1] else "unsupported")


if __name__=="__main__":
    data = {name:read(name,Path(path)) for name,path in zip(PINS,sys.argv[1:])}
    for copies in (False,True):
        for donor,target in [("PAC","MED"),("MED","PAC")]:
            for n in (5,6):
                evaluate(donor,target,data,n,copies)
