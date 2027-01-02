"""Replay from the repository root. Python 3.10+ standard library."""

from pathlib import Path
import hashlib
import csv

source = Path("experiments/dive-in-turns/dives.csv")
assert hashlib.sha256(source.read_bytes()).hexdigest() == "96cf13738d9c4f12a9cca1f8a99567c7c50b9f6eb29dee6333d27f4cc51f4291"
with source.open(newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

from collections import Counter
from datetime import datetime
from itertools import groupby, product


def stamp(s):
    f = datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    assert f.is_integer()
    return int(f)


keys = ["4405963", "4405841", "4400837"]
start = stamp("2007-03-27T19:00:00Z")
end = stamp("2007-03-30T00:00:00Z")
state = []
for k in keys:
    dives = sorted((stamp(r["start_utc"]),stamp(r["end_utc"])) for r in rows if r["whale"] == k)
    bouts = []
    for a,b in dives:
        if not bouts or a-bouts[-1][-1][1] > 1200:
            bouts.append([])
        bouts[-1].append((a,b))
    s = bytearray(end-start)
    for block in bouts:
        if len(block) < 3:
            continue
        for t in range(max(start,block[0][0]), min(end,block[-1][1])):
            s[t-start] = 1
        for a,b in block:
            for t in range(max(a,start),min(b,end)):
                s[t-start] = 2
    state.append(s)
    print(k, "dives", len(dives), "retained", sum(len(x) for x in bouts if len(x)>=3))
print("other dives", sum(r["whale"] not in keys for r in rows))


def bounds(c):
    n = sum(c.values())
    a,b,d = [sum(v for k,v in c.items() if k[i]) for i in range(3)]
    ab,ad,bd = [sum(v for k,v in c.items() if k[i] and k[j]) for i,j in [(0,1),(0,2),(1,2)]]
    lo = max(0, ab+ad-a, ab+bd-b, ad+bd-d)
    hi = min(ab,ad,bd,n-a-b-d+ab+ad+bd)
    x = c[1,1,1]
    # Equivalent check: slide mass along the single parity contrast.
    assert lo == x-min(c[k] for k in product((0,1),repeat=3) if sum(k)%2)
    assert hi == x+min(c[k] for k in product((0,1),repeat=3) if not sum(k)%2)
    return n,x,lo,hi,round(a*b*d/n**2,3) if n else 0


for offset in [0,21600]:
    days = {}
    print("skip", offset, "seconds | UTC day N triple min max independence")
    for day, seconds in groupby(range(offset,end-start), lambda t:(t+start)//86400):
        c = Counter(tuple(int(s[t]==1) for s in state) for t in seconds if all(s[t] for s in state))
        days[day] = bounds(c)
        print(datetime.utcfromtimestamp(day*86400).date(), *days[day])
    for omit in [None]+list(days):
        total = [sum(z) for z in zip(*(x for day,x in days.items() if day!=omit))]
        label = "none" if omit is None else datetime.utcfromtimestamp(omit*86400).date()
        print("omit",label,*total[:4],round(total[4],3))
