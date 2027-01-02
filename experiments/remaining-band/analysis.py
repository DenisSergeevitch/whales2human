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


from bisect import bisect_left
from statistics import mean


def quantile(x, tenth):
    return sorted(x)[(len(x)*tenth-1)//10]


def interval(rows):
    seconds = [sum(r["g"][1:]) for r in rows]  # 0.1 ms units
    return quantile(seconds,1),quantile(seconds,9)


def score(y, bounds):
    lo, hi = bounds
    distance = max(0,lo-y,y-hi)
    loss = hi-lo + 10*distance
    def pin(x,k):
        return max(k*(y-x),(k-10)*(y-x))
    assert loss == pin(lo,1) + pin(hi,9)
    return y<lo, y>hi, hi-lo, loss


def describe(pairs):
    for column in zip(*pairs):
        below, above, widths, losses = zip(*column)
        print("n, below, above, coverage, mean width and score (s)",len(below),
              sum(below),sum(above),round(1-mean(below)-mean(above),5),
              round(mean(widths)/10000,6),round(mean(losses)/10000,6))


def gain(pairs):
    return 100*(1-sum(b[-1] for _,b in pairs)/sum(a[-1] for a,_ in pairs))


assert score(8,(2,6))[-1] == 24 > score(8,(4,8))[-1] == 4
assert score(5,(2,6))[-1] == score(5,(4,8))[-1]

for sea in ["gulf","pacific"]:
    data = catalogue(sea)
    rows = [r for r in data if r["grade"]=="clear" and 3 <= r["n"] <= 10]
    days = sorted({r["block"] for r in rows})
    split = len(days)*2//3
    train = [r for r in rows if r["block"] in days[:split]]
    print("grade or count excluded",len(data)-len(rows),"training",len(train),*days[:split])
    print("test",*days[split:])
    cuts = [quantile([r["g"][0] for r in train],k) for k in (2,4,6,8)]
    def group(r):
        return bisect_left(cuts,r["g"][0])
    fixed = interval(train)
    print("cuts and unconditional interval in 0.1 ms",cuts,fixed)
    bands = []
    for k in range(5):
        donors = [r for r in train if group(r)==k]
        bands.append(interval(donors) if len(donors)>=20 else fixed)
        print("bin",k,"size",len(donors),"interval",bands[-1])
    table = defaultdict(list)
    for r in rows:
        if r["block"] in days[split:]:
            y = sum(r["g"][1:])
            table[r["block"]].append((score(y,fixed),score(y,bands[group(r)])))
    pairs = [p for z in table.values() for p in z]
    print("baseline then conditioned")
    describe(pairs)
    print("gain %",round(gain(pairs),5))
    drops = []
    for d,z in sorted(table.items()):
        drop = gain([p for day,seq in table.items() if day!=d for p in seq])
        drops.append((round(drop,5),d))
        print(d,len(z),"gain % here, omitted",round(gain(z),5),round(drop,5))
    print("range %",min(drops),max(drops))
