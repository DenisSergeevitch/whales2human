import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

CAT = Path(__file__).resolve().parents[1] / "coda-catalogue"
PIN = {
    "codas-gulf": "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "codas-pacific": "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
    "left-out-gulf": "525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41",
    "left-out-pacific": "26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3",
}


def catalogue(sea, include_left=False):
    rows, days = [], set()
    for name in (["codas", "left-out"] if include_left else ["codas"]):
        key = f"{name}-{sea}"
        raw = (CAT / f"{key}.csv").read_bytes()
        if sha256(raw).hexdigest() != PIN[key]:
            raise ValueError(key)
        for r in csv.DictReader(raw.decode().splitlines()):
            r["date"] = date.fromisoformat(r["recording"][:8])
            r["day"] = date.fromisoformat(r["utc"][:10]) if r["utc"] else r["date"]
            days.update([r["date"], r["day"]])
            r["n"] = int(r["nClicks"])
            r["g"] = tuple(int(Decimal(r[f"ICI{i}"]) * 10000) for i in range(1, r["n"]))
            rows.append(r)
    group, end = {}, {}
    last = None
    for d in sorted(days):
        if last is None or (d - last).days > 1:
            first = d.isoformat()
        group[d] = first
        end[first] = d.isoformat()
        last = d
    good = []
    for r in rows:
        if "s9" in r["recorder"].lower() and sea == "gulf" and r["date"] >= date(2020, 4, 2):
            continue
        if min(r["g"]) > 0:
            r["block"] = group[r["date"]]
            good.append(r)
    print(sea, "input", len(rows), "removed for faults or invalid gaps", len(rows)-len(good))
    print("calendar blocks (start through end)", " ".join(f"{k}/{v}" for k,v in end.items()))
    return good


from bisect import bisect_right
from statistics import median


def load(name,pin):
    f = CAT.parent/"coda-new-places"/name
    blob = f.read_bytes()
    if sha256(blob).hexdigest()!=pin:
        raise ValueError(name)
    return list(csv.DictReader(blob.decode().splitlines()))


def interval(words,k,unknown):
    low = [int(w=="call") for w in words]
    high = [int(w=="call" or unknown and w=="undecided") for w in words]
    left = sum(sorted(low)[:k])
    right = sum(sorted(high,reverse=True)[:k])
    # A selection can lose at most n-k definite positives.
    feasible = [i for i in range(k+1) if i<=sum(high) and k-i<=len(words)-sum(low)]
    assert (left,right)==(min(feasible),max(feasible))
    return left,right


def bounds(rows,unknown=False,show=False):
    cells = defaultdict(lambda: [[],[]])
    for _,cell,known,word in rows:
        cells[cell][int(not known)].append(word)
    count = low = high = 0
    for key,(a,b) in sorted(cells.items()):
        k = min(len(a),len(b))
        x,y = interval(a,k,unknown)
        v,w = interval(b,k,unknown)
        count += k
        low += x-w
        high += y-v
        if show:
            print("cell",*key,"known n, other n, pairs, net range",len(a),len(b),k,x-w,y-v)
    return count,low,high


photos = load("looks.csv","a7bb794998c1963b7e33b900b39714ec773b285513a6ff9c5116c1c6dcbcb111")
known = load("surer-gulf.csv","76a1a6a14465be70a26b60fa93908442e9b3f26666273d95dc28928dfb3101ba")
positive = {r["coda"] for r in known}
assert len(positive)==len(known)
rows = catalogue("gulf",True)
index = {r["coda"]:r for r in rows}
assert len(index)==len(rows)
selection = [r for r in photos if r["look"]=="3"]
assert len({r["coda"] for r in selection})==len(selection)
sample = []
for card in selection:
    r = index[card["coda"]]
    if 5<=r["n"]<=10 and r["grade"] in ("likely","doubtful"):
        key = (r["grade"],r["n"],bisect_right([700,1000,1400],median(r["g"])))
        sample.append((r["block"],key,r["coda"] in positive,card["word"]))
print("round 3, eligible",len(selection),len(sample),"known flag / word",
      Counter((p,w) for d,k,p,w in sample))
print("pairs, minimum and maximum net calls", bounds(sample,show=True))
print("undecided free",bounds(sample,True))
for d in sorted({r[0] for r in sample}):
    left = [r for r in sample if r[0]!=d]
    print(d,len(sample)-len(left),"omitted",bounds(left),bounds(left,True))
